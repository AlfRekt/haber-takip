"""M5.2: House PTR index adapter. No network: httpx.MockTransport + a tiny DEMO index.

DEMO DATA: the XML below is hand-written. Names are fictional placeholders (no real person); DocIDs are made up.
"""
import io
import zipfile
from datetime import date, timedelta
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion import house_fd_index as h
from app.ingestion.runner import make_http_factory, run_adapter, run_due
from app.ingestion.base import Window
from app.ingestion.schedule import freshness
from app.models import CongressFiling, CongressIndexFile, IngestionRun

from .helpers import NOW, client

DEMO_XML = """﻿<?xml version="1.0" encoding="utf-8"?>
<FinancialDisclosure>
  <Member><Prefix>Hon.</Prefix><Last>DemoAlpha</Last><First>Test A.</First><Suffix /><FilingType>P</FilingType>
    <StateDst>ZZ01</StateDst><Year>2026</Year><FilingDate>3/31/2026</FilingDate><DocID>20000001</DocID></Member>
  <Member><Prefix /><Last>DemoBeta</Last><First>Test</First><Suffix>Jr.</Suffix><FilingType>P</FilingType>
    <StateDst>ZZ02</StateDst><Year>2026</Year><FilingDate>11/5/2026</FilingDate><DocID>9000002</DocID></Member>
  <Member><Prefix /><Last>DemoGamma</Last><First>Test</First><Suffix /><FilingType>P</FilingType>
    <StateDst>ZZ03</StateDst><Year>2026</Year><FilingDate></FilingDate><DocID>20000003</DocID></Member>
  <Member><Prefix>Mr.</Prefix><Last>DemoDelta</Last><First>Test</First><Suffix /><FilingType>C</FilingType>
    <StateDst>ZZ04</StateDst><Year>2026</Year><FilingDate>5/15/2026</FilingDate><DocID>10000004</DocID></Member>
  <Member><Prefix /><Last>DemoEpsilon</Last><First>Test</First><Suffix /><FilingType>W</FilingType>
    <StateDst></StateDst><Year>2026</Year><FilingDate></FilingDate><DocID>8005</DocID></Member>
</FinancialDisclosure>
"""


def demo_zip(xml: str = DEMO_XML, member: str = "2026FD.xml") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(member, xml.encode("utf-8"))
        zf.writestr("2026FD.txt", "ignored")
    return buf.getvalue()


HEADERS = {"ETag": '"demo-etag"', "Last-Modified": "Thu, 26 Nov 2026 14:00:32 GMT"}


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


def adapter(handler, enabled=True):
    http, _ = client(handler, min_interval=2.0)
    return h.HouseFdIndexAdapter(enabled, http, 2026, now_fn=lambda: NOW)


def run(db, a):
    return run_adapter(db, a, Window(NOW - timedelta(days=1), NOW), force=True, now_fn=lambda: NOW)


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_only_ptr_rows_are_stored_with_raw_fields_url_and_dates(live_db):
    seen = []

    def handler(req):
        seen.append(req)
        return httpx.Response(200, content=demo_zip(), headers=HEADERS)

    r = run(live_db, adapter(handler))
    assert r.status == "ok" and (r.fetched, r.new_raw, r.skipped) == (3, 3, 2)
    assert str(seen[0].url) == "https://disclosures-clerk.house.gov/public_disc/financial-pdfs/2026FD.zip"
    ua = seen[0].headers["user-agent"]
    assert ua == h.USER_AGENT and "@" not in ua
    rows = {f.source_doc_id: f for f in live_db.scalars(select(CongressFiling))}
    assert set(rows) == {"20000001", "9000002", "20000003"}  # C and W skipped
    a, b, g = rows["20000001"], rows["9000002"], rows["20000003"]
    assert a.document_url == "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/2026/20000001.pdf"
    assert a.filed_date == date(2026, 3, 31) and b.filed_date == date(2026, 11, 5) and g.filed_date is None
    assert (a.member_prefix_raw, a.member_first_name, a.member_last_name, a.member_suffix) == ("Hon.", "Test A.", "DemoAlpha", None)
    assert b.member_suffix == "Jr." and b.member_prefix_raw is None
    assert (a.chamber, a.filing_type_code, a.filing_type, a.state_district, a.filing_year) == ("house", "P", "ptr", "ZZ01", 2026)
    assert (a.document_format, a.document_format_basis, a.parse_status) == ("unknown", None, "not_parsed")
    assert a.index_file == "2026FD.zip" and a.index_last_modified == HEADERS["Last-Modified"] and a.retrieved_at == NOW
    state = live_db.scalar(select(CongressIndexFile))
    assert state.etag == '"demo-etag"' and state.last_modified == HEADERS["Last-Modified"]


def test_second_run_is_idempotent_and_sends_conditional_headers(live_db):
    seen = []

    def handler(req):
        seen.append(req)
        return httpx.Response(200, content=demo_zip(), headers=HEADERS)

    run(live_db, adapter(handler))
    r2 = run(live_db, adapter(handler))
    assert count(live_db, CongressFiling) == 3 and (r2.new_raw, r2.duplicates) == (0, 3)
    assert seen[1].headers["if-none-match"] == '"demo-etag"'
    assert seen[1].headers["if-modified-since"] == HEADERS["Last-Modified"]


def test_changed_index_updates_existing_row_without_duplicating(live_db):
    run(live_db, adapter(lambda req: httpx.Response(200, content=demo_zip(), headers=HEADERS)))
    xml = DEMO_XML.replace("<FilingDate></FilingDate><DocID>20000003", "<FilingDate>11/20/2026</FilingDate><DocID>20000003")
    r = run(live_db, adapter(lambda req: httpx.Response(200, content=demo_zip(xml), headers=HEADERS)))
    assert count(live_db, CongressFiling) == 3 and "güncellenen=1" in r.message
    g = live_db.scalar(select(CongressFiling).where(CongressFiling.source_doc_id == "20000003"))
    assert g.filed_date == date(2026, 11, 20)


def test_304_writes_nothing(live_db):
    r = run(live_db, adapter(lambda req: httpx.Response(304)))
    assert r.status == "ok" and "304" in r.message
    assert count(live_db, CongressFiling) == 0 and count(live_db, CongressIndexFile) == 0


def test_network_error_marks_source_failing(live_db):
    def handler(req):
        raise httpx.ConnectError("down")

    r = run(live_db, adapter(handler))
    assert r.status == "error" and count(live_db, CongressFiling) == 0
    last = live_db.scalar(select(IngestionRun).order_by(IngestionRun.id.desc()))
    assert freshness(configured=True, last_success_at=None, last_attempt_status=last.status,
                     stale_after_h=72, now=NOW) == "failing"


def test_disabled_flag_sends_no_request_even_in_due_mode(live_db):
    calls = []
    a = adapter(lambda req: calls.append(req) or httpx.Response(200), enabled=False)
    reports = run_due(live_db, [a], now_fn=lambda: NOW)
    assert reports[0].status == "disabled" and "HOUSE_FD_ENABLED" in reports[0].message and calls == []


def test_build_uses_generic_ua_not_sec_user_agent_and_flag_defaults_off():
    from app.config import Settings
    assert Settings(_env_file=None).house_fd_enabled is False
    s = SimpleNamespace(house_fd_enabled=True, house_fd_year=2026, sec_user_agent="Real Person real@example.com")
    a = h.build(s, make_http_factory(5.0))
    assert "Real Person" not in str(a.http._client.headers) and a.http.min_interval >= 2.0
    a.http.close()


@pytest.mark.parametrize("raw,expected", [("1/2/2026", date(2026, 1, 2)), ("12/31/2026", date(2026, 12, 31)),
                                          ("", None), ("  ", None)])
def test_filing_date_parsing(raw, expected):
    assert h.parse_filing_date(raw) == expected


def test_malformed_date_is_an_error_not_a_guess():
    with pytest.raises(h.ProviderError):
        h.parse_filing_date("2026-03-31")


@pytest.mark.parametrize("content", [
    b"not a zip",
    demo_zip(member="other.xml"),
    demo_zip(xml='<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><FinancialDisclosure/>'),
])
def test_untrusted_zip_is_rejected(content):
    with pytest.raises(h.ProviderError):
        h.read_index_xml(content, 2026)
