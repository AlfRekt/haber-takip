"""M5.3: House PTR PDFs (`congress_filings.document_url`) -> `congress_trades` rows (electronic PDFs only).

Rules (docs/DATA_SOURCES.md §9):
- Separate default-OFF flag `HOUSE_FD_PDF_ENABLED`; at most `house_fd_pdf_max_per_run` PDFs per run (hard cap below).
- Generic User-Agent (no personal data, never SEC_USER_AGENT), timeout, bounded retries, >=2 s between requests.
- The PDF is untrusted and is never written to disk or DB; only its SHA-256 is kept.
- No text layer -> `scanned_pdf` + `needs_manual_review`; no OCR, nothing extracted.
- Parsing uses pypdf's plain text (layout mode dropped whole pages in live samples). Row shape observed in M5.3:
      [SP|JT|DC ]<asset line 1>          <- owner code only if written
      <asset line 2 ... "(TICKER) [ST]">
      <type> <MM/DD/YYYY> <MM/DD/YYYY> <amount label, may end with "-">
      [<amount upper bound, e.g. "$50,000">]
      F S: New / S O: <subholding> / L: <location> / D: <description>   <- labels lose letters (embedded font)
  Anything that does not fit is reported for manual review, never guessed. Amount labels are kept verbatim;
  min/max only for an exact match of the official range labels. The two dates are never derived from each other.
Filings are delayed and may be incomplete; they are not a real-time portfolio and not an investment signal.
"""
import hashlib
import io
import re
from dataclasses import dataclass, field
from datetime import UTC, date, datetime

from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session

from ..models import CongressFiling, CongressTrade
from .base import SourceAdapter, Window
from .errors import ProviderAuthError, ProviderError, RateLimited

PARSER_VERSION = "m5.3-3"
USER_AGENT = "HaberTakip/1.0 (personal market research; PTR PDF)"
PDF_URL_PREFIX = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/"
MAX_PDF_BYTES = 5 * 1024 * 1024  # live samples: 44-253 KB
MAX_PAGES = 50
MIN_TEXT_CHARS = 20  # fewer non-space characters on all pages -> no text layer (scanned sample had 1)
MAX_ASSET_LINES = 3  # longer blocks may hide a wrapped description: manual review instead of a guess
# A description at least this long may have wrapped (live: a 43-char description stayed on one line).
DESC_WRAP_RISK_CHARS = 40
# Default 10 PDFs x >=2 s ~ 20 s per run; at a 6 h interval ~40 requests/day, enough for ~1.5 new PTRs/day plus
# the backlog. The hard cap keeps a mistyped setting/--limit from turning a run into a bulk download.
HARD_MAX_PER_RUN = 25
# M5.4: after this many consecutive failed downloads a filing becomes parse_status="failing" and is no longer selected,
# so a permanently broken URL does not use up the per-run limit. Only counted in runs where another PDF downloaded. Manual reset: docs/PROJECT_STATUS.md (M5.4).
MAX_DOWNLOAD_ATTEMPTS = 3
FAILING_STATUS = "failing"

# Official House PTR amount categories (5 U.S.C. §13104(d)(1) (A)-(I), label format as seen on the electronic form).
# Only an exact label match fills amount_min/max. "Over ..." labels are not verified -> left empty.
OFFICIAL_RANGES = {
    "$1,001 - $15,000": (1_001, 15_000),
    "$15,001 - $50,000": (15_001, 50_000),
    "$50,001 - $100,000": (50_001, 100_000),
    "$100,001 - $250,000": (100_001, 250_000),
    "$250,001 - $500,000": (250_001, 500_000),
    "$500,001 - $1,000,000": (500_001, 1_000_000),
    "$1,000,001 - $5,000,000": (1_000_001, 5_000_000),
    "$5,000,001 - $25,000,000": (5_000_001, 25_000_000),
    "$25,000,001 - $50,000,000": (25_000_001, 50_000_000),
}
TRANSACTION_TYPES = {"P": "purchase", "S": "sale", "S (partial)": "partial_sale", "E": "exchange"}
OWNERS = {"SP": "spouse", "JT": "joint", "DC": "dependent_child"}

_DATE = r"\d{2}/\d{2}/\d{4}"
# A one-line asset name shares the anchor line: "Duke Energy Corporation (DUK) [ST] S 10/29/2026 10/29/2026 $15,001 -"
_ROW = re.compile(rf"^(?:(?P<pre>.+?) )?(?P<type>[A-Z](?: \(partial\))?) (?P<tdate>{_DATE}) (?P<ndate>{_DATE}) (?P<rest>.+)$")
# M10.35: "Spouse/DC Over" / "Over" may be cut at the line end; its "$..." then comes on the next line (like "$x -").
_AMOUNT = re.compile(r"^(?P<label>\$[\d,]+ -(?: \$[\d,]+)?|(?:Spouse/DC )?Over(?: \$[\d,]+)?(?=\s|$)) ?(?P<tail>.*)$")
_AMOUNT_END = re.compile(r"^\$[\d,]+$")
_OWNER = re.compile(r"^(?P<code>SP|JT|DC) (?P<asset>\S.*)$")
_TICKER = re.compile(r"\((?P<ticker>[A-Z][A-Z0-9.$\-]{0,9})\) ?\[(?P<code>[A-Z0-9]{2,3})\]$")
_TYPE_CODE = re.compile(r"\[(?P<code>[A-Z0-9]{2,3})\]$")
_SUBFIELD = re.compile(r"^(?P<key>[A-Z])(?: [A-Z])?: ?(?P<value>.*)$")
_SUBFIELD_KEYS = {"S": ("subholding_of_raw", 300), "L": ("location_raw", 60), "D": ("description_raw", 500)}
_HEADER_LINES = {"ID Owner Asset Transaction", "Type", "Date Notification", "Date", "Amount Cap.", "Gains >", "$200?"}
_TABLE_END = "* For the complete list"
_FILING_ID = re.compile(r"^Filing ID #(?P<id>\d+)$")
_STATE = re.compile(r"^State/District: ?(?P<v>\S+)$")


@dataclass
class ParseResult:
    rows: list[dict] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    filing_ids: set[str] = field(default_factory=set)  # "Filing ID #" footers (page 1 header loses its digits)
    state_district: str | None = None


def _date(raw: str) -> date | None:
    try:
        return datetime.strptime(raw, "%m/%d/%Y").date()
    except ValueError:
        return None


def parse_ptr_text(text: str) -> ParseResult:
    """Plain text of an electronic House PTR -> trade rows. Pure function; no guessing."""
    res = ParseResult()
    lines = [" ".join(raw.replace("\x00", "").split()) for raw in text.splitlines()]
    for line in lines:
        if m := _FILING_ID.match(line):
            res.filing_ids.add(m.group("id"))
        elif (m := _STATE.match(line)) and res.state_district is None:
            res.state_district = m.group("v")
    try:
        start = lines.index("$200?") + 1
    except ValueError:
        res.issues.append("işlem tablosu başlığı bulunamadı")
        return res

    buf: list[str] = []  # asset lines of the next row
    current: dict | None = None
    idx = desc_len = 0

    def finish():
        if current is not None and _incomplete(current["amount_range_label"]):
            res.issues.append(f"satır {current['row_index']}: tutar aralığı eksik ({current['amount_range_label']!r})")
        elif current is not None:
            res.rows.append(current)

    for line in lines[start:]:
        if not line or line in _HEADER_LINES or _FILING_ID.match(line):
            continue
        if line.startswith(_TABLE_END):
            break
        if row := _ROW.match(line):
            finish()
            idx += 1
            current = _row(idx, row, buf, res.issues, wrap_risk=desc_len >= DESC_WRAP_RISK_CHARS)
            buf, desc_len = [], 0
            continue
        if idx and not buf:  # lines right after a row belong to it (also to a rejected row: never to the next asset)
            if _AMOUNT_END.match(line) and (current is None or _incomplete(current["amount_range_label"])):
                if current is not None:
                    current["amount_range_label"] += " " + line
                continue
            if sub := _SUBFIELD.match(line):
                spec = _SUBFIELD_KEYS.get(sub.group("key"))  # F (filing status) is not stored
                if sub.group("key") == "D":
                    desc_len = len(sub.group("value"))
                if spec and current is not None:
                    current[spec[0]] = sub.group("value")[:spec[1]] or None
                continue
        buf.append(line)
    finish()
    if buf:
        res.issues.append(f"tablo sonunda satıra bağlanamayan metin ({len(buf)} satır)")
    return res


def _incomplete(label: str) -> bool:
    """Amount label still waiting for its "$..." part on the next line ("$15,001 -", "Spouse/DC Over")."""
    return label.endswith("-") or label.endswith("Over")


def _row(idx: int, row: re.Match, buf: list[str], issues: list[str], wrap_risk: bool) -> dict | None:
    """One trade row from its anchor line and the asset lines before it. None (+ issue) if it does not fit.
    A wrapped description of the previous row would land in `buf` too; plain text cannot separate it, so blocks
    that may contain one are rejected instead of guessed."""
    buf = buf + [row.group("pre")] if row.group("pre") else buf
    amount = _AMOUNT.match(row.group("rest"))
    tdate, ndate = _date(row.group("tdate")), _date(row.group("ndate"))
    if not buf:
        problem = "varlık adı yok"
    elif len(buf) > MAX_ASSET_LINES:
        problem = f"varlık adı {len(buf)} satır (açıklama taşması olabilir)"
    elif any(_OWNER.match(line) for line in buf[1:]) or (wrap_risk and len(buf) > 1 and not _OWNER.match(buf[0])):
        problem = "varlık adından önce fazladan metin olabilir (açıklama taşması)"
    elif amount is None:
        problem = f"tutar biçimi tanınmadı ({row.group('rest')[:40]!r})"
    elif tdate is None or ndate is None:
        problem = "geçersiz tarih"
    else:
        problem = None
    if problem:
        issues.append(f"satır {idx}: {problem}")
        return None
    o = _OWNER.match(buf[0])
    owner_code = o.group("code") if o else None
    asset = " ".join([o.group("asset") if o else buf[0], *buf[1:]])
    t, c = _TICKER.search(asset), _TYPE_CODE.search(asset)
    ttype = row.group("type")
    return dict(
        row_index=idx, owner_code_raw=owner_code,
        owner=OWNERS[owner_code] if owner_code else "self", owner_inferred=owner_code is None,
        asset_name_raw=asset[:500], ticker=t.group("ticker") if t else None, ticker_source="document" if t else None,
        asset_type_code=c.group("code") if c else None,
        transaction_type_raw=ttype, transaction_type=TRANSACTION_TYPES.get(ttype, "other"),
        transaction_date=tdate, notified_date=ndate,
        amount_range_label=amount.group("label").strip(), cap_gains_over_200_raw=amount.group("tail")[:20] or None,
        subholding_of_raw=None, location_raw=None, description_raw=None, extraction_confidence="high",
    )


def label_range(label: str) -> tuple[int | None, int | None]:
    return OFFICIAL_RANGES.get(label, (None, None))


def extract_text(content: bytes) -> str:
    """Plain text of all pages. Raises ValueError for unreadable/oversized documents."""
    from pypdf import PdfReader  # local import: only this adapter needs it

    try:
        reader = PdfReader(io.BytesIO(content))
        if len(reader.pages) > MAX_PAGES:
            raise ValueError(f"{len(reader.pages)} sayfa (sınır {MAX_PAGES})")
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    except ValueError:
        raise
    except Exception as exc:  # pypdf raises many types on malformed input
        raise ValueError(f"PDF okunamadı ({type(exc).__name__})") from None


def _current_versions() -> tuple[str, str]:
    from .house_ptr_old import OLD_PARSER_VERSION
    return PARSER_VERSION, OLD_PARSER_VERSION


def has_text_layer(text: str) -> bool:
    return len(re.sub(r"\s", "", text.replace("\x00", ""))) >= MIN_TEXT_CHARS


class HousePtrPdfAdapter(SourceAdapter):
    name = "house_fd_pdf"
    display_name = "ABD Temsilciler Meclisi — PTR PDF ayrıştırma"
    terms_url = "https://disclosures-clerk.house.gov/FinancialDisclosure"
    config_hint = "HOUSE_FD_PDF_ENABLED=true ile açılır (varsayılan kapalı; çalıştırma başına sınırlı PDF)."

    def __init__(self, enabled: bool, http, max_per_run: int = 10, now_fn=None, text_fn=extract_text, runs_fn=None):
        super().__init__()
        self.enabled, self.http = enabled, http
        self.limit = max(0, min(max_per_run, HARD_MAX_PER_RUN))
        self._now = now_fn or (lambda: datetime.now(UTC).replace(tzinfo=None))
        self._text = text_fn
        self._runs = runs_fn  # M10.32b: positioned text for the older layout (None -> house_ptr_old.extract_runs)

    def is_configured(self) -> bool:
        return self.enabled

    def fetch(self, window: Window):  # unused: see collect()
        return []

    def normalize(self, raw):  # unused: see collect()
        return None

    def pending(self, db: Session) -> list[CongressFiling]:
        """PTRs never processed or processed by another parser version, newest first. Scanned PDFs are not
        re-downloaded (format detection does not depend on the parser version); `failing` ones wait for a manual reset.
        M10.32b: either current version counts (PARSER_VERSION, house_ptr_old.OLD_PARSER_VERSION)."""
        return list(db.scalars(
            select(CongressFiling)
            .where(CongressFiling.chamber == "house", CongressFiling.filing_type == "ptr",
                   CongressFiling.document_format != "scanned_pdf",
                   CongressFiling.parse_status != FAILING_STATUS,
                   or_(CongressFiling.parser_version.is_(None),
                       CongressFiling.parser_version.not_in(_current_versions())))
            .order_by(CongressFiling.filed_date.desc().nulls_last(), CongressFiling.id.desc())
            .limit(self.limit)))

    def collect(self, db: Session, report) -> None:
        stats: dict[str, int] = {}
        failures: list[tuple[CongressFiling, str]] = []
        for filing in self.pending(db):
            self.attempted += 1
            report.fetched += 1
            try:
                content = self._download(filing.document_url)
            except (RateLimited, ProviderAuthError):
                raise  # stop the run: back off instead of hammering (earlier filings are already committed)
            except ProviderError as exc:
                self.failed += 1
                self.warnings.append(f"{filing.source_doc_id}: {exc}"[:150])
                failures.append((filing, str(exc)))
                continue
            status = self._process(db, filing, content)
            stats[status] = stats.get(status, 0) + 1
            db.commit()
        # Count a failure against the document only if another download worked in the same run: when every
        # download fails it is most likely a site/network outage, which must not mark documents as failing.
        if self.failed < self.attempted:
            for filing, error in failures:
                self._count_failure(filing, error)
            db.commit()
        if self.attempted and self.failed >= self.attempted:
            raise ProviderError(f"house_fd_pdf: tüm PDF indirmeleri başarısız ({self.failed}/{self.attempted}): "
                                + "; ".join(self.warnings))
        report.new_raw = stats.get("parsed", 0)
        report.skipped = stats.get("needs_manual_review", 0)
        report.message = (f"PDF={self.attempted} başarısız={self.failed} "
                          + " ".join(f"{k}={v}" for k, v in sorted(stats.items())))

    def _count_failure(self, filing: CongressFiling, error: str) -> None:
        filing.download_attempts = (filing.download_attempts or 0) + 1
        if filing.download_attempts >= MAX_DOWNLOAD_ATTEMPTS:
            filing.parse_status = FAILING_STATUS
            filing.parse_notes = f"download_failed: {filing.download_attempts} deneme başarısız; son hata: {error}"[:500]

    def _download(self, url: str) -> bytes:
        if not url.startswith(PDF_URL_PREFIX):
            raise ProviderError("house_fd_pdf: beklenmeyen belge adresi")
        resp = self.http.get(url, headers={"User-Agent": USER_AGENT}, max_bytes=MAX_PDF_BYTES)
        if resp.status_code != 200:
            raise ProviderError(f"house_fd_pdf: beklenmeyen yanıt (HTTP {resp.status_code})")
        content = resp.content
        if len(content) > MAX_PDF_BYTES:
            raise ProviderError(f"house_fd_pdf: PDF beklenenden büyük ({len(content)} bayt)")
        if not content.startswith(b"%PDF-"):
            raise ProviderError("house_fd_pdf: yanıt PDF değil")
        return content

    def _process(self, db: Session, filing: CongressFiling, content: bytes) -> str:
        filing.content_sha256 = hashlib.sha256(content).hexdigest()
        filing.parser_version, filing.parsed_at = PARSER_VERSION, self._now()
        filing.download_attempts = 0
        db.execute(delete(CongressTrade).where(CongressTrade.filing_id == filing.id))  # re-parse replaces rows
        try:
            text = self._text(content)
        except ValueError as exc:
            return self._mark(filing, "unknown", None, "needs_manual_review", str(exc))
        if not has_text_layer(text):
            return self._mark(filing, "scanned_pdf", "text_layer", "needs_manual_review",
                              "Metin katmanı yok (taranmış belge); elle kontrol gerekli, OCR yapılmaz.")
        from . import house_ptr_old as old
        if old.is_old_format(text):  # M10.32b: older layout, parsed from text positions
            try:
                pages = (self._runs or old.extract_runs)(content)
            except ValueError as exc:
                return self._mark(filing, "unknown", None, "needs_manual_review", str(exc))
            filing.parser_version = old.OLD_PARSER_VERSION
            res = old.parse_runs(pages, text)
        else:
            res = parse_ptr_text(text)
        issues = list(res.issues)
        wrong_doc = res.filing_ids - {filing.source_doc_id} or res.state_district != filing.state_district
        if wrong_doc:  # identity check against the index; store nothing for a document we cannot tie to the filing
            issues.insert(0, f"belge kimliği indeksle eşleşmiyor (Filing ID {sorted(res.filing_ids)}, "
                             f"State/District {res.state_district!r})")
            res.rows = []
        elif not res.rows and not issues:
            issues.append("işlem satırı bulunamadı")
        for r in res.rows:
            lo, hi = label_range(r["amount_range_label"])
            db.add(CongressTrade(filing_id=filing.id, amount_min=lo, amount_max=hi, **r))
        if issues:
            note = f"{len(res.rows)} satır ayrıştırıldı; elle kontrol: " + "; ".join(issues)
            return self._mark(filing, "electronic_pdf", "text_layer", "needs_manual_review", note)
        return self._mark(filing, "electronic_pdf", "text_layer", "parsed", f"{len(res.rows)} satır")

    @staticmethod
    def _mark(filing, fmt, basis, status, note) -> str:
        filing.document_format, filing.document_format_basis = fmt, basis
        filing.parse_status, filing.parse_notes = status, note[:500]
        return status


def apply_pdf_limit(adapters, limit: int) -> None:
    """CLI `--limit`: lowers the PDF cap for this run only; never raises it and touches no other adapter."""
    for a in adapters:
        if isinstance(a, HousePtrPdfAdapter):
            a.limit = max(0, min(a.limit, limit))


def build(settings, http_factory) -> HousePtrPdfAdapter:
    http = http_factory(min_interval=2.0, max_retries=2) if http_factory else None
    return HousePtrPdfAdapter(settings.house_fd_pdf_enabled, http, settings.house_fd_pdf_max_per_run)
