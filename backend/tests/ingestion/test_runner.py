from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.config import settings
from app.grouping import ArticleCandidate
from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import RawRecord, SourceAdapter, Window
from app.ingestion.eia import ALL_SERIES, EiaAdapter
from app.ingestion.errors import ProviderError, RateLimited
from app.ingestion.runner import build_adapters, run_adapter, run_all
from app.ingestion.sec_edgar import SecEdgarAdapter
from app.models import Event, IngestionRun, RawRecord as RawRow, SourceArticle

from .helpers import AV_FEED, NOW, client, eia_body, json_resp, sec_handler

WINDOW = Window(since=NOW - timedelta(days=14), until=NOW)


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:  # demo verisi YOK: yalnızca canlı akış
        yield s


def sec_adapter():
    http, _ = client(sec_handler)
    return SecEdgarAdapter("Test test@example.com", ["NVDA", "XOM"], http, now=lambda: NOW)


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_sec_through_runner_creates_live_verified_events(live_db):
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW)
    assert r.status == "ok" and r.fetched == 3 and r.new_events == 3
    events = list(live_db.scalars(select(Event)))
    assert all(not e.is_demo for e in events)
    assert all(e.verification_status == "confirmed_by_primary_source" for e in events)
    # M2.6: 10-Q olay değil belge; yalnızca olaylar geçici kural tabanlı puan alır
    assert all((e.importance_score > 0) == (e.kind == "event") for e in events)
    assert sorted(e.kind for e in events) == ["document", "event", "event"]
    # ham ve normalize kayıtlar ayrı tablolarda
    assert count(live_db, RawRow) == 3 and count(live_db, SourceArticle) == 3
    src = live_db.scalars(select(SourceArticle)).first()
    assert src.provider == "sec_edgar" and src.ingested_at and src.published_at and src.url.startswith("https://www.sec.gov/")
    assert live_db.scalar(select(RawRow.payload).where(RawRow.provider_id == src.external_id))["form"]


def test_rerun_is_idempotent(live_db):
    run_all(live_db, [sec_adapter()], now_fn=lambda: NOW, force=True)
    before = (count(live_db, Event), count(live_db, SourceArticle), count(live_db, RawRow))
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW, force=True)
    assert (count(live_db, Event), count(live_db, SourceArticle), count(live_db, RawRow)) == before
    assert r.new_raw == 0 and r.new_events == 0 and r.duplicates == 3


def test_min_interval_protects_quota_unless_forced(live_db):
    run_all(live_db, [sec_adapter()], now_fn=lambda: NOW)
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW + timedelta(minutes=1))
    assert r.status == "skipped_recent"
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW + timedelta(minutes=1), force=True)
    assert r.status == "ok"
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW + timedelta(minutes=60))  # 59 dk < 60 dk aralık (M4.2)
    assert r.status == "skipped_recent"
    (r,) = run_all(live_db, [sec_adapter()], now_fn=lambda: NOW + timedelta(minutes=61))
    assert r.status == "ok"


def test_unconfigured_providers_are_disabled_with_clear_message_and_no_requests(live_db):
    class S:  # anahtarsız ayarlar
        sec_user_agent = eia_api_key = alpha_vantage_api_key = None
        sec_tickers, av_tickers, av_max_requests = "NVDA", "NVDA", 2
        gdelt_enabled, gdelt_max_records = False, 25
        official_rss_enabled, official_rss_max_items, alpha_vantage_enabled = False, 10, False
        official_rss_feed_keys = ""
        finnhub_api_key, finnhub_tickers, finnhub_max_items = None, "NVDA", 10
        gnews_enabled, gnews_api_key, gnews_tickers, gnews_max_requests = False, None, "NVDA", 3
        house_fd_enabled, house_fd_year = False, None
        house_fd_pdf_enabled, house_fd_pdf_max_per_run = False, 10
        alpaca_news_enabled, alpaca_api_key_id, alpaca_api_secret_key = False, None, None
        alpaca_news_symbols, alpaca_news_max_items = "NVDA", 50
        npr_enabled, npr_feed_keys, npr_max_items = False, "", 10

    reports = run_all(live_db, build_adapters(S(), http_factory=None), now_fn=lambda: NOW)
    assert [r.provider for r in reports] == ["sec_edgar", "eia", "official_rss", "finnhub", "alpha_vantage", "gdelt",
                                             "gnews", "alpaca", "npr", "house_fd_index", "house_fd_pdf"]
    assert [r.status for r in reports] == ["disabled"] * 11
    msgs = {r.provider: r.message for r in reports}
    assert "SEC_USER_AGENT" in msgs["sec_edgar"] and "EIA_API_KEY" in msgs["eia"]
    assert "OFFICIAL_RSS_ENABLED" in msgs["official_rss"]
    assert "premium" in msgs["alpha_vantage"].lower() and "ALPHA_VANTAGE_ENABLED" in msgs["alpha_vantage"]
    assert "GDELT_ENABLED" in msgs["gdelt"]
    assert "FINNHUB_API_KEY" in msgs["finnhub"]
    assert "GNEWS_ENABLED" in msgs["gnews"] and "GNEWS_API_KEY" in msgs["gnews"]
    assert "HOUSE_FD_ENABLED" in msgs["house_fd_index"] and "HOUSE_FD_PDF_ENABLED" in msgs["house_fd_pdf"]
    assert "ALPACA_NEWS_ENABLED" in msgs["alpaca"] and "NPR_ENABLED" in msgs["npr"]
    assert count(live_db, Event) == 0 and count(live_db, IngestionRun) == 11


class Exploding(SourceAdapter):
    name, display_name, terms_url = "boom", "Boom", "https://x.example"

    def is_configured(self): return True
    def fetch(self, window): raise RuntimeError("iç ayrıntı: şifre=hunter2")
    def normalize(self, raw): return None


class Limited(Exploding):
    name = "limited"
    def fetch(self, window): raise RateLimited("sınır")


def test_failing_provider_does_not_block_others_and_hides_internals(live_db):
    reports = run_all(live_db, [Exploding(), Limited(), sec_adapter()], now_fn=lambda: NOW)
    assert [r.status for r in reports] == ["error", "rate_limited", "ok"]
    assert "hunter2" not in reports[0].message and "RuntimeError" in reports[0].message
    assert count(live_db, Event) == 3
    assert {r.status for r in live_db.scalars(select(IngestionRun))} == {"error", "rate_limited", "ok"}


class HalfBroken(Exploding):
    """Ham kayıt eklendikten sonra normalize patlıyor: hiçbir şey yarım kalmamalı."""
    name = "half"
    def fetch(self, window):
        return [RawRecord("half", "1", NOW, {}), RawRecord("half", "2", NOW, {})]
    def normalize(self, raw):
        if raw.provider_id == "2":
            raise ValueError("kötü kayıt")
        return None


def test_failed_run_rolls_back_partial_raw_records(live_db):
    (r,) = run_all(live_db, [HalfBroken()], now_fn=lambda: NOW)
    assert r.status == "error" and count(live_db, RawRow) == 0


class Replay(Exploding):
    name = "replay"
    def __init__(self, url): super().__init__(); self.url = url
    def fetch(self, window): return [RawRecord("replay", "x1", NOW, {})]
    def normalize(self, raw):
        return ArticleCandidate(url=self.url, publisher="Başka", title="x", published_at=NOW, provider="replay",
                                external_id="x1", companies=("NVIDIA Corp.",), event_type="earnings")


def test_other_providers_pass_through_grouping_duplicate_detection(live_db):
    run_all(live_db, [sec_adapter()], now_fn=lambda: NOW)
    sec_url = live_db.scalars(select(SourceArticle.url)).first()
    (r,) = run_all(live_db, [Replay(sec_url)], now_fn=lambda: NOW)
    assert r.duplicates == 1 and r.new_events == 0 and count(live_db, SourceArticle) == 3  # URL tekrarı yakalandı


def test_eia_datapoints_sharing_one_page_are_not_collapsed(live_db):
    http, _ = client(lambda req: json_resp(eia_body(req.url.params["facets[series][]"])), secrets=("K",))
    adapter = EiaAdapter("K", http, series=ALL_SERIES, now=lambda: NOW)
    (r,) = run_all(live_db, [adapter], now_fn=lambda: NOW)
    assert r.new_events == r.fetched == 4 and r.duplicates == 0  # 4 seri x 1 dönem (pencere içi); 3'ü aynı URL'ye bağlı
    (r2,) = run_all(live_db, [adapter], now_fn=lambda: NOW, force=True)
    assert r2.new_events == 0 and count(live_db, Event) == 4


def test_news_items_are_never_auto_merged_without_event_type(live_db):
    http, _ = client(lambda req: json_resp(AV_FEED), secrets=("K",))
    adapter = AlphaVantageAdapter("K", ["NVDA"], http, max_requests=1, now=lambda: NOW)
    (r,) = run_all(live_db, [adapter], now_fn=lambda: NOW)
    assert r.new_events == 2 and r.attached == 0 and r.skipped == 1  # aynı şirket+gün olsa da ayrı olaylar
    events = list(live_db.scalars(select(Event)))
    assert all(e.verification_status == "single_source" for e in events)  # haber = doğrulanmış sayılmaz
    src = live_db.scalars(select(SourceArticle)).first()
    assert src.published_at_estimated is False


def test_sec_filing_and_news_about_same_company_stay_separate_events(live_db):
    run_all(live_db, [sec_adapter()], now_fn=lambda: NOW)
    http, _ = client(lambda req: json_resp(AV_FEED), secrets=("K",))
    run_all(live_db, [AlphaVantageAdapter("K", ["NVDA"], http, max_requests=1, now=lambda: NOW)], now_fn=lambda: NOW)
    assert count(live_db, Event) == 5


# ---------------- API ----------------
def test_api_shows_live_events_and_filters_by_data_kind(api, db):
    run_all(db, [sec_adapter()], now_fn=lambda: NOW)
    live = api.get("/api/events?demo=false").json()
    demo = api.get("/api/events?demo=true").json()
    assert len(live) == 2 and len(demo) == 5  # varsayılan: yalnızca olaylar (10-Q belge)
    assert len(api.get("/api/events?demo=false&kind=all").json()) == 3
    assert all(not e["is_demo"] for e in live) and all(e["is_demo"] for e in demo)
    rep = api.get("/api/report/weekly?demo=false").json()
    assert rep["is_demo"] is False and not rep["executive_summary"].startswith("DEMO")
    # M7.0: canlı veri varken varsayılan rapor yalnız canlıdır; açık karışık görünümde (demo=all) uyarı sürer
    assert api.get("/api/report/weekly?demo=all&period=all").json()["is_demo"] is True
    detail = api.get(f"/api/events/{live[0]['id']}").json()
    s = detail["sources"][0]
    assert s["provider"] == "sec_edgar" and s["published_at_estimated"] is False and s["ingested_at"]


def test_sources_status_never_leaks_secrets(api, monkeypatch):
    monkeypatch.setattr(settings, "eia_api_key", "EIA-TOP-SECRET-123")
    monkeypatch.setattr(settings, "sec_user_agent", "Gizli Kisi gizli@example.com")
    monkeypatch.setattr(settings, "alpha_vantage_api_key", None)
    resp = api.get("/api/sources/status")
    assert resp.status_code == 200
    assert "EIA-TOP-SECRET-123" not in resp.text and "gizli@example.com" not in resp.text
    by = {s["name"]: s for s in resp.json()}
    assert by["eia"]["configured"] is True and by["eia"]["config_hint"] is None
    assert by["sec_edgar"]["configured"] is True
    assert by["alpha_vantage"]["configured"] is False and "ALPHA_VANTAGE_API_KEY" in by["alpha_vantage"]["config_hint"]
    assert by["gdelt"]["configured"] is False


def test_status_shows_last_run(api, db):
    run_all(db, [sec_adapter()], now_fn=lambda: NOW)
    by = {s["name"]: s for s in api.get("/api/sources/status").json()}
    assert by["sec_edgar"]["last_run"]["status"] == "ok" and by["sec_edgar"]["last_run"]["new_events"] == 3
    assert by["eia"]["last_run"] is None


def test_provider_error_message_is_stored_without_secret(live_db):
    http, _ = client(lambda req: json_resp({"error": "rate limit exceeded"}), secrets=("TOPSECRET",), max_retries=0)
    (r,) = run_all(live_db, [EiaAdapter("TOPSECRET", http, series=ALL_SERIES, now=lambda: NOW)], now_fn=lambda: NOW)
    assert r.status == "rate_limited"
    stored = live_db.scalars(select(IngestionRun)).first()
    assert "TOPSECRET" not in stored.message


def test_run_adapter_reports_unavailable_plan(live_db):
    http, _ = client(lambda req: json_resp({"Information": "premium endpoint"}), secrets=("K",))
    r = run_adapter(live_db, AlphaVantageAdapter("K", ["NVDA"], http, now=lambda: NOW), WINDOW, now_fn=lambda: NOW)
    assert r.status == "unavailable"
    assert issubclass(ProviderError, Exception)
