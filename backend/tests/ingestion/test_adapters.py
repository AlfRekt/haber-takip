from datetime import datetime, timedelta

import httpx
import pytest

from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import Window
from app.ingestion.eia import ALL_SERIES, EiaAdapter
from app.ingestion.errors import ProviderUnavailable, QuotaExceeded, RateLimited
from app.ingestion.gdelt import GdeltAdapter, build_query
from app.ingestion.sec_edgar import SecEdgarAdapter, classify

from .helpers import AV_FEED, GDELT_BODY, NOW, client, eia_body, json_resp, sec_handler

WINDOW = Window(since=NOW - timedelta(days=14), until=NOW)


# ---------------- SEC ----------------
def sec(handler=sec_handler, tickers=("NVDA",), ua="Test Kullanici test@example.com"):
    http, _ = client(handler)
    return SecEdgarAdapter(ua, list(tickers), http, now=lambda: NOW)


def test_sec_requires_identifying_user_agent():
    assert not sec(ua=None).is_configured()
    assert not sec(ua="sadece-ad").is_configured()
    assert sec().is_configured()


def test_sec_fetch_filters_forms_and_window():
    raws = sec().fetch(WINDOW)
    assert {r.provider_id for r in raws} == {"0001045810-26-000101", "0001045810-26-000103"}  # 4 numaralı form ve eski 8-K yok


def test_sec_normalize_keeps_event_date_and_publication_separate():
    adapter = sec()
    raw = next(r for r in adapter.fetch(WINDOW) if r.provider_id.endswith("101"))
    c = adapter.normalize(raw)
    assert c.event_date == datetime(2026, 10, 7)  # reportDate = olay
    assert c.published_at == datetime(2026, 10, 8, 20, 15, 32)  # kabul zamanı = yayın
    assert c.published_at_estimated is False
    assert c.source_type == "primary_filing" and c.publisher == "SEC EDGAR"
    assert c.event_type == "earnings" and c.companies == ("NVIDIA Corp.",) and c.category == "us_tech"
    assert c.url == "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-8k.htm"
    assert (c.provider, c.external_id) == ("sec_edgar", "0001045810-26-000101")
    assert "2.02" in c.claim


def test_sec_periodic_report_event_is_publication_date():
    adapter = sec()
    raw = next(r for r in adapter.fetch(WINDOW) if r.provider_id.endswith("103"))
    c = adapter.normalize(raw)
    assert c.event_type == "periodic_report" and c.event_date == c.published_at


def test_sec_missing_acceptance_falls_back_and_flags_estimate():
    adapter = sec()
    raw = adapter.fetch(WINDOW)[0]
    raw.payload["acceptance"] = None
    c = adapter.normalize(raw)
    assert c.published_at_estimated is True and c.published_at == datetime(2026, 10, 8)


def test_sec_missing_fields_are_skipped_not_crashing():
    adapter = sec()
    raw = adapter.fetch(WINDOW)[0]
    for key in ("accession", "form"):
        bad = type(raw)(raw.provider, raw.provider_id, raw.fetched_at, {**raw.payload, key: None})
        assert adapter.normalize(bad) is None


def test_sec_one_company_failing_does_not_stop_the_others():
    def handler(req):
        if "CIK0001045810" in str(req.url):
            return httpx.Response(500)
        return sec_handler(req)

    adapter = sec(handler, tickers=("NVDA", "XOM"))
    adapter.http.max_retries = 0
    raws = adapter.fetch(WINDOW)
    assert [r.payload["ticker"] for r in raws] == ["XOM"]
    assert any("NVDA" in w for w in adapter.warnings)


def test_sec_unknown_ticker_warns():
    adapter = sec(tickers=("NVDA", "ZZZZ"))
    adapter.fetch(WINDOW)
    assert any("ZZZZ" in w for w in adapter.warnings)


def test_sec_item_classification():
    assert classify("8-K", "9.01,2.05")[0] == "restructuring"
    assert classify("8-K", "")[0] == "other_8k"
    assert classify("6-K", "")[0] == "foreign_issuer_report"


# ---------------- EIA ----------------
def eia(handler, key="EIA-SECRET"):
    http, _ = client(handler, secrets=(key,))
    return EiaAdapter(key, http, series=ALL_SERIES, now=lambda: NOW)


def test_eia_disabled_without_key_and_hint_has_no_secret():
    a = EiaAdapter(None, None)
    assert not a.is_configured() and "EIA_API_KEY" in a.config_hint


def test_eia_fetch_and_normalize():
    seen = {}

    def handler(req):
        seen.setdefault("params", []).append(dict(req.url.params))
        sid = req.url.params["facets[series][]"]
        return json_resp(eia_body(sid))

    adapter = eia(handler)
    raws = adapter.fetch(WINDOW)
    assert all("EIA-SECRET" not in str(r.payload) for r in raws)  # anahtar ham kayda girmez
    assert len(seen["params"]) == 4 and all(p["api_key"] == "EIA-SECRET" for p in seen["params"])
    r = next(r for r in raws if r.provider_id == "WCESTUS1:2026-10-02")
    c = adapter.normalize(r)
    assert c.event_date == datetime(2026, 10, 2)
    assert c.published_at == NOW and c.published_at_estimated is True  # API yayın zamanı vermez
    assert c.source_type == "official_data" and c.url_is_identity is False
    assert "hesaplandı" in c.claim and "+1600" in c.claim
    assert c.companies == () and c.event_type == "energy_data"


def test_eia_external_ids_are_distinct_per_period_and_series():
    adapter = eia(lambda req: json_resp(eia_body(req.url.params["facets[series][]"])))
    ids = [r.provider_id for r in adapter.fetch(WINDOW)]
    assert len(ids) == len(set(ids))


def test_eia_rows_with_missing_value_or_period_are_skipped():
    rows = [{"period": "2026-10-09", "value": None}, {"period": "bozuk", "value": "1"},
            {"period": "2026-10-02", "value": "5", "units": "MBBL"}]
    adapter = eia(lambda req: json_resp(eia_body(req.url.params["facets[series][]"], rows)))
    raws = adapter.fetch(WINDOW)
    normalized = [adapter.normalize(r) for r in raws]
    assert [n for n in normalized if n] and all(n is None or n.event_date == datetime(2026, 10, 2) for n in normalized)


def test_eia_api_error_body_maps_to_rate_limited():
    adapter = eia(lambda req: json_resp({"error": "API rate limit exceeded", "code": 429}))
    with pytest.raises(RateLimited) as exc:
        adapter.fetch(WINDOW)
    assert "EIA-SECRET" not in str(exc.value)


def test_eia_one_series_failing_keeps_others():
    def handler(req):
        sid = req.url.params["facets[series][]"]
        return httpx.Response(400) if sid == "WGTSTUS1" else json_resp(eia_body(sid))

    adapter = eia(handler)
    raws = adapter.fetch(WINDOW)
    assert {r.payload["series_id"] for r in raws} == {"WCESTUS1", "WDISTUS1", "NW2_EPG0_SWO_R48_BCF"}
    assert any("WGTSTUS1" in w for w in adapter.warnings)


def test_eia_old_periods_outside_window_are_dropped():
    adapter = eia(lambda req: json_resp(eia_body(rows=[{"period": "2025-01-03", "value": "1"}])))
    assert adapter.fetch(WINDOW) == []


# ---------------- Alpha Vantage ----------------
def av(handler, key="AV-SECRET", max_requests=2):
    http, _ = client(handler, secrets=(key,))
    return AlphaVantageAdapter(key, ["NVDA", "XOM", "CVX"], http, max_requests=max_requests, now=lambda: NOW)


def test_av_disabled_without_key():
    assert not AlphaVantageAdapter(None, ["NVDA"], None).is_configured()


def test_av_fetch_normalize_and_skip_bad_records():
    adapter = av(lambda req: json_resp(AV_FEED))
    raws = adapter.fetch(WINDOW)
    assert {r.provider_id for r in raws} >= {"https://news.example/nvda-1"}
    cands = [adapter.normalize(r) for r in raws]
    good = [c for c in cands if c]
    assert len(good) == 4 and len(cands) == 6 and None in cands  # 'bozuk kayıt' iki kez atlandı
    c = good[0]
    assert c.published_at == datetime(2026, 10, 10, 14, 30) and c.event_date is None
    assert c.source_type == "news" and c.event_type == "" and c.publisher == "Örnek Haber"
    assert c.claim is None and c.summary is None  # özet metni kopyalanmaz
    assert all("AV-SECRET" not in str(r.payload) for r in raws)


def test_av_request_count_is_capped():
    n = []
    adapter = av(lambda req: (n.append(1), json_resp({"feed": []}))[1], max_requests=2)
    adapter.fetch(WINDOW)
    assert len(n) == 2


def test_av_premium_notice_maps_to_unavailable():
    adapter = av(lambda req: json_resp({"Information": "This is a premium endpoint. AV-SECRET"}))
    with pytest.raises(ProviderUnavailable) as exc:
        adapter.fetch(WINDOW)
    assert "AV-SECRET" not in str(exc.value)


def test_av_daily_quota_notice_maps_to_quota_exceeded():
    adapter = av(lambda req: json_resp({"Information": "Our standard API rate limit is 25 requests per day."}))
    with pytest.raises(QuotaExceeded):
        adapter.fetch(WINDOW)


# ---------------- GDELT ----------------
def gd(handler, enabled=True, max_records=25):
    http, _ = client(handler)
    return GdeltAdapter(enabled, http, max_records, now=lambda: NOW)


def test_gdelt_off_by_default_flag():
    assert not GdeltAdapter(False, None).is_configured()


def test_gdelt_request_parameters():
    captured = {}

    def handler(req):
        captured.update(req.url.params)
        return json_resp(GDELT_BODY)

    gd(handler, max_records=999).fetch(WINDOW)
    assert captured["mode"] == "ArtList" and captured["format"] == "JSON"
    assert captured["maxrecords"] == "250"  # üst sınıra kırpıldı
    assert captured["startdatetime"] == "20260928120000" and "sourcelang:english" in captured["query"]
    assert '"nvidia"' in build_query()


def test_gdelt_normalize_flags_estimated_publication_and_skips_uncategorizable():
    adapter = gd(lambda req: json_resp(GDELT_BODY))
    raws = adapter.fetch(WINDOW)
    out = [adapter.normalize(r) for r in raws]
    assert out[0].published_at == datetime(2026, 10, 11, 8, 30) and out[0].published_at_estimated is True
    assert out[0].companies == ("Exxon Mobil Corp.",) and out[0].category == "us_energy"
    assert out[1] is None  # şirket eşleşmesi yok
    assert out[2] is None  # bozuk tarih


def test_gdelt_plain_text_limit_message_is_rate_limited():
    adapter = gd(lambda req: httpx.Response(200, text="Please limit requests to one every 5 seconds."))
    with pytest.raises(RateLimited):
        adapter.fetch(WINDOW)


def test_gdelt_empty_result_is_fine():
    assert gd(lambda req: json_resp({})).fetch(WINDOW) == []
