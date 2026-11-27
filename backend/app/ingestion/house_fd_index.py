"""M5.2: House Clerk financial disclosure index (`{Year}FD.zip`) -> `congress_filings` (PTR rows only).

Source and format: docs/DATA_SOURCES.md §6-§7 (verified in M5.1). Rules:
- One conditional GET per run (`If-None-Match` / `If-Modified-Since`); 304 -> nothing is written.
- Generic User-Agent; no personal data and never SEC_USER_AGENT.
- ZIP is untrusted: only the expected `{Year}FD.xml` member is read in memory (size-capped), nothing is extracted
  to disk, and XML with DTD/entity declarations is rejected.
- Only `FilingType == "P"` (Periodic Transaction Report) is upserted. PDFs are NOT downloaded (M5.3).
Not article data: this adapter writes its own tables via `collect()` instead of fetch()/normalize().
Filings are delayed and may be incomplete; they are not a real-time portfolio and not an investment signal.
"""
import hashlib
import io
import zipfile
import xml.etree.ElementTree as ET
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import CongressFiling, CongressIndexFile
from .base import SourceAdapter, Window
from .errors import ProviderError

INDEX_URL = "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{year}FD.zip"
PTR_URL = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{year}/{doc_id}.pdf"
USER_AGENT = "HaberTakip/1.0 (personal market research; index only)"
MAX_ZIP_BYTES = 20 * 1024 * 1024  # 2026 ZIP was 66 KB
MAX_XML_BYTES = 50 * 1024 * 1024  # 2026 XML was 506 KB
_FIELDS = ("Prefix", "Last", "First", "Suffix", "FilingType", "StateDst", "Year", "FilingDate", "DocID")


def parse_filing_date(raw: str | None) -> date | None:
    """Index `M/D/YYYY` (no zero padding) -> date; empty -> None. Malformed -> ProviderError (never guessed)."""
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%m/%d/%Y").date()
    except ValueError:
        raise ProviderError(f"house_fd_index: tanınmayan FilingDate biçimi ({raw[:20]!r})") from None


def read_index_xml(content: bytes, year: int) -> list[dict[str, str]]:
    """Returns every `<Member>` as a dict of the 9 raw fields (stripped strings)."""
    member = f"{year}FD.xml"
    try:
        zf = zipfile.ZipFile(io.BytesIO(content))
    except zipfile.BadZipFile:
        raise ProviderError("house_fd_index: yanıt geçerli bir ZIP değil") from None
    with zf:
        try:
            info = zf.getinfo(member)
        except KeyError:
            raise ProviderError(f"house_fd_index: ZIP içinde beklenen {member} yok") from None
        if info.file_size > MAX_XML_BYTES:
            raise ProviderError(f"house_fd_index: {member} beklenenden büyük ({info.file_size} bayt)")
        with zf.open(info) as fh:
            data = fh.read(MAX_XML_BYTES + 1)
    if len(data) > MAX_XML_BYTES:
        raise ProviderError(f"house_fd_index: {member} beklenenden büyük")
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ProviderError("house_fd_index: XML DTD/varlık bildirimi içeriyor; reddedildi")
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        raise ProviderError(f"house_fd_index: {member} ayrıştırılamadı") from None
    return [{f: (m.findtext(f) or "").strip() for f in _FIELDS} for m in root.iter("Member")]


class HouseFdIndexAdapter(SourceAdapter):
    name = "house_fd_index"
    display_name = "ABD Temsilciler Meclisi — mali bildirim indeksi (PTR)"
    terms_url = "https://disclosures-clerk.house.gov/FinancialDisclosure"
    config_hint = "HOUSE_FD_ENABLED=true ile açılır (varsayılan kapalı; günde en çok bir istek)."

    def __init__(self, enabled: bool, http, year: int | None = None, now_fn=None):
        super().__init__()
        self.enabled, self.http, self.year = enabled, http, year
        self._now = now_fn or (lambda: datetime.now(UTC).replace(tzinfo=None))

    def is_configured(self) -> bool:
        return self.enabled

    def fetch(self, window: Window):  # unused: see collect()
        return []

    def normalize(self, raw):  # unused: see collect()
        return None

    def collect(self, db: Session, report) -> None:
        year = self.year or self._now().year
        index_file = f"{year}FD.zip"
        state = db.scalar(select(CongressIndexFile).where(
            CongressIndexFile.chamber == "house", CongressIndexFile.index_file == index_file))
        headers = {"User-Agent": USER_AGENT}  # per request: never depends on how the client was built
        if state and state.etag:
            headers["If-None-Match"] = state.etag
        if state and state.last_modified:
            headers["If-Modified-Since"] = state.last_modified
        resp = self.http.get(INDEX_URL.format(year=year), headers=headers, max_bytes=MAX_ZIP_BYTES)
        if resp.status_code == 304:
            report.message = f"{index_file} değişmedi (HTTP 304); hiçbir şey yazılmadı."
            return
        if resp.status_code != 200:
            raise ProviderError(f"house_fd_index: beklenmeyen yanıt (HTTP {resp.status_code})")
        content = resp.content
        if len(content) > MAX_ZIP_BYTES:
            raise ProviderError(f"house_fd_index: ZIP beklenenden büyük ({len(content)} bayt)")
        sha = hashlib.sha256(content).hexdigest()
        now = self._now()
        last_modified = resp.headers.get("last-modified")
        rows = read_index_xml(content, year)

        updated = 0
        for r in rows:
            if r["FilingType"] != "P":
                report.skipped += 1
                continue
            report.fetched += 1
            if not (r["DocID"].isascii() and r["DocID"].isdigit() and r["Year"].isascii() and r["Year"].isdigit()):
                raise ProviderError(f"house_fd_index: geçersiz DocID/Year ({r['DocID'][:20]!r})")
            values = dict(
                filing_type_code="P", filing_type="ptr",
                member_prefix_raw=r["Prefix"] or None, member_first_name=r["First"] or None,
                member_last_name=r["Last"] or None, member_suffix=r["Suffix"] or None,
                state_district=r["StateDst"] or None, filing_year=int(r["Year"]),
                filed_date=parse_filing_date(r["FilingDate"]), index_file=index_file,
                document_url=PTR_URL.format(year=r["Year"], doc_id=r["DocID"]),
            )
            row = db.scalar(select(CongressFiling).where(
                CongressFiling.chamber == "house", CongressFiling.source_doc_id == r["DocID"]))
            if row is None:
                db.add(CongressFiling(chamber="house", source_doc_id=r["DocID"], index_last_modified=last_modified,
                                      retrieved_at=now, **values))
                report.new_raw += 1
            elif any(getattr(row, k) != v for k, v in values.items()):
                for k, v in values.items():
                    setattr(row, k, v)
                row.index_last_modified, row.retrieved_at = last_modified, now
                updated += 1
            else:
                report.duplicates += 1

        if state is None:
            state = CongressIndexFile(chamber="house", index_file=index_file)
            db.add(state)
        state.etag, state.last_modified = resp.headers.get("etag"), last_modified
        state.content_sha256, state.fetched_at = sha, now
        db.commit()
        report.message = (f"{index_file}: PTR={report.fetched} yeni={report.new_raw} güncellenen={updated} "
                          f"değişmeyen={report.duplicates} PTR_dışı={report.skipped}")


def build(settings, http_factory) -> HouseFdIndexAdapter:
    http = http_factory(min_interval=2.0, max_retries=2) if http_factory else None
    return HouseFdIndexAdapter(settings.house_fd_enabled, http, settings.house_fd_year)
