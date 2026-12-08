"""M5.4: read-only Congress API, manual review list, PDF download failure counter, streamed size cap.

DEMO DATA: all members, assets, tickers and DocIDs below are fictional. No network (httpx.MockTransport only).
"""
from datetime import date, timedelta

import httpx
import pytest
from sqlalchemy import select

from app.ingestion import house_ptr_pdf as p
from app.ingestion.base import Window
from app.ingestion.errors import ProviderError
from app.ingestion.runner import run_adapter
from app.models import CongressFiling, CongressTrade

from .ingestion.helpers import NOW, client


def filing(db, doc_id, first="Demo", last="Alpha", filed=date(2026, 4, 10), status="parsed", notes=None, **kw):
    f = CongressFiling(chamber="house", source_doc_id=doc_id, filing_type_code="P", filing_type="ptr",
                       member_first_name=first, member_last_name=last, state_district="ZZ01", filing_year=2026,
                       filed_date=filed, index_file="2026FD.zip", document_url=f"{p.PDF_URL_PREFIX}2026/{doc_id}.pdf",
                       retrieved_at=NOW, parse_status=status, parse_notes=notes, **kw)
    db.add(f)
    db.flush()
    return f


def trade(db, f, idx, ticker="DWGT", ttype="purchase", tdate=date(2026, 3, 1), label="$1,001 - $15,000"):
    db.add(CongressTrade(filing_id=f.id, row_index=idx, owner="self", owner_inferred=True,
                         asset_name_raw=f"DEMO Asset {idx} ({ticker}) [ST]" if ticker else f"DEMO Bond {idx}",
                         ticker=ticker, ticker_source="document" if ticker else None, transaction_type_raw="P",
                         transaction_type=ttype, transaction_date=tdate, notified_date=tdate + timedelta(days=3),
                         amount_range_label=label, extraction_confidence="high"))


@pytest.fixture()
def data(db):
    a = filing(db, "20000001", filed=date(2026, 4, 10))
    b = filing(db, "20000002", first="Demo", last="Beta", filed=date(2026, 5, 20))
    trade(db, a, 1, "DWGT", "purchase", date(2026, 3, 1), "Spouse/DC Over $1,000,000")
    trade(db, a, 2, None, "sale", date(2026, 3, 15), "$15,001 - $50,000")
    trade(db, b, 1, "DRLC", "partial_sale", date(2026, 5, 1), "$1,000,001 - $5,000,000")
    filing(db, "9000003", last="Gamma", status="needs_manual_review", notes="Metin katmanı yok", document_format="scanned_pdf")
    filing(db, "20000004", last="Delta", status=p.FAILING_STATUS, notes="download_failed: 3 deneme", download_attempts=3)
    filing(db, "20000005", last="Epsilon", status="not_parsed")
    db.commit()


def get(api, **params):
    r = api.get("/api/congress/trades", params=params)
    assert r.status_code == 200, r.text
    return r.json()


def test_rows_keep_dates_separate_and_amount_label_verbatim(api, data):
    body = get(api, sort="transaction_date", order="asc")
    assert body["total"] == 3 and "yatırım sinyali değildir" in body["notice"]
    first = body["items"][0]
    assert first["member_name"] == "Demo Alpha" and first["chamber"] == "house"
    assert (first["transaction_date"], first["notified_date"], first["filed_date"]) == ("2026-03-01", "2026-03-04", "2026-04-10")
    assert first["amount_range_label"] == "Spouse/DC Over $1,000,000"  # unchanged, no estimate
    assert first["owner"] == "self" and first["owner_inferred"] is True
    assert first["document_url"].startswith(p.PDF_URL_PREFIX) and first["parse_status"] == "parsed"
    assert not {"amount_min", "amount_max", "score"} & first.keys()
    assert body["items"][1]["ticker"] is None  # no ticker in document -> none invented


@pytest.mark.parametrize("params, expected", [
    ({"member": "beta"}, 1),
    ({"member": "demo alp"}, 2),
    ({"ticker": "dwgt"}, 1),
    ({"transaction_type": "sale"}, 1),
    ({"tx_from": "2026-03-10", "tx_to": "2026-04-30"}, 1),
    ({"filed_from": "2026-05-01"}, 1),
    ({"filed_to": "2026-04-10"}, 2),
    ({"member": "_"}, 0),
    ({"member": "%"}, 0),  # LIKE wildcard in input is just text in a bound parameter; no row has it in its name
])
def test_filters(api, data, params, expected):
    assert get(api, **params)["total"] == expected


def test_pagination_and_default_order(api, data):
    page1, page2 = get(api, limit=2), get(api, limit=2, offset=2)
    assert page1["total"] == page2["total"] == 3 and len(page1["items"]) == 2 and len(page2["items"]) == 1
    assert page1["items"][0]["filed_date"] == "2026-05-20"  # newest filing first
    assert {i["id"] for i in page1["items"]}.isdisjoint(i["id"] for i in page2["items"])


@pytest.mark.parametrize("params", [
    {"transaction_type": "buy"}, {"sort": "amount_range_label"}, {"sort": "id; DROP TABLE x"}, {"order": "up"},
    {"limit": 0}, {"limit": 201}, {"offset": -1}, {"tx_from": "2026-02-30"}, {"ticker": "A'B"},
    {"tx_from": "2026-05-01", "tx_to": "2026-04-01"}, {"filed_from": "2026-05-01", "filed_to": "2026-04-01"},
    {"member": "x" * 101},
])
def test_invalid_input_is_422(api, data, params):
    assert api.get("/api/congress/trades", params=params).status_code == 422


def test_empty_database_returns_empty_page(api):
    body = get(api)
    assert body["total"] == 0 and body["items"] == [] and body["notice"]


def test_manual_review_lists_review_and_failing_with_reasons(api, data):
    r = api.get("/api/congress/review")
    assert r.status_code == 200
    body = r.json()
    assert (body["total"], body["limit"], body["offset"]) == (2, 50, 0)
    items = {i["source_doc_id"]: i for i in body["items"]}
    assert set(items) == {"9000003", "20000004"}
    assert items["9000003"]["parse_notes"] == "Metin katmanı yok" and items["9000003"]["trade_rows"] == 0
    assert items["20000004"]["parse_status"] == "failing" and items["20000004"]["download_attempts"] == 3
    assert items["20000004"]["document_url"].startswith(p.PDF_URL_PREFIX)


def test_manual_review_is_paged(api, data):
    first = api.get("/api/congress/review?limit=1").json()
    second = api.get("/api/congress/review?limit=1&offset=1").json()
    assert first["total"] == second["total"] == 2 and len(first["items"]) == len(second["items"]) == 1
    assert first["items"][0]["source_doc_id"] != second["items"][0]["source_doc_id"]
    assert api.get("/api/congress/review?limit=500").status_code == 422


def test_api_is_read_only(api, data):
    assert api.post("/api/congress/trades").status_code == 405
    assert api.delete("/api/congress/review").status_code == 405


# ---------- download failure counter ----------

def down(req):
    raise httpx.ConnectError("down")


def run(db, handler, limit=10):
    http, _ = client(handler)
    a = p.HousePtrPdfAdapter(True, http, limit, now_fn=lambda: NOW, text_fn=lambda c: "")
    return a, run_adapter(db, a, Window(NOW - timedelta(days=1), NOW), force=True, now_fn=lambda: NOW)


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


def test_repeated_download_failure_becomes_failing_and_leaves_the_limit(live_db):
    broken = filing(live_db, "20000009", filed=date(2026, 6, 1), status="not_parsed")
    for i in range(p.MAX_DOWNLOAD_ATTEMPTS + 1):  # one working (older) PDF per run proves the site is up
        filing(live_db, f"2000001{i}", filed=date(2026, 5, 1 + i), status="not_parsed")
    live_db.commit()

    def handler(req):
        return down(req) if req.url.path.endswith("20000009.pdf") else httpx.Response(200, content=b"%PDF-1.7 demo")

    for n in range(1, p.MAX_DOWNLOAD_ATTEMPTS):
        run(live_db, handler, limit=2)
        live_db.refresh(broken)
        assert (broken.download_attempts, broken.parse_status) == (n, "not_parsed")
    run(live_db, handler, limit=2)
    live_db.refresh(broken)
    assert broken.parse_status == "failing" and broken.parse_notes.startswith("download_failed:")
    assert broken.download_attempts == p.MAX_DOWNLOAD_ATTEMPTS
    a, _ = run(live_db, handler, limit=2)
    assert "20000009" not in [f.source_doc_id for f in a.pending(live_db)]  # failing: no longer selected
    assert a.attempted == 1  # the slot went to the remaining working filing, not the failing one


def test_outage_where_every_download_fails_does_not_count_against_documents(live_db):
    docs = [filing(live_db, f"2000002{i}", status="not_parsed") for i in range(2)]
    live_db.commit()
    for _ in range(p.MAX_DOWNLOAD_ATTEMPTS + 1):
        run(live_db, down)
    for f in docs:
        live_db.refresh(f)
        assert (f.download_attempts, f.parse_status) == (0, "not_parsed")


def test_success_resets_counter_and_manual_reset_makes_filing_pending(live_db):
    f = filing(live_db, "20000007", status=p.FAILING_STATUS, download_attempts=3)
    live_db.commit()
    http, _ = client(lambda req: httpx.Response(200, content=b"%PDF-1.7 demo"))
    a = p.HousePtrPdfAdapter(True, http, 10, now_fn=lambda: NOW, text_fn=lambda c: "")
    assert a.pending(live_db) == []
    f.parse_status, f.download_attempts = "not_parsed", 0  # documented manual reset
    live_db.commit()
    assert [x.source_doc_id for x in a.pending(live_db)] == ["20000007"]
    f.download_attempts = 2
    live_db.commit()
    run_adapter(live_db, a, Window(NOW - timedelta(days=1), NOW), force=True, now_fn=lambda: NOW)
    live_db.refresh(f)
    assert f.download_attempts == 0 and f.parse_status == "needs_manual_review"  # empty text -> scanned, not failing


def test_rate_limit_does_not_count_as_document_failure(live_db):
    f = filing(live_db, "20000006", status="not_parsed")
    live_db.commit()
    run(live_db, lambda req: httpx.Response(429))
    live_db.refresh(f)
    assert f.download_attempts == 0


# ---------- streamed size cap ----------

def test_size_cap_stops_reading_streamed_body():
    chunks_sent = []

    def gen():
        for _ in range(100):
            chunks_sent.append(1)
            yield b"x" * 1024

    http, _ = client(lambda req: httpx.Response(200, content=gen()))
    with pytest.raises(ProviderError, match="boyut sınırını"):
        http.get("https://example.test/a", max_bytes=4096)
    assert len(chunks_sent) < 100  # aborted early, body not fully read


def test_size_cap_rejects_declared_length_and_passes_small_body():
    http, _ = client(lambda req: httpx.Response(200, content=b"y" * 10, headers={"content-length": "999999"}))
    with pytest.raises(ProviderError):
        http.get("https://example.test/a", max_bytes=100)
    http, _ = client(lambda req: httpx.Response(200, content=b"%PDF-ok", headers={"etag": '"e1"'}))
    resp = http.get("https://example.test/a", max_bytes=100)
    assert resp.content == b"%PDF-ok" and resp.headers["etag"] == '"e1"'


def test_index_and_pdf_adapters_pass_a_size_cap():
    seen = {}

    class Spy:
        def get(self, url, headers=None, max_bytes=None):
            seen["max_bytes"] = max_bytes
            return httpx.Response(200, content=b"%PDF-1.7")

    p.HousePtrPdfAdapter(True, Spy(), 1)._download(f"{p.PDF_URL_PREFIX}2026/1.pdf")
    assert seen["max_bytes"] == p.MAX_PDF_BYTES
    src = open(p.__file__.replace("house_ptr_pdf", "house_fd_index"), encoding="utf-8").read()
    assert "max_bytes=MAX_ZIP_BYTES" in src
