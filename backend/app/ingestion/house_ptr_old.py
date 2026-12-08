"""M10.32b: older electronic House PTR layout (seen in 2016–2022 filings) -> trade rows, from text POSITIONS.

Why positions: in this layout pypdf's plain text glues the previous row's "Subholding Of / Description" value to the next
asset name ("...IRA - X141 Corrections Corporation of Amer"), and the embedded font prints letters in random case
(`gA12`, `(aRlP)`, `[sT]`). With x/y positions the table is unambiguous (live samples 2016, 2017, 2018, 2019, 2020, 2021,
2022, studied 2026-12-08):
  * The column x positions differ per document -> read from each page's header row (Owner, Asset, Transaction, Date,
    Notification, Amount).
  * The asset cell is TOP-ALIGNED: its first line is on the same y as the two dates. So a row starts at its date line, and
    asset-column text below it belongs to that row (asset continuation, then "Filing Status / Subholding Of / Description /
    Location" lines). A row may continue on the next page (e.g. the amount's upper bound).
  * Text left of the Owner column (footnote, "Asset Class Details", "Initial Public Offerings", certification) ends the table.
Rules (board decision 2026-12-08, "No, skip those rows"): a row whose asset has no `[XX]` asset-type code is NOT stored
(2016–2017 filings have none); the skip is reported so the filing stays in manual review. Ticker and asset code are
upper-cased (only the letter case is restored; nothing else is changed); the asset text is kept as extracted. Amount labels
are kept verbatim; min/max only for the official labels. Anything that does not fit -> issue, never a guess.
"""
import io
import re
from datetime import date, datetime

from .house_ptr_pdf import OWNERS, MAX_PAGES, ParseResult

OLD_PARSER_VERSION = "m10.32-old-1"
OLD_MARKER = re.compile(r"f\s*i\s*l\s*i\s*n\s*g\s*s\s*t\s*a\s*t\s*u\s*s\s*:", re.I)  # current layout prints "F S: New"
TYPES = {"P": "purchase", "S": "sale", "S (PARTIAL)": "partial_sale", "E": "exchange"}
# Subfield labels (spaces removed, lower case) -> trade column; None = recognised but not stored.
LABELS = {"filingstatus": None, "subholdingof": ("subholding_of_raw", 300), "description": ("description_raw", 500),
          "location": ("location_raw", 60), "comments": ("description_raw", 500)}
HEADER = ("owner", "asset", "transaction", "date", "notification", "amount")
# Wrapped header words ("Type", "Date", "Gains >", "$200?") on the lines under the header row; skipped on every page.
HEADER_WORDS = {"id", "owner", "asset", "transaction", "type", "date", "notification", "amount", "cap.", "gains>", "$200?"}
_DATE = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$")
_AMOUNT = re.compile(r"^(\$[\d,]+ - \$[\d,]+|(?:Spouse/DC )?Over \$[\d,]+)$", re.I)
_CODE = re.compile(r"\[\s*([A-Za-z]{2})\s*\]$")
_TICKER = re.compile(r"\(\s*([A-Za-z][A-Za-z0-9.]{0,9}(?: [A-Za-z0-9.]{1,9})?)\s*\)\s*\[\s*[A-Za-z]{2}\s*\]$")
_FILING_ID = re.compile(r"Filing I[Dd] #(\d+)", re.I)
_STATE = re.compile(r"State/District:\s*([A-Za-z]{2}\d{2})")
Y_TOLERANCE = 2.0

Run = tuple[float, float, str]  # x, y, text


def is_old_format(text: str) -> bool:
    return bool(OLD_MARKER.search(text))


def extract_runs(content: bytes) -> list[list[Run]]:
    """Positioned text runs per page. Raises ValueError for unreadable documents."""
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(content))
        if len(reader.pages) > MAX_PAGES:
            raise ValueError(f"{len(reader.pages)} sayfa (sınır {MAX_PAGES})")
        pages = []
        for page in reader.pages:
            runs: list[Run] = []

            def visit(t, cm, tm, font, size, runs=runs):
                if t and t.strip():
                    x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
                    y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
                    runs.append((x, y, t))
            page.extract_text(visitor_text=visit)
            pages.append(runs)
        return pages
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"PDF okunamadı ({type(exc).__name__})") from None


def _lines(runs: list[Run]) -> list[tuple[float, list[Run]]]:
    """Runs grouped into lines (y within Y_TOLERANCE), top to bottom; runs keep their extraction order inside a line."""
    out: list[tuple[float, list[Run]]] = []
    for r in sorted(runs, key=lambda r: -r[1]):  # stable: same-y runs keep extraction order
        if out and abs(out[-1][0] - r[1]) <= Y_TOLERANCE:
            out[-1][1].append(r)
        else:
            out.append((r[1], [r]))
    return out


def _join(runs: list[Run]) -> str:
    return " ".join("".join(t.replace("\n", "").replace("\x00", "") for _, _, t in runs).split())


def _key(s: str) -> str:
    return re.sub(r"\s", "", s).lower()


def _header(lines) -> tuple[float, dict[str, float]] | None:
    for y, runs in lines:
        cols: dict[str, float] = {}
        for x, _, t in runs:
            k = _key(t)
            for name in HEADER:
                if k.startswith(name) and name not in cols and not (name == "date" and k.startswith("datenot")):
                    cols[name] = x
            if k.startswith("cap.") and "cap" not in cols:
                cols["cap"] = x
        if all(n in cols for n in HEADER):
            return y, cols
    return None


def _column(x: float, cols: dict[str, float]) -> str | None:
    bounds = sorted((v - 5, n) for n, v in cols.items())
    if x < bounds[0][0]:
        return None  # left margin: footnote / section heading
    name = None
    for left, n in bounds:
        if x >= left:
            name = n
    return name


def _date(raw: str) -> date | None:
    try:
        return datetime.strptime(raw, "%m/%d/%Y").date()
    except ValueError:
        return None


def parse_runs(pages: list[list[Run]], text: str) -> ParseResult:
    res = ParseResult()
    res.filing_ids = set(_FILING_ID.findall(text))
    if m := _STATE.search(text):
        res.state_district = m.group(1).upper()
    rows: list[dict] = []
    current: dict | None = None
    stray = 0
    found_header = ended = False
    for runs in pages:
        if ended:
            break
        lines = _lines([r for r in runs if not _FILING_ID.search(r[2])])
        head = _header(lines)
        if head is None:
            continue
        found_header = True
        head_y, cols = head
        for y, line in lines:
            if y >= head_y - Y_TOLERANCE or all(_key(t) in HEADER_WORDS for _, _, t in line):
                continue  # header (incl. its wrapped words) and above (page title, filer information)
            # Left of the Owner column: the "ID" column of amended filings holds digits only; any other text there
            # (footnote, "Asset Class Details", "Initial Public Offerings", certification) ends the table.
            margin = [r for r in line if _column(r[0], cols) is None]
            if any(not _key(t).isdigit() for _, _, t in margin):
                ended = True
                break
            by: dict[str, list[Run]] = {}
            for r in line:
                if r not in margin:
                    by.setdefault(_column(r[0], cols), []).append(r)
            by.pop("cap", None)  # "Cap. Gains > $200?" holds checkbox glyphs only; not stored
            txt = {n: _join(rs) for n, rs in by.items()}
            if _DATE.match(txt.get("date", "")) and _DATE.match(txt.get("notification", "")):
                current = {"owner": txt.get("owner", ""), "asset": [txt.get("asset", "")], "type": [txt.get("transaction", "")],
                           "tdate": txt["date"], "ndate": txt["notification"], "amount": [txt.get("amount", "")],
                           "subs": {}, "last": None, "in_labels": False, "extra": []}
                rows.append(current)
                continue
            if not txt:
                continue
            if current is None:
                stray += 1
                continue
            asset_v = txt.get("asset", "")
            k = _key(asset_v.split(":", 1)[0]) if ":" in asset_v else None
            amount_tail = (txt.get("amount", "") if " ".join(current["amount"]).rstrip().endswith("-")
                           and re.fullmatch(r"\$[\d,]+", txt.get("amount", "")) else "")
            if amount_tail:
                current["amount"].append(amount_tail)
            if k in LABELS or current["in_labels"]:
                # Subfield lines may run across the full width (long descriptions): the whole line, left to right,
                # belongs to the label value.
                whole = _join([r for r in sorted((r for rs in by.values() for r in rs), key=lambda r: r[0])
                               if not (amount_tail and _column(r[0], cols) == "amount")])
                if k in LABELS:
                    current["in_labels"], current["last"] = True, k
                    current["subs"][k] = whole.split(":", 1)[1].strip()
                elif whole:
                    current["subs"][current["last"]] = (current["subs"][current["last"]] + " " + whole).strip()
                continue
            for n, v in txt.items():
                if not v or (n == "amount" and amount_tail):
                    continue
                if n == "asset":
                    current["asset"].append(v)
                elif n == "amount":
                    current["amount"].append(v)
                elif n == "transaction":
                    current["type"].append(v)
                elif n == "owner" and not current["owner"]:
                    current["owner"] = v
                else:
                    current["extra"].append(f"{n}: {v[:30]}")
    if not found_header:
        res.issues.append("eski biçim: işlem tablosu başlığı bulunamadı")
        return res
    if stray:
        res.issues.append(f"eski biçim: ilk satırdan önce {stray} satır metin")
    skipped = 0
    for idx, r in enumerate(rows, 1):
        row, problem = _row(idx, r)
        if problem == "no_code":
            skipped += 1
        elif problem:
            res.issues.append(f"satır {idx}: {problem}")
        else:
            res.rows.append(row)
    if skipped:
        res.issues.append(f"{skipped} satırda varlık türü kodu ([ST] vb.) yok; kurul kararıyla alınmadı")
    if not rows:
        res.issues.append("eski biçim: işlem satırı bulunamadı")
    return res


def _row(idx: int, r: dict) -> tuple[dict | None, str | None]:
    asset = " ".join(" ".join(r["asset"]).split())
    amount = " ".join(" ".join(r["amount"]).split())
    ttype = " ".join(" ".join(r["type"]).split())
    owner = r["owner"].upper()
    tdate, ndate = _date(r["tdate"]), _date(r["ndate"])
    code = _CODE.search(asset)
    if not asset:
        return None, "varlık adı yok"
    if code is None:
        return None, "no_code"
    if r["extra"]:
        return None, "beklenmeyen sütun metni (" + "; ".join(r["extra"])[:60] + ")"
    if owner and owner not in OWNERS:
        return None, f"sahip kodu tanınmadı ({r['owner'][:10]!r})"
    if ttype.upper() not in TYPES:
        return None, f"işlem türü tanınmadı ({ttype[:20]!r})"
    if not _AMOUNT.match(amount):
        return None, f"tutar biçimi tanınmadı ({amount[:40]!r})"
    if tdate is None or ndate is None:
        return None, "geçersiz tarih"
    t = _TICKER.search(asset)
    ticker = t.group(1).replace(" ", "").upper() if t else None
    subs = r["subs"]
    out = dict(
        row_index=idx, owner_code_raw=owner or None, owner=OWNERS[owner] if owner else "self", owner_inferred=not owner,
        asset_name_raw=asset[:500], ticker=ticker, ticker_source="document" if ticker else None,
        asset_type_code=code.group(1).upper(), transaction_type_raw=ttype, transaction_type=TYPES[ttype.upper()],
        transaction_date=tdate, notified_date=ndate, amount_range_label=amount, cap_gains_over_200_raw=None,
        subholding_of_raw=None, location_raw=None, description_raw=None, extraction_confidence="medium",
    )
    for k, v in subs.items():
        spec = LABELS.get(k)
        if spec and v:
            col, limit = spec
            out[col] = ((out[col] + " | " + v) if out[col] else v)[:limit]
    return out, None
