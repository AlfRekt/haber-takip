"""M9.1: Alpaca Market Data News adaptörü (mock; AĞ YOK). Fixture'lar elle yazılmıştır; canlı yanıttan yakalanmamıştır."""
import logging
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.analysis.permissions import PERMISSIONS, exclusion_reason, validate_registry
from app.ingestion import gnews
from app.ingestion.alpaca_news import MAX_ITEMS_CAP, SUMMARY_MAX, AlpacaNewsAdapter, build
from app.ingestion.base import Window
from app.ingestion.errors import ProviderAuthError, RateLimited
from app.ingestion.runner import run_all, run_due
from app.ingestion.schedule import SCHEDULE
from app.models import Event, RawRecord, SourceArticle

from .helpers import NOW, client, json_resp

KEY_ID = "PKFAKEKEYID0123456789"  # sahte
SECRET = "fakeSecretValue0123456789abcdefABCDEF0123"  # sahte
WINDOW = Window(since=NOW - timedelta(days=7), until=NOW)
HEADERS = {"APCA-API-KEY-ID": KEY_ID, "APCA-API-SECRET-KEY": SECRET}


def news(id=1, headline="NVIDIA unveils new RTX chip for laptops", url="https://www.benzinga.com/news/1", source="benzinga",
         created_at="2026-10-12T09:30:00Z", symbols=("NVDA",), **kw):
    d = {"id": id, "headline": headline, "author": "Jane Doe", "created_at": created_at, "updated_at": created_at,
         "summary": "S" * 500, "content": "<p>GİZLİ TAM METİN saklanmamalı</p>", "url": url, "symbols": list(symbols),
         "source": source, "images": [{"size": "large", "url": "https://img.example/x.jpg"}]}
    d.update(kw)
    return d


def body(*items, token=None):
    return {"news": list(items), "next_page_token": token}


def adapter(handler, max_items=50, max_retries=0, **kw):
    http, sleeps = client(handler, headers=HEADERS, secrets=(KEY_ID, SECRET), max_retries=max_retries)
    return AlpacaNewsAdapter(KEY_ID, SECRET, ["NVDA", "MSFT"], http, enabled=True, max_items=max_items,
                             now=lambda: NOW, **kw), sleeps


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


# ---------------------------------------------------------------- yapılandırma
def test_disabled_by_default_and_no_http_client_or_request_when_flag_off():
    from app.config import Settings
    s = Settings(_env_file=None)
    assert s.alpaca_news_enabled is False and s.alpaca_api_key_id is None and s.alpaca_news_max_items == 50
    a = build(s, http_factory=lambda **kw: pytest.fail("kapalıyken HTTP istemcisi kurulmamalı"))
    assert not a.is_configured() and a.http is None and "ALPACA_NEWS_ENABLED" in a.config_hint
    keyed = Settings(_env_file=None, alpaca_api_key_id=KEY_ID, alpaca_api_secret_key=SECRET)  # anahtar var, bayrak kapalı
    assert not build(keyed, http_factory=lambda **kw: pytest.fail("istek kurulmamalı")).is_configured()
    assert not AlpacaNewsAdapter(KEY_ID, None, ["NVDA"], None, enabled=True).is_configured()


def test_collect_due_skips_alpaca_when_flag_off(live_db):
    from app.config import Settings
    a = build(Settings(_env_file=None, alpaca_api_key_id=KEY_ID, alpaca_api_secret_key=SECRET), http_factory=None)
    (rep,) = run_due(live_db, [a], now_fn=lambda: NOW)
    assert rep.status == "disabled"


def test_build_puts_keys_only_in_headers():
    from app.config import Settings
    seen = {}
    s = Settings(_env_file=None, alpaca_news_enabled=True, alpaca_api_key_id=KEY_ID, alpaca_api_secret_key=SECRET)
    a = build(s, http_factory=lambda **kw: seen.update(kw) or object())
    assert a.is_configured() and seen["headers"] == HEADERS and set(seen["secrets"]) == {KEY_ID, SECRET}


def test_keys_sent_in_headers_never_in_url_and_only_watchlist_symbols_queried():
    reqs = []

    def h(req):
        reqs.append(req)
        return json_resp(body(news()))

    http, _ = client(h, headers=HEADERS, secrets=(KEY_ID, SECRET))
    AlpacaNewsAdapter(KEY_ID, SECRET, ["NVDA", "ZZZZ", "MSFT"], http, enabled=True, now=lambda: NOW).fetch(WINDOW)
    (req,) = reqs
    assert req.headers["APCA-API-KEY-ID"] == KEY_ID and req.headers["APCA-API-SECRET-KEY"] == SECRET
    assert KEY_ID not in str(req.url) and SECRET not in str(req.url)
    assert req.url.params["symbols"] == "NVDA,MSFT" and req.url.params["include_content"] == "false"
    assert req.url.host == "data.alpaca.markets" and req.url.path == "/v1beta1/news"


# ---------------------------------------------------------------- normalleştirme
def test_normalize_drops_content_and_images_keeps_short_summary_and_author_in_raw_only():
    a, _ = adapter(lambda r: json_resp(body(news())))
    (raw,) = a.fetch(WINDOW)
    assert "content" not in raw.payload and "images" not in raw.payload
    assert len(raw.payload["summary_excerpt"]) == SUMMARY_MAX and raw.payload["author"] == "Jane Doe"
    c = a.normalize(raw)
    assert (c.provider, c.external_id, c.source_type, c.publisher) == ("alpaca", "1", "news_aggregated", "benzinga")
    assert c.url == "https://www.benzinga.com/news/1" and c.published_at == datetime(2026, 10, 12, 9, 30)
    assert c.tickers == (("NVDA", "alpaca_symbols"),) and c.summary is None


def test_created_at_with_offset_is_normalized_to_utc():
    a, _ = adapter(lambda r: json_resp(body(news(created_at="2026-10-12T05:30:00-04:00"))))
    assert a.normalize(a.fetch(WINDOW)[0]).published_at == datetime(2026, 10, 12, 9, 30)


@pytest.mark.parametrize("override,reason", [
    ({"url": None}, "URL"), ({"url": ""}, "URL"), ({"headline": ""}, "başlık"),
    ({"created_at": "2026-10-12T09:30:00"}, "yayın zamanı"), ({"created_at": None}, "yayın zamanı"),
    ({"source": ""}, "yayıncı"), ({"symbols": ["AAPL"]}, "şirket"),  # başlık NVIDIA anıyor, sembol AAPL
    ({"url": "https://x.example/a?token=abc"}, "anahtar"), ({"symbols": "NVDA"}, "şirket"),
])
def test_bad_or_missing_fields_are_skipped_never_invented(override, reason):
    a, _ = adapter(lambda r: json_resp(body(news(**override))))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw) is None and reason in a.skip_reasons["1"]


# ---------------------------------------------------------------- HTTP hata yolları
@pytest.mark.parametrize("status", [401, 403])
def test_auth_errors_stop_without_retry(status):
    calls = []
    a, _ = adapter(lambda r: calls.append(r) or httpx.Response(status), max_retries=2)
    with pytest.raises(ProviderAuthError):
        a.fetch(WINDOW)
    assert len(calls) == 1


def test_429_backs_off_on_retry_after_then_gives_up():
    calls = []
    a, sleeps = adapter(lambda r: calls.append(r) or httpx.Response(429, headers={"retry-after": "3"}), max_retries=2)
    with pytest.raises(RateLimited):
        a.fetch(WINDOW)
    assert len(calls) == 3 and sleeps.count(3.0) == 2


def test_5xx_is_retried_with_backoff_then_recorded_as_error(live_db):
    calls = []
    a, sleeps = adapter(lambda r: calls.append(r) or httpx.Response(503), max_retries=2)
    (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert len(calls) == 3 and sleeps == [1.0, 2.0] and rep.status == "error"


def test_keys_never_appear_in_logs_messages_or_db(live_db, caplog):
    caplog.set_level(logging.DEBUG)
    a, _ = adapter(lambda r: httpx.Response(429))
    (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert rep.status == "rate_limited"
    a2, _ = adapter(lambda r: json_resp(body(news())))
    run_all(live_db, [a2], days=7, now_fn=lambda: NOW, force=True)
    dumped = caplog.text + rep.message + repr([r.payload for r in live_db.scalars(select(RawRecord))])
    assert KEY_ID not in dumped and SECRET not in dumped


# ---------------------------------------------------------------- sayfalama ve tavan
def test_pagination_follows_next_page_token_and_respects_max_items():
    reqs = []

    def h(req):
        reqs.append(req)
        if "page_token" not in req.url.params:
            return json_resp(body(news(id=1), news(id=2), token="tok2"))
        return json_resp(body(news(id=3), news(id=4), news(id=5), token="tok3"))

    a, _ = adapter(h, max_items=4)
    recs = a.fetch(WINDOW)
    assert [r.provider_id for r in recs] == ["1", "2", "3", "4"] and len(reqs) == 2
    assert reqs[0].url.params["limit"] == "4"
    assert (reqs[1].url.params["page_token"], reqs[1].url.params["limit"]) == ("tok2", "2")


def test_malformed_second_page_keeps_first_page_as_partial(live_db):
    pages = iter([body(news(id=1), token="t2"), {"unexpected": True}])
    a, _ = adapter(lambda r: json_resp(next(pages)), max_items=10)
    (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert rep.status == "partial" and rep.new_raw == 1


def test_page_and_run_caps():
    reqs = []
    a, _ = adapter(lambda r: reqs.append(r) or json_resp(body(news(id=len(reqs)), token="more")), max_items=999)
    assert a.max_items == MAX_ITEMS_CAP
    a.fetch(WINDOW)
    assert len(reqs) == 2 and reqs[0].url.params["limit"] == "50"  # MAX_PAGES


# ---------------------------------------------------------------- idempotentlik, toplayıcı kuralı
def test_same_external_id_twice_creates_nothing_new(live_db):
    h = lambda r: json_resp(body(news()))  # noqa: E731
    (r1,) = run_all(live_db, [adapter(h)[0]], days=7, now_fn=lambda: NOW, force=True)
    assert r1.status == "ok" and r1.new_events == 1
    before = [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)]
    (r2,) = run_all(live_db, [adapter(h)[0]], days=7, now_fn=lambda: NOW, force=True)
    assert r2.new_raw == 0 and r2.duplicates == 1 and r2.new_events == 0
    assert [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)] == before


def test_alpaca_and_gnews_copies_join_one_event_but_are_not_corroboration(live_db, api):
    title = "NVIDIA unveils new RTX chip for laptops"
    g_http, _ = client(lambda r: json_resp({"articles": [{"id": "g1", "title": title, "url": "https://reuters.example/a",
                                                          "publishedAt": "2026-10-12T08:00:00Z", "source": {"name": "Reuters"}}]}),
                       max_retries=0)
    g = gnews.GNewsAdapter("gkey", ["NVDA"], g_http, enabled=True, now=lambda: NOW)
    a, _ = adapter(lambda r: json_resp(body(news(headline=title))))
    reps = run_all(live_db, [g, a], days=7, now_fn=lambda: NOW, force=True)
    assert [r.new_events for r in reps] == [1, 0] and reps[1].attached == 1
    (ev,) = api.get("/api/events?demo=false").json()
    d = api.get(f"/api/events/{ev['id']}").json()
    assert {s["publisher"] for s in d["sources"]} == {"Reuters", "benzinga"}
    assert {s["source_type"] for s in d["sources"]} == {"news_aggregated"}
    assert d["verification_status"] == "single_source"


# ---------------------------------------------------------------- AI izni ve zamanlama
def test_ai_permission_local_ok_external_prohibited_with_evidence():
    from types import SimpleNamespace as S
    p = PERMISSIONS["alpaca"]
    assert p.external_ai == "prohibited" and p.local_ok and p.verified_on == "2026-12-01"
    assert "Master+Services+Agreement" in p.evidence_url and "§9(i)" in p.note and not validate_registry()
    src = S(provider="alpaca")
    assert exclusion_reason(src, external=False) is None
    assert "YASAK" in exclusion_reason(src, external=True)


def test_schedule_entry():
    assert (SCHEDULE["alpaca"].min_interval_min, SCHEDULE["alpaca"].stale_after_h) == (60, 24)
