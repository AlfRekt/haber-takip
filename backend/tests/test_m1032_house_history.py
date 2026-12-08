"""M10.32: Temsilciler Meclisi geçmiş yıl doldurma + SIP fiyat geçişi. Ağsız (httpx.MockTransport).

KURGUSAL DEMO: indeks XML'leri, üyeler, DocID'ler ve fiyatlar elle yazılmıştır; gerçek kişi/belge/piyasa verisi değildir."""
import io
import zipfile
from datetime import date, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion import alpaca_bars
from app.ingestion import house_ptr_pdf as p
from app.ingestion.http import HttpClient
from app.models import CongressFiling, CongressIndexFile, CongressTrade, DailyClose
from app.tools import backfill_house_history as b
from app.tools.fetch_congress_prices import refresh

NOW = datetime(2026, 12, 7, 12, 0)


def http_for(handler) -> HttpClient:
    return HttpClient(transport=httpx.MockTransport(handler), max_retries=0, sleep=lambda s: None)


def index_zip(year: int, n: int) -> bytes:
    members = "".join(
        f"<Member><Prefix /><Last>DemoY{year}</Last><First>Test{i}</First><Suffix /><FilingType>P</FilingType>"
        f"<StateDst>ZZ{i:02d}</StateDst><Year>{year}</Year><FilingDate>3/{i + 1}/{year}</FilingDate>"
        f"<DocID>{year % 100}{i:06d}</DocID></Member>" for i in range(n))
    members += (f"<Member><Prefix /><Last>DemoC</Last><First>Test</First><Suffix /><FilingType>C</FilingType><StateDst>ZZ99"
                f"</StateDst><Year>{year}</Year><FilingDate>5/1/{year}</FilingDate><DocID>1{year}</DocID></Member>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(f"{year}FD.xml", f'<?xml version="1.0" encoding="utf-8"?><FinancialDisclosure>{members}</FinancialDisclosure>')
    return buf.getvalue()


def test_years_newest_first_and_validated():
    assert b.years(2016, 2018) == [2018, 2017, 2016]
    for bad in ((2007, 2010), (2020, 2016), (2016, 2999)):
        with pytest.raises(SystemExit):
            b.years(*bad)


def test_indexes_store_ptrs_per_year_and_rerun_is_conditional(session_factory):
    seen = []

    def handler(req):
        seen.append(req)
        if req.headers.get("If-None-Match"):
            return httpx.Response(304)
        year = int(str(req.url).rsplit("/", 1)[1][:4])
        return httpx.Response(200, content=index_zip(year, 3), headers={"ETag": f'"e{year}"'})
    with session_factory() as db:
        b.run_indexes(db, http_for(handler), [2017, 2016], log=lambda m: None)
        rows = db.execute(select(CongressFiling.filing_year, CongressFiling.document_url).order_by(CongressFiling.id)).all()
        assert len(rows) == 6 and {y for y, _ in rows} == {2016, 2017}  # yalnız PTR ("C" atlandı)
        assert all(u.startswith(f"{p.PDF_URL_PREFIX}{y}/") for y, u in rows)
        assert [str(r.url).rsplit("/", 1)[1] for r in seen] == ["2017FD.zip", "2016FD.zip"]
        assert "HaberTakip" in seen[0].headers["User-Agent"]
        b.run_indexes(db, http_for(handler), [2017, 2016], log=lambda m: None)
        assert db.scalar(select(func.count()).select_from(CongressFiling)) == 6  # 304: hiçbir şey eklenmedi
        assert db.scalar(select(func.count()).select_from(CongressIndexFile)) == 2


def _filings(db, n):
    for i in range(n):
        db.add(CongressFiling(chamber="house", source_doc_id=f"16{i:06d}", filing_type_code="P", filing_type="ptr",
                              member_first_name="Test", member_last_name="Demo", filing_year=2016,
                              filed_date=date(2016, 1, 1) + timedelta(days=i), index_file="2016FD.zip",
                              document_url=f"{p.PDF_URL_PREFIX}2016/16{i:06d}.pdf", retrieved_at=NOW))
    db.commit()


def test_pdfs_run_in_capped_batches_until_done_and_respect_max(session_factory):
    calls = []

    def handler(req):
        calls.append(str(req.url))
        return httpx.Response(200, content=b"%PDF-1.7 demo")
    with session_factory() as db:
        _filings(db, 60)
        t = b.run_pdfs(db, http_for(handler), max_pdfs=30, log=lambda m: None, text_fn=lambda c: "")
        assert t["pdf"] == len(calls) == 30 and t["manual"] == 30  # metin yok → taranmış, elle kontrol; satır uydurulmaz
        t = b.run_pdfs(db, http_for(handler), max_pdfs=None, log=lambda m: None, text_fn=lambda c: "")
        assert t["pdf"] == 30 and len(calls) == 60 and len(set(calls)) == 60  # her PDF bir kez
        assert db.scalar(select(func.count()).select_from(CongressTrade)) == 0
        assert b.run_pdfs(db, http_for(handler), max_pdfs=None, log=lambda m: None)["pdf"] == 0


def test_pdfs_stop_when_whole_batch_fails(session_factory):
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(503)
    with session_factory() as db:
        _filings(db, 40)
        logs = []
        t = b.run_pdfs(db, http_for(handler), max_pdfs=None, log=logs.append)
        assert t["pdf"] == p.HARD_MAX_PER_RUN == len(calls) and "Durduruldu" in logs[-1]
        assert db.scalar(select(func.count()).where(CongressFiling.parse_status == p.FAILING_STATUS)) == 0  # kesinti ≠ belge hatası


def test_alpaca_feed_parameter_is_sent():
    seen = []

    def handler(req):
        seen.append(req.url.params["feed"])
        return httpx.Response(200, json={"bars": {}, "next_page_token": None})
    alpaca_bars.fetch_daily_closes(http_for(handler), ["SPY"], date(2016, 1, 4), date(2016, 1, 8), feed=alpaca_bars.SIP_FEED)
    alpaca_bars.fetch_daily_closes(http_for(handler), ["SPY"], date(2026, 1, 4), date(2026, 1, 8))
    assert seen == ["sip", "iex"]  # tahmin takibi (M10.30) IEX'te kalır


D0 = date(2016, 3, 1)
SERIES = [(D0 + timedelta(days=i), 100.0 + i) for i in range(40)]


def test_other_source_rows_are_refetched_and_replaced(session_factory):
    calls = []

    def fetch(syms, s, e):
        calls.append((tuple(syms), s))
        return {x: [r for r in SERIES if s <= r[0] <= e] for x in syms}
    with session_factory() as db:
        db.add_all(DailyClose(ticker=t, day=d, close=c * 1.0001, source="IEX-ESKI", fetched_at=NOW)
                   for t in ("SPY", "DOLD") for d, c in SERIES[30:])
        db.commit()
        rep = refresh(db, fetch, ["SPY", "DOLD"], D0 + timedelta(days=10), SERIES[-1][0], NOW, "SIP-DEMO")
        db.commit()
        assert calls == [(("SPY", "DOLD"), D0)] and sorted(rep.replaced) == ["DOLD", "SPY"] and rep.empty == []
        srcs = set(db.scalars(select(DailyClose.source)))
        assert srcs == {"SIP-DEMO"} and db.scalar(select(func.count()).select_from(DailyClose)) == 80

        calls.clear()
        rep = refresh(db, fetch, ["SPY", "DOLD"], D0 + timedelta(days=10), SERIES[-1][0], NOW, "SIP-DEMO")
        assert calls[0][1] == SERIES[-1][0] - timedelta(days=10) and rep.replaced == []  # artık artımlı
        calls.clear()
        rep = refresh(db, fetch, ["SPY", "DOLD"], D0 + timedelta(days=10), SERIES[-1][0], NOW, "SIP-DEMO", full=True)
        db.commit()
        assert calls == [(("SPY", "DOLD"), D0)] and sorted(rep.replaced) == ["DOLD", "SPY"]
        assert db.scalar(select(func.count()).select_from(DailyClose)) == 80


def test_other_source_kept_when_refetch_returns_nothing(session_factory):
    with session_factory() as db:
        db.add_all(DailyClose(ticker="DOLD", day=d, close=c, source="IEX-ESKI", fetched_at=NOW) for d, c in SERIES)
        db.commit()
        rep = refresh(db, lambda syms, s, e: {x: [] for x in syms}, ["DOLD"], D0, SERIES[-1][0], NOW, "SIP-DEMO")
        db.commit()
        assert rep.replaced == [] and db.scalar(select(func.count()).select_from(DailyClose)) == 40


def test_top_members_cache_refreshes_when_prices_change(api, session_factory):
    from tests.test_m1031_congress_top_members import CLOSES, D0 as T0, _filing, _trade
    with session_factory() as db:
        f = _filing(db, "30000010", "Demo", "Cache", date(2026, 4, 1))
        for i in range(10):
            _trade(db, f, i, "DUPP", "purchase", T0)
        db.commit()
    assert api.get("/api/congress/top-members").json()["members"] == []
    with session_factory() as db:
        db.add_all(DailyClose(ticker=t, day=d, close=c, source="KURGUSAL", fetched_at=NOW) for t, rows in CLOSES.items() for d, c in rows)
        db.commit()
    body = api.get("/api/congress/top-members").json()
    assert [m["member_name"] for m in body["members"]] == ["Demo Cache"] and body["price_rows"] == 450


def test_last_closed_day_waits_for_the_new_york_day_to_end():
    from datetime import date, datetime

    from app.tools.fetch_congress_prices import last_closed_day
    assert last_closed_day(datetime(2026, 12, 8, 2, 4)) == date(2026, 12, 6)  # canlı 403 gözlemi: 12-07 henüz kapanmadı
    assert last_closed_day(datetime(2026, 12, 8, 6, 0)) == date(2026, 12, 7)  # NY günü 05:00 UTC'de bitti
    assert last_closed_day(datetime(2026, 12, 8, 23, 30)) == date(2026, 12, 7)
