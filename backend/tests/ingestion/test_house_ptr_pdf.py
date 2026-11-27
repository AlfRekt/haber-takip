"""M5.3: House PTR PDF parser + adapter. No network: httpx.MockTransport, extracted-text constants, generated PDFs.

DEMO DATA: all text below is hand-written in the shape pypdf produced for real electronic PTRs (labels lose letters,
NUL bytes included). Names, assets, tickers and DocIDs are fictional; no real PDF is stored in the repo.
"""
import io
from datetime import date, datetime, timedelta
from types import SimpleNamespace

import httpx
import pytest
from pypdf import PdfWriter
from sqlalchemy import func, select

from app.ingestion import house_ptr_pdf as p
from app.ingestion.base import Window
from app.ingestion.runner import make_http_factory, run_adapter, run_due
from app.ingestion.schedule import freshness
from app.models import CongressFiling, CongressTrade, IngestionRun

from .helpers import NOW, client

DEMO_PTR = """P\x00\x00\x00 T\x00\x00 R\x00\x00
Clerk of the House of Representatives � Legislative Resource Center
F\x00\x00\x00 I\x00\x00\x00
Name: Hon. Demo Person
Status: Member
State/District: ZZ01
T\x00\x00\x00
ID Owner Asset Transaction
Type
Date Notification
Date
Amount Cap.
Gains >
$200?
SP Demo Widgets Inc. - Common
Stock (DWGT) [ST]
P 01/05/2026 01/20/2026 $1,001 - $15,000
F\x00\x00 S\x00\x00: New
S\x00\x00\x00 O\x00: Demo Brokerage > IRA
Demo Rail Corp (DRLC) [ST] S 02/10/2026 02/12/2026 $15,001 -
$50,000
F S: New
D: Demo description text.
JT DEMO CNTY SCH DIST GO
05.00000% 09/01/2031 [GS]
S (partial) 03/01/2026 03/02/2026 Over $50,000,000
F S: New
L: US
Filing ID #20000001
ID Owner Asset Transaction
Type
Date Notification
Date
Amount Cap.
Gains >
$200?
DC Demo Holdings Class A Shares (DHA)
[ST]
E 04/01/2026 04/03/2026 $1,000,001 -
$5,000,000
F S: New
* For the complete list of asset type abbreviations, please visit https://fd.house.gov/reference/asset-type-codes.aspx.
I\x00 V\x00 D\x00
Demo Brokerage > IRA (Owner: SP)
D: Not a trade row
Digitally Signed: Hon. Demo Person , 04/10/2026
"""


def blank_pdf() -> bytes:
    w = PdfWriter()
    w.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


# ---------- parser (pure) ----------

def test_parser_extracts_all_rows_with_raw_fields():
    res = p.parse_ptr_text(DEMO_PTR)
    assert res.issues == [] and res.filing_ids == {"20000001"} and res.state_district == "ZZ01"
    r1, r2, r3, r4 = res.rows
    assert [r["row_index"] for r in res.rows] == [1, 2, 3, 4]
    # multi-line asset, owner code as written, ticker only because the document writes it
    assert r1["asset_name_raw"] == "Demo Widgets Inc. - Common Stock (DWGT) [ST]"
    assert (r1["owner_code_raw"], r1["owner"], r1["owner_inferred"]) == ("SP", "spouse", False)
    assert (r1["ticker"], r1["ticker_source"], r1["asset_type_code"]) == ("DWGT", "document", "ST")
    assert r1["subholding_of_raw"] == "Demo Brokerage > IRA" and r1["description_raw"] is None
    # one-line asset on the anchor line; empty owner column -> self, flagged as inferred
    assert r2["asset_name_raw"] == "Demo Rail Corp (DRLC) [ST]"
    assert (r2["owner_code_raw"], r2["owner"], r2["owner_inferred"]) == (None, "self", True)
    assert r2["description_raw"] == "Demo description text."
    # no ticker written -> none invented
    assert (r3["ticker"], r3["ticker_source"], r3["asset_type_code"]) == (None, None, "GS")
    assert r3["location_raw"] == "US" and r4["owner"] == "dependent_child"


def test_transaction_types_raw_and_normalized():
    got = [(r["transaction_type_raw"], r["transaction_type"]) for r in p.parse_ptr_text(DEMO_PTR).rows]
    assert got == [("P", "purchase"), ("S", "sale"), ("S (partial)", "partial_sale"), ("E", "exchange")]
    text = DEMO_PTR.replace("E 04/01/2026", "X 04/01/2026")
    assert p.parse_ptr_text(text).rows[3]["transaction_type"] == "other"


def test_transaction_and_notification_dates_stay_separate():
    r = p.parse_ptr_text(DEMO_PTR).rows[0]
    assert (r["transaction_date"], r["notified_date"]) == (date(2026, 1, 5), date(2026, 1, 20))


def test_amount_labels_verbatim_and_range_only_for_official_labels():
    rows = p.parse_ptr_text(DEMO_PTR).rows
    assert [r["amount_range_label"] for r in rows] == [
        "$1,001 - $15,000", "$15,001 - $50,000", "Over $50,000,000", "$1,000,001 - $5,000,000"]  # wrapped joined
    assert p.label_range("$1,001 - $15,000") == (1_001, 15_000)
    assert p.label_range("$1,000,001 - $5,000,000") == (1_000_001, 5_000_000)
    assert p.label_range("Over $50,000,000") == (None, None)  # not a verified official label
    assert p.label_range("$1,001 - $15,001") == (None, None)


def test_unparseable_row_is_reported_and_never_absorbed_into_next_asset():
    text = DEMO_PTR.replace("S 02/10/2026 02/12/2026 $15,001 -", "S 02/10/2026 02/12/2026 about 20k")
    res = p.parse_ptr_text(text)
    assert len(res.rows) == 3 and res.issues == ["satır 2: tutar biçimi tanınmadı ('about 20k')"]
    assert res.rows[1]["asset_name_raw"].startswith("DEMO CNTY")  # rejected row's sub-lines were consumed
    assert [r["row_index"] for r in res.rows] == [1, 3, 4]


def test_missing_upper_bound_and_long_asset_block_go_to_manual_review():
    res = p.parse_ptr_text(DEMO_PTR.replace("$1,000,001 -\n$5,000,000", "$1,000,001 -"))
    assert "satır 4: tutar aralığı eksik ('$1,000,001 -')" in res.issues
    long_asset = DEMO_PTR.replace("Demo Rail Corp (DRLC) [ST] S", "a\nb\nc\nDemo Rail Corp (DRLC) [ST] S")
    assert any("varlık adı 4 satır" in i for i in p.parse_ptr_text(long_asset).issues)
    assert p.parse_ptr_text("no table here").issues == ["işlem tablosu başlığı bulunamadı"]


@pytest.mark.parametrize("next_block", [
    "continues here\nJT Demo Next Corp (DNC) [ST]",  # owner code not on the first line
    "continues here\nDemo Next Corp (DNC) [ST]",  # no owner code after a long description
])
def test_possible_wrapped_description_rejects_next_row_instead_of_guessing(next_block):
    text = DEMO_PTR.replace("D: Demo description text.\nJT DEMO CNTY SCH DIST GO\n05.00000% 09/01/2031 [GS]",
                            "D: A long demo description that may wrap onto\n" + next_block)
    res = p.parse_ptr_text(text)
    assert res.issues == ["satır 3: varlık adından önce fazladan metin olabilir (açıklama taşması)"]
    assert [r["row_index"] for r in res.rows] == [1, 2, 4]


def test_short_description_does_not_block_next_ownerless_two_line_asset():
    text = DEMO_PTR.replace("JT DEMO CNTY SCH DIST GO", "DEMO CNTY SCH DIST GO")
    res = p.parse_ptr_text(text)
    assert res.issues == [] and res.rows[2]["asset_name_raw"].startswith("DEMO CNTY")


def test_text_layer_detection_on_generated_pdfs():
    assert p.extract_text(blank_pdf()).strip() == ""
    assert p.has_text_layer("") is False and p.has_text_layer("\x00 \n" * 50) is False
    assert p.has_text_layer(DEMO_PTR) is True
    with pytest.raises(ValueError):
        p.extract_text(b"%PDF-1.4 broken")


# ---------- adapter ----------

@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


def add_filing(db, doc_id="20000001", sd="ZZ01", filed=date(2026, 4, 10)):
    f = CongressFiling(chamber="house", source_doc_id=doc_id, filing_type_code="P", filing_type="ptr",
                       member_last_name="DemoPerson", state_district=sd, filing_year=2026, filed_date=filed,
                       index_file="2026FD.zip", document_url=f"{p.PDF_URL_PREFIX}2026/{doc_id}.pdf", retrieved_at=NOW)
    db.add(f)
    db.commit()
    return f


PDF_BYTES = b"%PDF-1.7 demo"


def adapter(handler, text=DEMO_PTR, limit=10, enabled=True):
    http, _ = client(handler, min_interval=2.0)
    return p.HousePtrPdfAdapter(enabled, http, limit, now_fn=lambda: NOW, text_fn=lambda content: text)


def ok(req):
    return httpx.Response(200, content=PDF_BYTES)


def run(db, a):
    return run_adapter(db, a, Window(NOW - timedelta(days=1), NOW), force=True, now_fn=lambda: NOW)


def trades(db):
    return list(db.scalars(select(CongressTrade).order_by(CongressTrade.row_index)))


def test_electronic_pdf_is_parsed_and_stored(live_db):
    f = add_filing(live_db)
    seen = []
    r = run(live_db, adapter(lambda req: seen.append(req) or ok(req)))
    assert r.status == "ok" and "parsed=1" in r.message
    assert seen[0].headers["user-agent"] == p.USER_AGENT and "@" not in p.USER_AGENT
    live_db.refresh(f)
    assert (f.document_format, f.document_format_basis, f.parse_status) == ("electronic_pdf", "text_layer", "parsed")
    assert f.parser_version == p.PARSER_VERSION and f.parsed_at == NOW and len(f.content_sha256) == 64
    rows = trades(live_db)
    assert len(rows) == 4 and (rows[0].amount_min, rows[0].amount_max) == (1_001, 15_000)
    assert (rows[2].amount_range_label, rows[2].amount_min, rows[2].amount_max) == ("Over $50,000,000", None, None)
    assert rows[0].extraction_confidence == "high"


def test_scanned_pdf_needs_manual_review_and_no_rows(live_db):
    f = add_filing(live_db, "9000002")
    a = p.HousePtrPdfAdapter(True, client(lambda req: httpx.Response(200, content=blank_pdf()))[0], 10,
                             now_fn=lambda: NOW)  # real pypdf extraction
    r = run(live_db, a)
    live_db.refresh(f)
    assert r.status == "ok" and (f.document_format, f.parse_status) == ("scanned_pdf", "needs_manual_review")
    assert "OCR" in f.parse_notes and trades(live_db) == []
    assert a.pending(live_db) == []  # scanned PDFs are not downloaded again, even after a parser version change


def test_rerun_is_idempotent_and_parser_version_change_reprocesses(live_db, monkeypatch):
    add_filing(live_db)
    calls = []
    a = adapter(lambda req: calls.append(req) or ok(req))
    run(live_db, a)
    run(live_db, a)
    assert len(calls) == 1 and len(trades(live_db)) == 4  # same version: not selected again
    monkeypatch.setattr(p, "PARSER_VERSION", "m5.3-test")
    run(live_db, a)
    assert len(calls) == 2 and len(trades(live_db)) == 4  # re-parsed, rows replaced not duplicated
    assert live_db.scalar(select(CongressFiling.parser_version)) == "m5.3-test"


def test_identity_mismatch_stores_nothing(live_db):
    f = add_filing(live_db, sd="ZZ09")
    run(live_db, adapter(ok))
    live_db.refresh(f)
    assert f.parse_status == "needs_manual_review" and "eşleşmiyor" in f.parse_notes and trades(live_db) == []


def test_partially_unparseable_document_keeps_clean_rows_and_flags_review(live_db):
    f = add_filing(live_db)
    text = DEMO_PTR.replace("$15,001 -\n$50,000", "about 20k")
    run(live_db, adapter(ok, text=text))
    live_db.refresh(f)
    assert f.parse_status == "needs_manual_review" and "satır 2" in f.parse_notes and len(trades(live_db)) == 3


def test_network_error_marks_source_failing_and_leaves_filing_pending(live_db):
    f = add_filing(live_db)

    def down(req):
        raise httpx.ConnectError("down")

    r = run(live_db, adapter(down))
    assert r.status == "error" and trades(live_db) == []
    live_db.refresh(f)
    assert f.parser_version is None and f.parse_status == "not_parsed"
    last = live_db.scalar(select(IngestionRun).order_by(IngestionRun.id.desc()))
    assert freshness(configured=True, last_success_at=None, last_attempt_status=last.status,
                     stale_after_h=72, now=NOW) == "failing"


@pytest.mark.parametrize("resp", [httpx.Response(200, content=b"<html>maintenance</html>"),
                                  httpx.Response(200, content=b"%PDF-" + b"x" * p.MAX_PDF_BYTES)])
def test_non_pdf_or_oversized_response_is_a_failure_not_a_parse(live_db, resp):
    add_filing(live_db)
    r = run(live_db, adapter(lambda req: resp))
    assert r.status == "error" and live_db.scalar(select(CongressFiling.parser_version)) is None


def test_limit_is_applied_newest_first_and_hard_capped(live_db):
    for i in range(3):
        add_filing(live_db, f"2000000{i}", filed=date(2026, 4, 1 + i))
    calls = []
    run(live_db, adapter(lambda req: calls.append(str(req.url)) or ok(req), limit=2))
    assert [c.rsplit("/", 1)[1] for c in calls] == ["20000002.pdf", "20000001.pdf"]
    assert p.HousePtrPdfAdapter(True, None, 10_000).limit == p.HARD_MAX_PER_RUN


def test_cli_limit_only_lowers_the_pdf_cap():
    other = SimpleNamespace(limit=50)  # e.g. Alpha Vantage has an unrelated `limit` field
    pdf = p.HousePtrPdfAdapter(True, None, 10)
    p.apply_pdf_limit([other, pdf], 3)
    assert (pdf.limit, other.limit) == (3, 50)
    p.apply_pdf_limit([pdf], 99)
    assert pdf.limit == 3


def test_disabled_flag_sends_no_request_even_in_due_mode(live_db):
    add_filing(live_db)
    calls = []
    reports = run_due(live_db, [adapter(lambda req: calls.append(req) or ok(req), enabled=False)],
                      now_fn=lambda: NOW)
    assert reports[0].status == "disabled" and "HOUSE_FD_PDF_ENABLED" in reports[0].message and calls == []


def test_ensure_columns_upgrades_m52_filings_table():
    from sqlalchemy import create_engine, inspect, text
    from app.db import ensure_columns
    eng = create_engine("sqlite://")
    with eng.begin() as c:
        c.execute(text("CREATE TABLE congress_filings (id INTEGER PRIMARY KEY, source_doc_id VARCHAR(20))"))
        c.execute(text("INSERT INTO congress_filings (source_doc_id) VALUES ('20000001')"))
    ensure_columns(eng)
    ensure_columns(eng)  # idempotent
    cols = {c["name"] for c in inspect(eng).get_columns("congress_filings")}
    assert {"content_sha256", "parser_version", "parsed_at"} <= cols
    with eng.connect() as c:
        assert c.execute(text("SELECT parser_version FROM congress_filings")).scalar() is None


def test_build_defaults_off_and_uses_generic_ua():
    from app.config import Settings
    s = Settings(_env_file=None)
    assert s.house_fd_pdf_enabled is False and s.house_fd_pdf_max_per_run <= p.HARD_MAX_PER_RUN
    cfg = SimpleNamespace(house_fd_pdf_enabled=True, house_fd_pdf_max_per_run=5,
                          sec_user_agent="Real Person real@example.com")
    a = p.build(cfg, make_http_factory(5.0))
    assert "Real Person" not in str(a.http._client.headers) and a.http.min_interval >= 2.0 and a.limit == 5
    a.http.close()
