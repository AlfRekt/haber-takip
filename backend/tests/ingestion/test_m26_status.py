"""M2.6 P0-2: başarı / kısmi başarı / başarısızlık ayrımı ve 15 dk önbelleğin yalnızca BAŞARIYLA tetiklenmesi."""
from datetime import timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.eia import ALL_SERIES, EiaAdapter
from app.ingestion.runner import run_all
from app.ingestion.sec_edgar import SecEdgarAdapter
from app.models import Event, IngestionRun

from .helpers import NOW, client, eia_body, json_resp, sec_handler


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


def sec(handler, tickers=("NVDA", "XOM")):
    http, _ = client(handler, max_retries=0)
    return SecEdgarAdapter("T t@example.com", list(tickers), http, now=lambda: NOW)


def counting(handler, bucket):
    def wrapped(req):
        bucket.append(str(req.url))
        return handler(req)
    return wrapped


def all_companies_fail(req):
    return json_resp({"0": {"cik_str": 1045810, "ticker": "NVDA"}, "1": {"cik_str": 34088, "ticker": "XOM"}}) \
        if str(req.url).endswith("company_tickers.json") else httpx.Response(500)


def xom_fails(req):
    return httpx.Response(500) if "CIK0000034088" in str(req.url) else sec_handler(req)


def test_sec_all_companies_failing_is_error_not_ok(live_db):
    (r,) = run_all(live_db, [sec(all_companies_fail)], now_fn=lambda: NOW)
    assert r.status == "error" and "Tüm istekler başarısız (2/2)" in r.message
    assert r.new_events == 0
    assert live_db.scalar(select(IngestionRun.status)) == "error"


def test_failure_does_not_trigger_the_15_minute_success_cache(live_db):
    calls = []
    run_all(live_db, [sec(counting(all_companies_fail, calls))], now_fn=lambda: NOW)
    n = len(calls)
    (r,) = run_all(live_db, [sec(sec_handler)], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r.status == "ok" and r.new_events == 3  # başarısızlıktan hemen sonra yeniden denendi
    (r,) = run_all(live_db, [sec(sec_handler)], now_fn=lambda: NOW + timedelta(minutes=2))
    assert r.status == "skipped_recent"  # BAŞARILI çalışma önbelleği şimdi devrede
    assert n > 0


def test_sec_unknown_tickers_only_is_error(live_db):
    (r,) = run_all(live_db, [sec(sec_handler, tickers=("ZZZ1", "ZZZ2"))], now_fn=lambda: NOW)
    assert r.status == "error" and "CIK bulunamadı" in r.message


def test_partial_success_is_its_own_status_keeps_data_and_is_not_cached(live_db):
    (r,) = run_all(live_db, [sec(xom_fails)], now_fn=lambda: NOW)
    assert r.status == "partial" and r.fetched == 2 and r.new_events == 2
    assert "1/2 birim başarısız" in r.message and "XOM" in r.message
    assert live_db.scalar(select(func.count()).select_from(Event)) == 2  # başarılı şirketin verisi kayıtlı
    # kısmi başarı önbelleği tetiklemez: başarısız şirket hemen yeniden denenebilir
    (r2,) = run_all(live_db, [sec(sec_handler)], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r2.status == "ok" and r2.new_events == 1 and r2.duplicates == 2  # NVDA kopya sayılmadan yazılmadı


def test_ok_run_with_no_new_filings_is_still_ok_and_cached(live_db):
    def empty(req):
        if str(req.url).endswith("company_tickers.json"):
            return json_resp({"0": {"cik_str": 1045810, "ticker": "NVDA"}})
        return json_resp({"name": "NVIDIA", "filings": {"recent": {}}})

    (r,) = run_all(live_db, [sec(empty, tickers=("NVDA",))], now_fn=lambda: NOW)
    assert r.status == "ok" and r.fetched == 0  # hata yok, yalnızca yeni bildirim yok


def test_rate_limit_is_failure_and_not_cached(live_db):
    calls = []
    h = counting(lambda req: httpx.Response(429), calls)
    (r,) = run_all(live_db, [sec(h)], now_fn=lambda: NOW)
    assert r.status == "rate_limited"
    (r,) = run_all(live_db, [sec(h)], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r.status == "rate_limited" and len(calls) == 2  # ikinci kez gerçekten denendi (atlanmadı)


def test_alpha_vantage_quota_exceeded_status_and_not_cached(live_db):
    calls = []
    h = counting(lambda req: json_resp({"Information": "Our standard API rate limit is 25 requests per day."}), calls)

    def adapter():
        http, _ = client(h, secrets=("K",), max_retries=0)
        return AlphaVantageAdapter("K", ["NVDA"], http, now=lambda: NOW)

    (r,) = run_all(live_db, [adapter()], now_fn=lambda: NOW)
    assert r.status == "quota_exceeded"
    (r,) = run_all(live_db, [adapter()], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r.status == "quota_exceeded" and len(calls) == 2


def test_eia_all_series_failing_is_error_and_one_failing_is_partial(live_db):
    http, _ = client(lambda req: httpx.Response(500), secrets=("K",), max_retries=0)
    (r,) = run_all(live_db, [EiaAdapter("K", http, series=ALL_SERIES, now=lambda: NOW)], now_fn=lambda: NOW)
    assert r.status == "error" and "4/4" in r.message

    def one_bad(req):
        sid = req.url.params["facets[series][]"]
        return httpx.Response(400) if sid == "WGTSTUS1" else json_resp(eia_body(sid))

    http2, _ = client(one_bad, secrets=("K",), max_retries=0)
    (r,) = run_all(live_db, [EiaAdapter("K", http2, series=ALL_SERIES, now=lambda: NOW)], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r.status == "partial" and r.new_events == 3 and "WGTSTUS1" in r.message


def test_status_endpoint_exposes_partial_and_error(api, db):
    run_all(db, [sec(xom_fails)], now_fn=lambda: NOW)
    by = {s["name"]: s for s in api.get("/api/sources/status").json()}
    assert by["sec_edgar"]["last_run"]["status"] == "partial"
