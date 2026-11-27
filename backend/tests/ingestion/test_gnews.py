"""M4: GNews search adaptörü (mock; AĞ YOK). Fixture'lar elle yazılmıştır; canlı yanıttan yakalanmamıştır."""
import logging
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion.base import Window
from app.ingestion.errors import ProviderAuthError, RateLimited
from app.ingestion.gnews import FREE_MAX_PER_REQUEST, MAX_REQUESTS_CAP, MIN_INTERVAL_SECONDS, GNewsAdapter, build
from app.ingestion.runner import run_all
from app.models import Event, IngestionRun, RawRecord, SourceArticle

from .helpers import NOW, client, json_resp

KEY = "0123456789abcdef0123456789abcdef"  # sahte (biçimi gerçeğe benzer; gerçek anahtar değildir)
WINDOW = Window(since=NOW - timedelta(days=7), until=NOW)


def art(id="a1", title="NVIDIA unveils new RTX chip for laptops", url="https://news.example/a", name="Reuters",
        published="2026-10-12T09:30:00Z", **kw):
    d = {"id": id, "title": title, "description": "GİZLİ AÇIKLAMA saklanmamalı", "content": "GİZLİ İÇERİK... [1862 chars]",
         "url": url, "image": "https://img.example/x.jpg", "publishedAt": published, "lang": "en",
         "source": {"id": "s1", "name": name, "url": "https://publisher.example", "country": "us"}}
    d.update(kw)
    return d


def body(*arts, info=True):
    b = {"totalArticles": len(arts), "articles": list(arts)}
    if info:
        b["information"] = {"realTimeArticles": {"message": "On the Free plan, articles arrive with a 12-hour delay."}}
    return b


def adapter(handler, tickers=("NVDA",), max_requests=3, **kw):
    http, sleeps = client(handler, headers={"X-Api-Key": KEY}, secrets=(KEY,), max_retries=0, min_interval=MIN_INTERVAL_SECONDS)
    a = GNewsAdapter(KEY, list(tickers), http, enabled=True, max_requests=max_requests, now=lambda: NOW, **kw)
    return a, sleeps


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


# ---------------------------------------------------------------- yapılandırma: varsayılan kapalı
def test_disabled_by_default_and_without_key():
    from app.config import Settings
    s = Settings(_env_file=None)
    assert s.gnews_enabled is False and s.gnews_api_key is None
    a = build(s, http_factory=lambda **kw: pytest.fail("kapalıyken HTTP istemcisi kurulmamalı"))
    assert not a.is_configured() and a.http is None and "GNEWS_ENABLED" in a.config_hint and "GNEWS_API_KEY" in a.config_hint
    assert not GNewsAdapter(None, ["NVDA"], None, enabled=True).is_configured()  # anahtar yok
    assert not GNewsAdapter(KEY, ["NVDA"], None, enabled=False).is_configured()  # anahtar var ama kapalı


def test_build_puts_key_only_in_header_with_free_plan_throttle_and_no_retry():
    seen = {}

    class S:
        gnews_enabled, gnews_api_key, gnews_tickers, gnews_max_requests = True, KEY, "NVDA,MSFT", 99

    a = build(S(), http_factory=lambda **kw: seen.update(kw) or object())
    assert seen["headers"] == {"X-Api-Key": KEY} and seen["secrets"] == (KEY,)
    assert seen["min_interval"] >= 1.0 and seen["max_retries"] == 0  # saniyede ≤1 istek; kota harcayan yeniden deneme yok
    assert a.max_requests == MAX_REQUESTS_CAP and a.max_items == FREE_MAX_PER_REQUEST  # tavanlar kodda sabit


# ---------------------------------------------------------------- istek biçimi ve sınırlar
def test_key_is_sent_only_in_x_api_key_header_never_in_url():
    seen = []

    def h(req):
        seen.append((str(req.url), req.headers.get("x-api-key")))
        return json_resp(body(art()))

    a, _ = adapter(h)
    a.fetch(WINDOW)
    (url, header), = seen
    assert header == KEY and KEY not in url and "apikey" not in url.lower() and "token" not in url.lower()
    assert "q=%22nvidia%22" in url and "lang=en" in url and "max=10" in url and "from=2026-10-05T12%3A00%3A00Z" in url


def test_only_watchlist_tickers_are_queried_and_requests_per_run_are_capped():
    calls = []

    def h(req):
        calls.append(req.url.params["q"])
        return json_resp(body())

    a, sleeps = adapter(h, tickers=("NVDA", "ZZZZ", "MSFT", "XOM", "CVX"), max_requests=2)
    a.fetch(WINDOW)
    assert calls == ['"nvidia"', '"microsoft"']  # izlenmeyen sembol sorgulanmadı; tavan 2 istek
    assert a.attempted == 2 and any("ZZZZ" in w for w in a.warnings) and any("tavanı" in n for n in a.provider_notes)
    assert sleeps and all(s <= MIN_INTERVAL_SECONDS for s in sleeps)  # istekler arası bekleme uygulandı


def test_max_items_never_exceeds_free_plan_limit():
    a = GNewsAdapter(KEY, ["NVDA"], None, enabled=True, max_items=100, max_requests=500)
    assert a.max_items == FREE_MAX_PER_REQUEST and a.max_requests == MAX_REQUESTS_CAP


# ---------------------------------------------------------------- normalize: yalnızca izin verilen alanlar
def test_normalize_keeps_only_title_url_publisher_published_and_drops_description_content_image():
    a, _ = adapter(lambda r: json_resp(body(art())))
    (raw,) = a.fetch(WINDOW)
    assert set(raw.payload) == {"id", "ticker", "title", "url", "publishedAt", "source_name"}
    assert "GİZLİ" not in str(raw.payload) and "img.example" not in str(raw.payload)
    c = a.normalize(raw)
    assert (c.url, c.publisher, c.title, c.source_type, c.provider) == (
        "https://news.example/a", "Reuters", "NVIDIA unveils new RTX chip for laptops", "news_aggregated", "gnews")
    assert c.published_at == datetime(2026, 10, 12, 9, 30) and c.published_at_estimated is False
    assert c.companies == ("NVIDIA Corp.",) and c.summary is None and c.claim is None


@pytest.mark.parametrize("published,expected", [
    ("2026-10-12T09:30:00Z", datetime(2026, 10, 12, 9, 30)),
    ("2026-10-12T09:30:00.500Z", datetime(2026, 10, 12, 9, 30, 0, 500000)),
    ("2026-10-12T12:30:00+03:00", datetime(2026, 10, 12, 9, 30)),  # UTC'ye çevrilir
])
def test_published_at_is_parsed_to_utc(published, expected):
    a, _ = adapter(lambda r: json_resp(body(art(published=published))))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw).published_at == expected


@pytest.mark.parametrize("override,reason", [
    ({"title": ""}, "başlık yok"),
    ({"title": None}, "başlık yok"),
    ({"url": ""}, "geçerli URL yok"),
    ({"url": "javascript:alert(1)"}, "geçerli URL yok"),
    ({"publishedAt": None}, "yayın zamanı"),
    ({"publishedAt": "dün"}, "yayın zamanı"),
    ({"publishedAt": "2026-10-12T09:30:00"}, "yayın zamanı"),  # saat dilimi yok: varsayılmaz
    ({"publishedAt": "2026-13-45T99:00:00Z"}, "yayın zamanı"),
    ({"publishedAt": 1760261400}, "yayın zamanı"),
])
def test_missing_or_bad_fields_are_skipped_never_invented(override, reason):
    a, _ = adapter(lambda r: json_resp(body(art(**override))))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw) is None and reason in a.skip_reasons[raw.provider_id]


@pytest.mark.parametrize("source", [None, {}, {"name": ""}, {"name": "  "}, {"name": "GNews"}, "Reuters"])
def test_missing_or_ambiguous_publisher_is_not_linked_to_a_company(source):
    a, _ = adapter(lambda r: json_resp(body(art(source=source))))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw) is None and "yayıncı" in a.skip_reasons[raw.provider_id]


@pytest.mark.parametrize("title,ok", [
    ("NVIDIA unveils new RTX chip for laptops", True),
    ("Chip stocks slide as rates rise", False),                                                 # başlık şirketi anmıyor
    ("NVIDIA, Microsoft, Exxon and Chevron lead market moves", False),                          # 4 izlenen şirket = derleme
    ("NVIDIA and Microsoft expand cloud partnership", True),
])
def test_company_link_requires_queried_company_in_title(title, ok):
    a, _ = adapter(lambda r: json_resp(body(art(title=title))))
    (raw,) = a.fetch(WINDOW)
    c = a.normalize(raw)
    assert (c is not None) == ok
    if not ok:
        assert "belirsiz" in a.skip_reasons[raw.provider_id]
    if ok and "Microsoft" in title:
        assert c.companies == ("NVIDIA Corp.", "Microsoft Corp.")


def test_url_carrying_the_key_or_a_token_is_never_stored():
    a, _ = adapter(lambda r: json_resp(body(art(id="k1", url=f"https://n.example/x?ref={KEY}"), art(id="k2", url="https://n.example/y?apikey=zzz"))))
    raws = a.fetch(WINDOW)
    assert all(a.normalize(r) is None and "anahtar/token" in a.skip_reasons[r.provider_id] for r in raws)


# ---------------------------------------------------------------- hata durumları
def test_malformed_body_and_server_error_do_not_stop_other_tickers():
    def h(req):
        q = req.url.params["q"]
        if q == '"nvidia"':
            return json_resp(["liste"])
        if q == '"microsoft"':
            return httpx.Response(500)
        return json_resp(body(art(id="x1", title="Exxon raises dividend", url="https://n.example/x")))

    a, _ = adapter(h, tickers=("NVDA", "MSFT", "XOM"))
    raws = a.fetch(WINDOW)
    assert [r.payload["ticker"] for r in raws] == ["XOM"] and a.failed == 2 and a.attempted == 3


@pytest.mark.parametrize("status", [401, 403])
def test_auth_or_quota_401_403_stops_the_run_without_retry_and_explains_quota(status):
    calls = []

    def h(req):
        calls.append(1)
        return json_resp({"errors": ["Your daily quota of 100 requests is used up."]}, status=status)

    a, _ = adapter(h, tickers=("NVDA", "MSFT"))
    with pytest.raises(ProviderAuthError) as ei:
        a.fetch(WINDOW)
    assert len(calls) == 1 and "kota" in str(ei.value) and KEY not in str(ei.value)


def test_rate_limit_429_is_not_retried_and_stops_the_run():
    calls = []

    def h(req):
        calls.append(1)
        return httpx.Response(429, headers={"retry-after": "1"})

    a, _ = adapter(h, tickers=("NVDA", "MSFT"))
    with pytest.raises(RateLimited):
        a.fetch(WINDOW)
    assert len(calls) == 1  # max_retries=0: kota harcayan yeniden deneme yok


def test_429_through_runner_is_recorded_as_rate_limited_and_key_never_leaks(live_db, caplog):
    a, _ = adapter(lambda r: httpx.Response(429))
    with caplog.at_level(logging.DEBUG):
        (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert rep.status == "rate_limited"
    blob = rep.message + " ".join(m or "" for (m,) in live_db.execute(select(IngestionRun.message)))
    assert KEY not in blob and KEY not in caplog.text


# ---------------------------------------------------------------- tekrarlar, bağımsızlık ve idempotens
def test_duplicate_urls_and_same_article_under_two_tickers_do_not_create_duplicates(live_db):
    shared = art(id="same", title="NVIDIA and Microsoft expand cloud partnership", url="https://n.example/shared")
    copy = art(id="other-id", title="NVIDIA and Microsoft expand cloud partnership", url="https://n.example/shared")

    def h(req):
        return json_resp(body(shared, copy))

    a, _ = adapter(h, tickers=("NVDA", "MSFT"))
    (rep,) = run_all(live_db, [a], days=7, now_fn=lambda: NOW, force=True)
    assert rep.fetched == 4 and rep.new_events == 1
    assert live_db.scalar(select(func.count()).select_from(SourceArticle).where(SourceArticle.url == "https://n.example/shared")) == 1


def test_runner_is_idempotent_and_aggregated_news_stays_single_source(live_db, api):
    h = lambda r: json_resp(body(art(id="a1"), art(id="a2", url="https://n.example/2", name="AP",  # noqa: E731
                                                    title="NVIDIA unveils new RTX chip for laptops")))
    (r1,) = run_all(live_db, [adapter(h)[0]], days=7, now_fn=lambda: NOW, force=True)
    assert r1.status == "ok"
    before = [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)]
    (r2,) = run_all(live_db, [adapter(h)[0]], days=7, now_fn=lambda: NOW, force=True)
    assert r2.new_raw == 0 and r2.new_events == 0
    assert [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)] == before
    live = api.get("/api/events?demo=false").json()
    d = api.get(f"/api/events/{live[0]['id']}").json()
    assert {s["source_type"] for s in d["sources"]} == {"news_aggregated"}
    assert d["verification_status"] == "single_source"  # iki yayıncı (Reuters, AP) toplayıcıdan: bağımsız teyit SAYILMAZ


# ---------------------------------------------------------------- HABA-11: basın bülteni dağıtıcıları
@pytest.mark.parametrize("url,expected", [
    ("https://www.prnewswire.com/news-releases/nvidia-x-302.html", "press_release_wire"),
    ("https://www.businesswire.com/news/home/2026/en/", "press_release_wire"),
    ("https://www.globenewswire.com/news-release/2026/10/12/1/0/en/x.html", "press_release_wire"),
    ("https://www.accesswire.com/1234/x", "press_release_wire"),
    ("https://www.newsfilecorp.com/release/1/x", "press_release_wire"),
    ("https://www.manilatimes.net/2026/10/12/tmt-newswire/pr-newswire/x/1", "press_release_wire"),  # yeniden yayın
    ("https://news.example/a", "news_aggregated"),
    ("https://news.example/tech/prnewswire-story-analysis", "news_aggregated"),  # yalnızca TAM segment eşleşir
    ("https://notprnewswire.com/a", "news_aggregated"),  # alan adı sonek benzerliği dağıtıcı SAYILMAZ
])
def test_press_release_distributor_url_gets_its_own_source_type(url, expected):
    a, _ = adapter(lambda r: json_resp(body(art(url=url, name="PR Newswire"))))
    (raw,) = a.fetch(WINDOW)
    assert a.normalize(raw).source_type == expected


def test_distributor_plus_one_news_is_not_corroborated():
    from types import SimpleNamespace as S

    from app.verification import verify
    wire = S(publisher="PR Newswire", source_type="press_release_wire", wire_origin=None, contradicts=False)
    news = S(publisher="The Guardian", source_type="news", wire_origin=None, contradicts=False)
    v = verify([wire, news])
    assert v.status == "single_source" and v.independent_sources == 1 and "dağıtıcısı" in v.reason
    only = verify([wire])
    assert only.status == "single_source" and only.independent_sources == 0 and only.has_primary_document is False
    # eski davranış: aynı kayıt `news_aggregated` olsaydı iki bağımsız köken sayılıp corroborated olurdu
    assert verify([S(**{**vars(wire), "source_type": "news_aggregated"}), news]).status == "corroborated"
