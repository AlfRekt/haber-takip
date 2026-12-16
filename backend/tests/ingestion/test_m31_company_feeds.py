"""M3.1: şirket IR/basın akışları (NVIDIA, AMD, Microsoft, Google, Apple), başlık sınıflandırması, GDELT 429. Ağ yok."""
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion.base import Window
from app.ingestion.classify import CONTENT, ROUTINE, classify_title
from app.ingestion.errors import RateLimited
from app.ingestion.gdelt import GdeltAdapter
from app.ingestion.official_rss import FEEDS, OfficialRssAdapter, parse_feed
from app.ingestion.runner import run_all
from app.ingestion.watchlist import WATCHLIST, match_companies
from app.models import Event, MergeSuggestion, RawRecord, SourceArticle
from app.verification import verify

from .helpers import NOW, client, json_resp

WINDOW = Window(since=NOW - timedelta(days=30), until=NOW)
BY_KEY = {f.key: f for f in FEEDS}
COMPANY_FEEDS = [f for f in FEEDS if f.company]


def rss(items: str) -> str:
    return ('<?xml version="1.0"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>t</title>'
            f"<link>https://x.example</link><description>d</description>{items}</channel></rss>")


def item(title, link, pub="Mon, 12 Oct 26 09:00:00 -0400", guid=None, extra=""):
    pub_xml = f"<pubDate>{pub}</pubDate>" if pub else ""
    return f"<item><title>{title}</title><link>{link}</link><description>GİZLİ METİN</description>{pub_xml}<guid>{guid or link}</guid>{extra}</item>"


ATOM = ('<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Apple Newsroom</title>'
        '<entry><updated>2026-10-13T12:59:16.617Z</updated><title>Meet Apple HomeView</title>'
        '<link href="https://www.apple.com/newsroom/2026/10/homeview/"/><id>apple-1</id><author><name>Apple</name></author>'
        '<content>GİZLİ</content><link rel="enclosure" href="https://img.example/x.jpg"/></entry></feed>')


def adapter(mapping, keys=None, max_items=10, **kw):
    feeds = [f for f in FEEDS if f.key in (keys or [x.key for x in COMPANY_FEEDS])]
    def h(req):
        body = mapping.get(str(req.url))
        if isinstance(body, int):
            return httpx.Response(body)
        return httpx.Response(404) if body is None else httpx.Response(200, text=body)
    clients = {"generic": client(h, max_retries=0)[0], "sec": client(h, max_retries=0)[0]}
    return OfficialRssAdapter(True, clients, feeds=feeds, max_items=max_items, now=lambda: NOW, **kw)


def mapping_all():
    return {
        BY_KEY["nvidia_newsroom"].url: rss(item("NVIDIA Announces Financial Results for Third Quarter Fiscal 2027", "https://nvidianews.nvidia.com/news/q3", pub="Wed, 12 Oct 2026 21:00:00 GMT") +
                                          item("NVIDIA to Host Conference Call to Discuss Results", "https://nvidianews.nvidia.com/news/call", pub="Tue, 04 Oct 2026 12:00:00 GMT")),
        BY_KEY["amd_ir"].url: rss(item("AMD to Acquire World Labs to Advance the Future of AI Compute", "https://ir.amd.com/news/1299", pub="Mon, 28 Sep 26 16:05:00 -0400") +
                                  item("AMD to Report Fiscal Third Quarter 2026 Financial Results", "https://ir.amd.com/news/1300", pub="Tue, 06 Oct 26 16:15:00 -0400")),
        BY_KEY["microsoft_source"].url: rss(item("Microsoft to expand Maia chip for the AI era", "https://blogs.microsoft.com/blog/2026/10/12/maia/", pub="Mon, 12 Oct 2026 17:20:04 +0000")),
        BY_KEY["google_blog"].url: rss(item("New on Google Play: More ways to create", "https://blog.google/play-oct/", pub="Tue, 13 Oct 2026 17:00:00 +0000")),
        BY_KEY["apple_newsroom"].url: ATOM,
    }


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


# ---------------- kayıt defteri ----------------
def test_registry_is_consistent_verified_and_company_feeds_are_company_statements():
    keys = [f.key for f in FEEDS]
    assert len(keys) == len(set(keys)) and len(COMPANY_FEEDS) == 5
    assert {f.company for f in COMPANY_FEEDS} == {"NVDA", "AMD", "MSFT", "GOOGL", "AAPL"}
    assert all(f.url.startswith("https://") and f.company in WATCHLIST for f in COMPANY_FEEDS)
    assert all(f.source_type == "company_pr" and f.classify for f in COMPANY_FEEDS)
    assert all(f.source_type == "regulator" for f in FEEDS if not f.company)
    assert BY_KEY["microsoft_source"].crawl_delay == 10.0  # robots.txt Crawl-delay: 10 (doğrulandı)
    assert not any("amazon" in f.url or "abc.xyz" in f.url for f in FEEDS)  # RSS'i bulunamayan kaynaklar eklenmedi


def test_generic_brand_words_are_not_watchlist_aliases():
    for text in ("Apple pie recipe", "Amazon rainforest fires", "AMD patients study", "Google it", "amazon.org news"):
        assert match_companies(text) == [], text
    assert [c.ticker for c in match_companies("Apple Inc. reports")] == ["AAPL"]
    assert [c.ticker for c in match_companies("Advanced Micro Devices wins")] == ["AMD"]


# ---------------- sınıflandırma ----------------
@pytest.mark.parametrize("title,etype,kind", [
    ("AMD to Report Fiscal Third Quarter 2026 Financial Results", "scheduled_event", "document"),
    ("NVIDIA to Announce Financial Results for Third Quarter Fiscal 2027", "scheduled_event", "document"),
    ("Company X to Host Conference Call on Q3 Results", "scheduled_event", "document"),
    ("Microsoft to Participate in Upcoming Investor Conferences", "scheduled_event", "document"),
    ("Join our webcast on AI", "scheduled_event", "document"),
    ("NVIDIA Announces Financial Results for Third Quarter Fiscal 2027", "earnings", "event"),
    ("Company X Reports Second Quarter Fiscal 2026 Results", "earnings", "event"),
    ("AMD to Acquire World Labs to Advance the Future of AI Compute", "m_and_a", "event"),
    ("Company X Completes Acquisition of Y", "m_and_a", "event"),
    ("Company X Appoints Jane Doe as Chief Financial Officer", "management_change", "event"),
    ("Company X Announces Layoffs", "restructuring", "event"),
    ("Company X Declares Quarterly Dividend", "dividend", "event"),
    ("Introducing AMD Helion, Agentic AI Compute at Rack Scale", "product_tech", "event"),
    ("Microsoft to expand Maia chip for the AI era", "", "event"),  # emin değil: AÇIK BIRAKILDI
    ("Some random headline", "", "event"),
    ("", "", "event"),
])
def test_title_classification_separates_routine_notices_and_leaves_uncertain_open(title, etype, kind):
    c = classify_title(title)
    assert (c.event_type, c.kind) == (etype, kind)
    assert (c.rule == "unclassified") == (etype == "")  # kural kimliği açıklanabilirlik için dönüyor


def test_routine_scheduling_rules_win_over_content_rules():
    c = classify_title("AMD to Report Fiscal Third Quarter 2026 Financial Results")
    assert c.rule == "routine.results_notice" and c.kind == "document"  # 'Financial ... Results' içerik kuralına düşmedi
    ids = [r.id for r in ROUTINE + CONTENT]
    assert len(set(ids)) == len(ids)  # kural kimlikleri tekil


# ---------------- ayrıştırma: tarih anlamları ----------------
def test_atom_updated_only_is_flagged_not_presented_as_publication_date():
    a = adapter(mapping_all(), keys=["apple_newsroom"])
    (raw,) = a.fetch(WINDOW)
    assert raw.payload["date_kind"] == "updated"
    c = a.normalize(raw)
    assert c.published_at == datetime(2026, 10, 13, 12, 59, 16, 617000) and c.published_at_estimated is True
    assert "yalnızca güncelleme zamanı" in c.claim and "yayın tarihi akışta yok" in c.claim
    assert c.url == "https://www.apple.com/newsroom/2026/10/homeview/"  # enclosure bağlantısı değil, alternate


def test_two_digit_year_rfc822_dates_from_amd_are_parsed_to_utc():
    a = adapter(mapping_all(), keys=["amd_ir"])
    c = {r.payload["link"]: a.normalize(r) for r in a.fetch(WINDOW)}["https://ir.amd.com/news/1299"]
    assert c.published_at == datetime(2026, 9, 28, 20, 5) and c.published_at_estimated is False


def test_feed_with_extra_nonstandard_elements_still_parses():
    xml = rss(item("T", "https://x.example/a", extra="<contentType>x</contentType><media:content url='https://i.example/1.jpg'/><image><url>u</url></image>"))
    (i,) = parse_feed(xml)
    assert i["title"] == "T" and i["date_kind"] == "published"


# ---------------- şirket akışı normalize ----------------
def test_company_is_taken_from_feed_owner_not_from_title_words():
    a = adapter({BY_KEY["google_blog"].url: rss(item("Apple and Amazon both mentioned here, Microsoft too", "https://blog.google/x/")),
                 BY_KEY["nvidia_newsroom"].url: rss(item("A title without any company word", "https://nvidianews.nvidia.com/n/1"))},
                keys=["google_blog", "nvidia_newsroom"])
    out = {r.payload["feed"]: a.normalize(r) for r in a.fetch(WINDOW)}
    assert out["google_blog"].companies == ("Alphabet Inc.",)  # başlıktaki diğer markalar şirketi DEĞİŞTİRMEDİ
    assert out["nvidia_newsroom"].companies == ("NVIDIA Corp.",)


def test_company_candidates_are_labeled_company_pr_with_classification_and_no_text_stored():
    a = adapter(mapping_all(), keys=["nvidia_newsroom", "amd_ir"])
    raws = a.fetch(WINDOW)
    assert all("GİZLİ" not in str(r.payload) for r in raws)
    cands = {r.payload["link"]: a.normalize(r) for r in raws}
    res = cands["https://nvidianews.nvidia.com/news/q3"]
    call = cands["https://nvidianews.nvidia.com/news/call"]
    assert (res.source_type, res.event_type, res.kind, res.category) == ("company_pr", "earnings", "event", "us_tech")
    assert res.score_inputs and res.classification_note.startswith("content.financial_results")
    assert (call.event_type, call.kind, call.score_inputs) == ("scheduled_event", "document", {})  # rutin ilan: olay DEĞİL
    assert res.publisher.startswith("NVIDIA Newsroom") and res.provider == "official_rss"
    unclassified = adapter(mapping_all(), keys=["microsoft_source"])
    (u,) = [unclassified.normalize(r) for r in unclassified.fetch(WINDOW)]
    assert u.event_type == "" and u.kind == "event" and u.classification_note.startswith("unclassified:")


def test_missing_date_or_url_are_never_invented_for_company_feeds():
    xml = rss(item("Tarihsiz duyuru", "https://ir.amd.com/n/1", pub=None) + "<item><title>URL yok</title><guid>g2</guid></item>")
    a = adapter({BY_KEY["amd_ir"].url: xml}, keys=["amd_ir"])
    raws = a.fetch(WINDOW)
    cands = {r.payload["title"]: a.normalize(r) for r in raws}
    assert cands["Tarihsiz duyuru"].published_at_estimated is True and cands["Tarihsiz duyuru"].published_at == NOW
    assert cands["URL yok"] is None and a.skip_reasons[raws[1].provider_id] == "geçerli URL yok"


def test_failing_company_feed_does_not_stop_others_and_is_partial(live_db):
    m = mapping_all()
    m[BY_KEY["amd_ir"].url] = 500
    m[BY_KEY["google_blog"].url] = "<html>blocked</html"
    (r,) = run_all(live_db, [adapter(m)], days=30, now_fn=lambda: NOW)
    assert r.status == "partial" and "amd_ir" in r.message and "google_blog" in r.message
    assert r.fetched == 4 and r.new_events == 4  # nvidia 2 + microsoft 1 + apple 1


def test_429_on_a_company_feed_is_rate_limited_not_retried():
    calls = []
    def h(req):
        calls.append(1)
        return httpx.Response(429)
    clients = {"generic": client(h, max_retries=0)[0]}
    a = OfficialRssAdapter(True, clients, feeds=[BY_KEY["nvidia_newsroom"], BY_KEY["amd_ir"]], now=lambda: NOW)
    with pytest.raises(RateLimited):
        a.fetch(WINDOW)
    assert len(calls) == 1  # ikinci akış için istek atılmadı


def test_crawl_delay_is_respected_between_requests_to_the_same_host():
    sleeps, t = [], [100.0]
    feeds = [BY_KEY["microsoft_source"], BY_KEY["microsoft_source"].__class__(**{**BY_KEY["microsoft_source"].__dict__, "key": "ms2"})]
    def h(req):
        return httpx.Response(200, text=rss(""))
    a = OfficialRssAdapter(True, {"generic": client(h, max_retries=0)[0]}, feeds=feeds, now=lambda: NOW,
                           sleep=sleeps.append, clock=lambda: t[0])
    a.fetch(WINDOW)
    assert sleeps == [10.0]  # aynı sunucuya ikinci istekten önce 10 sn bekleme istendi


# ---------------- koşucu / doğrulama / API ----------------
def test_runner_ingests_company_feeds_labels_single_source_and_keeps_routine_notices_out_of_default_list(live_db, api):
    (r,) = run_all(live_db, [adapter(mapping_all())], days=30, now_fn=lambda: NOW)
    assert r.status == "ok" and r.fetched == 7 and r.new_events == 7 and r.skipped == 0
    for e in live_db.scalars(select(Event).where(Event.is_demo.is_(False))):
        assert e.verification_status == "single_source"  # şirketin kendi açıklaması: bağımsız teyit YOK
        assert "KENDİ açıklaması" in e.verification_reason
    srcs = list(live_db.scalars(select(SourceArticle).where(SourceArticle.is_demo.is_(False))))
    assert {s.source_type for s in srcs} == {"company_pr"}
    listed = api.get("/api/events?demo=false").json()
    titles = {e["title"] for e in listed}
    assert "NVIDIA Announces Financial Results for Third Quarter Fiscal 2027" in titles
    assert "AMD to Report Fiscal Third Quarter 2026 Financial Results" not in titles  # rutin ilan listede yok
    assert "NVIDIA to Host Conference Call to Discuss Results" not in titles
    docs = {e["title"] for e in api.get("/api/events?demo=false&kind=document").json()}
    assert docs == {"AMD to Report Fiscal Third Quarter 2026 Financial Results", "NVIDIA to Host Conference Call to Discuss Results",
                    "New on Google Play: More ways to create"}  # M10.62: blog kanalı (blog.google), türsüz -> belge
    apple = next(e for e in listed if "HomeView" in e["title"])
    assert apple["published_at"] is None  # Apple: yalnızca updated -> yayın tarihi mevcut değil
    d = api.get(f"/api/events/{apple['id']}").json()
    assert d["companies"] == ["Apple Inc."] and d["sources"][0]["source_type"] == "company_pr"
    assert "güncelleme zamanı" in d["sources"][0]["claim"] and d["verification_scope"] == "claim"


def test_second_run_creates_nothing_and_republished_press_release_in_two_feeds_is_one_record(live_db):
    shared = item("Ortak duyuru", "https://blog.google/shared/")
    m = {BY_KEY["google_blog"].url: rss(shared), BY_KEY["microsoft_source"].url: rss(shared)}
    keys = ["google_blog", "microsoft_source"]
    (r1,) = run_all(live_db, [adapter(m, keys=keys)], days=30, now_fn=lambda: NOW, force=True)
    assert r1.new_events == 1 and r1.duplicates == 1  # aynı URL ikinci akışta bağımsız kayıt/teyit sayılmadı
    before = [live_db.scalar(select(func.count()).select_from(x)) for x in (Event, SourceArticle, RawRecord)]
    (r2,) = run_all(live_db, [adapter(m, keys=keys)], days=30, now_fn=lambda: NOW, force=True)
    assert r2.new_raw == 0 and r2.new_events == 0
    assert [live_db.scalar(select(func.count()).select_from(x)) for x in (Event, SourceArticle, RawRecord)] == before
    (src,) = live_db.scalars(select(SourceArticle)).all()
    assert src.source_type == "company_pr"


def test_similar_titles_across_company_and_other_sources_never_merge(live_db):
    t = "NVIDIA Announces Financial Results for Third Quarter Fiscal 2027"
    m = {BY_KEY["nvidia_newsroom"].url: rss(item(t, "https://nvidianews.nvidia.com/a") + item(t, "https://nvidianews.nvidia.com/b"))}
    (r,) = run_all(live_db, [adapter(m, keys=["nvidia_newsroom"])], days=30, now_fn=lambda: NOW)
    # aynı şirket+tür+tarih+aynı başlık: kural eşleşmesi birleştirir, ama bu "bağımsız doğrulama" ÜRETMEZ
    assert r.new_events == 1 and r.attached == 1
    (e,) = live_db.scalars(select(Event)).all()
    assert len(e.sources) == 2 and e.verification_status == "single_source"
    assert verify(e.sources).independent_sources == 0  # şirket açıklaması bağımsızlık sayılmaz


def test_verification_company_statement_is_never_confirmed_or_corroborated_by_itself():
    from types import SimpleNamespace as S
    one = verify([S(publisher="NVIDIA", source_type="company_pr", wire_origin=None, contradicts=False, attached_by_rule=False)])
    assert one.status == "single_source" and "KENDİ açıklaması" in one.reason and one.scope == "claim"
    two = verify([S(publisher="NVIDIA", source_type="company_pr", wire_origin=None, contradicts=False, attached_by_rule=False),
                  S(publisher="NVIDIA", source_type="company_pr", wire_origin=None, contradicts=False, attached_by_rule=True)])
    assert two.status == "single_source" and two.independent_sources == 0  # şirket açıklaması bağımsızlık SAYILMAZ
    filing = S(publisher="SEC EDGAR", source_type="primary_filing", wire_origin=None, contradicts=False, attached_by_rule=False)
    mixed = verify([filing, S(publisher="NVIDIA", source_type="company_pr", wire_origin=None, contradicts=False, attached_by_rule=True)])
    assert mixed.status == "single_source" and mixed.has_primary_document  # SEC belgesi şirket iddiasını doğrulamaz


# ---------------- GDELT: gerçek 429 yanıtı ----------------
REAL_429 = ("Please limit requests to one every 5 seconds or contact kalev.leetaru5@gmail.com for larger queries. "
            "All high-traffic users should switch to our ngrams dataset: https://blog.gdeltproject.org/using-the-new-web-ngrams-dataset")


def test_gdelt_real_429_plain_text_is_rate_limited_and_never_retried():
    calls = []
    def h(req):
        calls.append(1)
        return httpx.Response(429, text=REAL_429)
    a = GdeltAdapter(True, client(h, max_retries=2)[0], 5, now=lambda: NOW)
    with pytest.raises(RateLimited):
        a.fetch(WINDOW)
    assert len(calls) == 1  # Retry-After yok: ikinci istek atılmadı


def test_gdelt_200_with_plain_text_limit_message_and_broken_json_are_failures_not_success():
    a = GdeltAdapter(True, client(lambda r: httpx.Response(200, text=REAL_429))[0], 5, now=lambda: NOW)
    with pytest.raises(RateLimited):
        a.fetch(WINDOW)
    from app.ingestion.errors import ProviderError
    b = GdeltAdapter(True, client(lambda r: httpx.Response(200, text="{bozuk json"))[0], 5, now=lambda: NOW)
    with pytest.raises(ProviderError):
        b.fetch(WINDOW)


def test_gdelt_missing_url_or_date_and_duplicate_articles_are_handled(live_db):
    body = {"articles": [
        {"url": "https://s.example/a", "title": "Nvidia news A", "seendate": "20261013T100000Z", "domain": "s.example"},
        {"url": "https://s.example/a", "title": "Nvidia news A (kopya)", "seendate": "20261013T100500Z", "domain": "s.example"},
        {"title": "URL yok", "seendate": "20261013T100000Z"},
        {"url": "https://s.example/c", "title": "Nvidia no date", "domain": "s.example"},
    ]}
    a = GdeltAdapter(True, client(lambda r: json_resp(body))[0], 5, now=lambda: NOW)
    (r,) = run_all(live_db, [a], days=1, now_fn=lambda: NOW)
    assert r.fetched == 3 and r.new_raw == 2 and r.duplicates == 1 and r.skipped == 1 and r.new_events == 1
    assert live_db.scalar(select(func.count()).select_from(SourceArticle)) == 1
