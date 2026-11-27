"""M3.2: Finnhub company-news adaptörü (mock; ağ yok). Fixture'lar elle yazılmıştır, canlı yanıttan yakalanmamıştır."""
import logging
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion.base import Window
from app.ingestion.errors import ProviderAuthError, RateLimited
from app.ingestion.finnhub import FinnhubAdapter
from app.ingestion.runner import run_all
from app.models import Event, IngestionRun, MergeSuggestion, RawRecord, SourceArticle
from app.verification import verify

from .helpers import NOW, client, json_resp

KEY = "FINNHUB-SECRET-KEY-123"
WINDOW = Window(since=NOW - timedelta(days=7), until=NOW)
TS = int(datetime(2026, 10, 12, 14, 30).replace(tzinfo=__import__("datetime").timezone.utc).timestamp())


def art(id=1, headline="NVIDIA unveils new RTX chip for laptops", url="https://news.example/a", source="Yahoo", related="NVDA",
        ts=TS, **kw):
    d = {"category": "company", "datetime": ts, "headline": headline, "id": id, "image": "https://img.example/x.jpg",
         "related": related, "source": source, "summary": "GİZLİ ÖZET METNİ saklanmamalı", "url": url}
    d.update(kw)
    return d


def adapter(handler, tickers=("NVDA",), max_items=10, **kw):
    http, _ = client(handler, headers={"X-Finnhub-Token": KEY}, secrets=(KEY,), max_retries=0)
    return FinnhubAdapter(KEY, list(tickers), http, max_items, now=lambda: NOW, **kw)


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


def test_disabled_without_key_and_hint_tells_user_to_get_their_own_key():
    a = FinnhubAdapter(None, ["NVDA"], None)
    assert not a.is_configured() and "FINNHUB_API_KEY" in a.config_hint and "SİZ" in a.config_hint


def test_key_is_sent_in_header_never_in_url_or_params():
    seen = []

    def h(req):
        seen.append((str(req.url), req.headers.get("x-finnhub-token")))
        return json_resp([art()])

    adapter(h).fetch(WINDOW)
    (url, header), = seen
    assert header == KEY and KEY not in url and "token" not in url.lower()
    assert "symbol=NVDA" in url and "from=2026-10-05" in url and "to=2026-10-12" in url


def test_normalize_keeps_headline_url_publisher_unix_time_and_drops_summary_and_image():
    a = adapter(lambda r: json_resp([art()]))
    (raw,) = a.fetch(WINDOW)
    assert "GİZLİ" not in str(raw.payload) and "image" not in raw.payload and "summary" not in raw.payload
    c = a.normalize(raw)
    assert c.published_at == datetime(2026, 10, 12, 14, 30) and c.published_at_estimated is False  # UNIX saniye -> UTC
    assert (c.url, c.publisher, c.title, c.source_type, c.provider) == ("https://news.example/a", "Yahoo", "NVIDIA unveils new RTX chip for laptops", "news_aggregated", "finnhub")
    assert c.companies == ("NVIDIA Corp.",) and c.event_type == "product_tech" and c.claim is None and c.summary is None
    assert c.classification_note.startswith("content.product")


@pytest.mark.parametrize("override,reason", [
    ({"headline": ""}, "başlık yok"),
    ({"url": ""}, "geçerli URL yok"),
    ({"url": "javascript:alert(1)"}, "geçerli URL yok"),
    ({"datetime": None}, "yayın zamanı"),
    ({"datetime": 0}, "yayın zamanı"),
    ({"datetime": "dün"}, "yayın zamanı"),
    ({"datetime": 10**30}, "yayın zamanı"),
])
def test_missing_or_bad_fields_are_skipped_never_invented(override, reason):
    a = adapter(lambda r: json_resp([art(**override)]))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw) is None and reason in a.skip_reasons[raw.provider_id]


ROUNDUP = "NVIDIA, Microsoft, Advanced Micro Devices and Alphabet Inc rally"


@pytest.mark.parametrize("related,headline,ok", [
    ("NVDA", "NVIDIA unveils new RTX chip for laptops", True),
    ("NVDA,MSFT", "NVIDIA and Microsoft expand cloud partnership", True),   # iki şirket başlıkta
    ("", "NVIDIA unveils new RTX chip for laptops", False),                  # related boş
    ("AAPL", "NVIDIA unveils new RTX chip for laptops", False),              # sorgulanan sembol related'da yok
    ("NVDA,MSFT,AMD,GOOGL", ROUNDUP, False),                                 # 4 izlenen şirket = derleme
    # CANLI GÖZLEM (2026-10-15): related=NVDA ama başlık NVIDIA'yı anmıyor (Apple/AMD/genel piyasa) → bağlanmaz
    ("NVDA", "Apple Is Reportedly Bringing AI to China in December", False),
    ("NVDA", "Tech sell-off rolls on as hot inflation data stokes rate worries", False),
])
def test_company_link_requires_symbol_in_related_AND_company_named_in_headline(related, headline, ok):
    a = adapter(lambda r: json_resp([art(related=related, headline=headline)]))
    (raw,) = a.fetch(WINDOW)
    c = a.normalize(raw)
    assert (c is not None) == ok
    if not ok and related:
        assert "belirsiz" in a.skip_reasons[raw.provider_id]
    if ok and "Microsoft" in headline:
        assert set(c.companies) == {"NVIDIA Corp.", "Microsoft Corp."}


@pytest.mark.parametrize("bad_url", [
    "https://finnhub.io/api/news?id=1&token=abc", f"https://finnhub.io/api/news?id=1&x={KEY}", "https://finnhub.io/api/news?api_key=zzz",
])
def test_url_carrying_a_token_or_the_key_is_never_stored(bad_url):
    a = adapter(lambda r: json_resp([art(url=bad_url)]))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw) is None and "anahtar/token" in a.skip_reasons[raw.provider_id]


def test_finnhub_redirect_url_form_seen_live_is_accepted():
    a = adapter(lambda r: json_resp([art(url="https://finnhub.io/api/news?id=abc123")]))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw).url == "https://finnhub.io/api/news?id=abc123"


def test_error_dict_malformed_body_and_per_symbol_failures_do_not_stop_other_symbols():
    def h(req):
        sym = req.url.params["symbol"]
        if sym == "NVDA":
            return json_resp({"error": "bir hata"})
        if sym == "MSFT":
            return json_resp("liste değil")
        if sym == "AMD":
            return httpx.Response(500)
        return json_resp([art(id=7, related="AAPL", url="https://news.example/aapl")])

    a = adapter(h, tickers=("NVDA", "MSFT", "AMD", "AAPL"))
    raws = a.fetch(WINDOW)
    assert [r.payload["symbol"] for r in raws] == ["AAPL"] and a.failed == 3 and a.attempted == 4


def test_rate_limit_429_and_invalid_key_are_not_retried_and_stop_the_run():
    calls = []

    def h(req):
        calls.append(1)
        return httpx.Response(429)

    with pytest.raises(RateLimited):
        adapter(h, tickers=("NVDA", "MSFT")).fetch(WINDOW)
    assert len(calls) == 1

    with pytest.raises(ProviderAuthError):
        adapter(lambda r: httpx.Response(401), tickers=("NVDA", "MSFT")).fetch(WINDOW)


def test_newest_first_limit_and_same_article_under_two_symbols_is_one_record(live_db):
    def h(req):
        return json_resp([art(id=i, url=f"https://n.example/{i}", ts=TS + i * 60, related="NVDA,MSFT", headline=f"NVIDIA and Microsoft haber {i}") for i in range(1, 6)])

    a = adapter(h, tickers=("NVDA", "MSFT"), max_items=3)
    raws = a.fetch(WINDOW)
    assert [r.payload["id"] for r in raws if r.payload["symbol"] == "NVDA"] == [5, 4, 3]  # en yeni 3
    (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW)
    assert rep.fetched == 6 and rep.new_raw == 3 and rep.duplicates == 3 and rep.new_events == 3  # aynı makale iki sembolde tek kayıt


def test_runner_is_idempotent_and_marks_aggregated_news_single_source(live_db, api):
    h = lambda r: json_resp([art(id=1), art(id=2, url="https://n.example/2", headline="NVIDIA to Report Fiscal Results", source="CNBC")])
    (r1,) = run_all(live_db, [adapter(h)], days=7, now_fn=lambda: NOW, force=True)
    assert r1.status == "ok" and r1.new_events == 2
    before = [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)]
    (r2,) = run_all(live_db, [adapter(h)], days=7, now_fn=lambda: NOW, force=True)
    assert r2.new_raw == 0 and r2.new_events == 0
    assert [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)] == before
    live = api.get("/api/events?demo=false").json()
    assert [e["title"] for e in live] == ["NVIDIA unveils new RTX chip for laptops"]  # rutin ilan (Report ... Results) belge: listede yok
    d = api.get(f"/api/events/{live[0]['id']}").json()
    assert d["verification_status"] == "single_source" and d["sources"][0]["source_type"] == "news_aggregated"
    assert d["sources"][0]["published_at"] == "2026-10-12T14:30:00" and d["topic_label"] == "Ürün ve teknoloji"
    assert "bağımsız" in d["verification_reason"]


def test_two_aggregated_publishers_are_not_independent_corroboration():
    from types import SimpleNamespace as S
    v = verify([S(publisher="Yahoo", source_type="news_aggregated", wire_origin=None, contradicts=False),
                S(publisher="CNBC", source_type="news_aggregated", wire_origin=None, contradicts=False)])
    assert v.status == "single_source" and v.independent_sources == 1


def test_company_press_release_and_aggregated_news_become_a_suggestion_not_a_merge(live_db):
    from app.grouping import ArticleCandidate
    from app.grouping_service import apply_grouping
    title = "NVIDIA unveils new RTX chip for laptops"
    apply_grouping(live_db, [ArticleCandidate(url="https://nvidianews.nvidia.com/x", publisher="NVIDIA Newsroom", title=title,
                                              published_at=datetime(2026, 10, 12, 13, 0), source_type="company_pr", event_type="product_tech",
                                              companies=("NVIDIA Corp.",))])
    (rep,) = run_all(live_db, [adapter(lambda r: json_resp([art()]))], days=7, now_fn=lambda: NOW, force=True)
    assert rep.new_events == 1 and rep.attached == 0
    assert live_db.scalar(select(func.count()).select_from(MergeSuggestion)) == 1
    assert live_db.scalar(select(func.count()).select_from(Event).where(Event.is_demo.is_(False))) == 2  # iki kayıt da korundu


def test_key_never_appears_in_logs_messages_db_or_raw_payloads(live_db, caplog):
    def h(req):
        if req.url.params["symbol"] == "MSFT":
            raise httpx.InvalidURL(f"bad {req.url} header {KEY}")
        return json_resp([art()])

    a = adapter(h, tickers=("NVDA", "MSFT"))
    with caplog.at_level(logging.DEBUG):
        (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert rep.status == "partial"
    blob = rep.message + " ".join(m or "" for (m,) in live_db.execute(select(IngestionRun.message)))
    blob += " ".join(str(r.payload) for r in live_db.scalars(select(RawRecord)))
    assert KEY not in blob and KEY not in caplog.text
