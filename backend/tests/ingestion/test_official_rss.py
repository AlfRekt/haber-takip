"""M3.0: resmî duyuru akışları (SEC/Federal Reserve RSS) ve Alpha Vantage ücretsiz-plan engeli. Ağ yok; XML elle yazılmıştır."""
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import Window
from app.ingestion.errors import ProviderUnavailable
from app.ingestion.official_rss import FEEDS, Feed, OfficialRssAdapter, parse_date, parse_feed
from app.ingestion.runner import run_all
from app.models import Event, RawRecord, SourceArticle

from .helpers import NOW, client, json_resp

WINDOW = Window(since=NOW - timedelta(days=30), until=NOW)


def rss(items: str, title="Press Releases") -> str:
    return (f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">'
            f"<channel><title>{title}</title><link>https://x.example</link><description>d</description>{items}</channel></rss>")


def item(title="  SEC Charges Example Corp  ", link="https://www.sec.gov/newsroom/press-releases/2026-1", guid=None,
         pub="Fri, 09 Oct 2026 10:59:00 -0400", desc="GİZLİ AÇIKLAMA METNİ saklanmamalı"):
    parts = [f"<title>{title}</title>"] if title is not None else []
    if link is not None:
        parts.append(f"<link>{link}</link>")
    parts.append(f"<description>{desc}</description><dc:creator></dc:creator>")
    if pub is not None:
        parts.append(f"<pubDate>{pub}</pubDate>")
    parts.append(f"<guid>{guid or link}</guid>" if (guid or link) else "")
    return "<item>" + "".join(parts) + "</item>"


SEC1 = item()
SEC2 = item(title="SEC Seeks Final Judgment", link="https://www.sec.gov/newsroom/press-releases/2026-2", pub="Tue, 06 Oct 2026 16:30:24 -0400")
FED1 = item(title="Federal Reserve issues FOMC statement", link="https://www.federalreserve.gov/newsevents/pressreleases/monetary20261008a.htm",
            pub="Wed, 07 Oct 2026 14:00:00 GMT")
# M10.13: an empty feed now counts as a problem, so the default fixture gives every feed one item.
FEDE1 = item(title="Federal Reserve Board announces termination of enforcement action",
             link="https://www.federalreserve.gov/newsevents/pressreleases/enforcement20260901a.htm",
             pub="Tue, 01 Sep 2026 14:00:00 GMT")


def handler_for(mapping):
    def handler(req: httpx.Request):
        body = mapping.get(str(req.url))
        if isinstance(body, int):
            return httpx.Response(body)
        if body is None:
            return httpx.Response(404)
        return httpx.Response(200, text=body, headers={"content-type": "application/rss+xml"})
    return handler


REG_FEEDS = FEEDS[:3]  # M3.0: yalnızca düzenleyici akışlar (şirket akışları test_m31_company_feeds.py)
SEC_URL, FEDM_URL, FEDE_URL = (f.url for f in REG_FEEDS)


def adapter(mapping=None, max_items=10, with_sec=True, enabled=True):
    mapping = mapping if mapping is not None else {SEC_URL: rss(SEC1 + SEC2), FEDM_URL: rss(FED1), FEDE_URL: rss(FEDE1)}
    h = handler_for(mapping)
    clients = {"generic": client(h, max_retries=0)[0]}
    if with_sec:
        clients["sec"] = client(h, max_retries=0)[0]
    return OfficialRssAdapter(enabled, clients, feeds=REG_FEEDS, max_items=max_items, now=lambda: NOW)


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


# ---------------- ayrıştırma ----------------
def test_parse_feed_rss_normalizes_whitespace_and_ignores_empty_creator():
    items = parse_feed(rss(SEC1))
    assert items == [{"title": "SEC Charges Example Corp", "link": "https://www.sec.gov/newsroom/press-releases/2026-1",
                      "guid": "https://www.sec.gov/newsroom/press-releases/2026-1", "pub_date": "Fri, 09 Oct 2026 10:59:00 -0400",
                      "date_kind": "published", "creator": None}]  # boş dc:creator → None


def test_parse_feed_supports_atom_entries():
    atom = ('<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom başlık</title>'
            '<link href="https://x.example/a"/><id>urn:1</id><updated>2026-10-07T14:00:00Z</updated></entry></feed>')
    (i,) = parse_feed(atom)
    assert (i["title"], i["link"], i["guid"], i["pub_date"]) == ("Atom başlık", "https://x.example/a", "urn:1", "2026-10-07T14:00:00Z")
    assert i["date_kind"] == "updated"  # yalnızca güncelleme zamanı: yayın tarihi DEĞİL
    assert parse_date(i["pub_date"]) == datetime(2026, 10, 7, 14, 0)


def test_parse_date_converts_offsets_to_naive_utc_and_rejects_garbage():
    assert parse_date("Fri, 09 Oct 2026 10:59:00 -0400") == datetime(2026, 10, 9, 14, 59)
    assert parse_date("Wed, 07 Oct 2026 14:00:00 GMT") == datetime(2026, 10, 7, 14, 0)
    assert parse_date("bozuk tarih") is None and parse_date(None) is None and parse_date("") is None


@pytest.mark.parametrize("bad", [
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY x "y">]><rss><channel><item><title>&x;</title></item></channel></rss>',
    "<rss><channel><item><title>kapanmamış",
    "<html>rate limited</html",
])
def test_parse_feed_rejects_malicious_or_broken_xml_with_clean_error(bad):
    from app.ingestion.errors import ProviderError
    with pytest.raises(ProviderError):
        parse_feed(bad)


# ---------------- adaptör ----------------
def test_disabled_by_default_flag_and_hint():
    a = OfficialRssAdapter(False, {}, feeds=REG_FEEDS)
    assert not a.is_configured() and "OFFICIAL_RSS_ENABLED" in a.config_hint


def test_fetch_normalizes_real_dates_url_publisher_and_does_not_store_description():
    a = adapter()
    raws = a.fetch(WINDOW)
    assert len(raws) == 3 and all("GİZLİ" not in str(r.payload) for r in raws)
    c = {r.payload["feed"]: a.normalize(r) for r in raws if r.payload["feed"] != "sec_press"}["fed_monetary"]
    assert c.published_at == datetime(2026, 10, 7, 14, 0) and c.published_at_estimated is False
    assert c.url.startswith("https://www.federalreserve.gov/") and c.publisher.startswith("Board of Governors")
    assert (c.source_type, c.category, c.event_type, c.kind, c.provider) == ("regulator", "macro", "macro_policy", "event", "official_rss")
    assert c.external_id.startswith("fed_monetary:") and c.claim is None and c.summary is None
    sec = [a.normalize(r) for r in raws if r.payload["feed"] == "sec_press"]
    assert {s.title for s in sec} == {"SEC Charges Example Corp", "SEC Seeks Final Judgment"}  # boşluklar temizlendi
    assert sec[0].published_at == datetime(2026, 10, 9, 14, 59) and sec[0].category == "regulation"


def test_missing_pubdate_is_not_invented_and_is_flagged_estimated():
    a = adapter({SEC_URL: rss(item(pub=None)), FEDM_URL: rss(""), FEDE_URL: rss("")})
    (raw,) = a.fetch(WINDOW)
    c = a.normalize(raw)
    assert c.published_at_estimated is True and c.published_at == NOW  # saklama değeri; yayın tarihi olarak sunulmaz


def test_missing_url_or_title_or_bad_scheme_is_skipped_with_reason():
    a = adapter({SEC_URL: rss(item(link=None, guid="g1") + item(title=None, link="https://a.example/1") +
                              item(link="javascript:alert(1)", guid="g3")), FEDM_URL: rss(""), FEDE_URL: rss("")})
    raws = a.fetch(WINDOW)
    assert len(raws) == 3
    assert [a.normalize(r) for r in raws] == [None, None, None]
    assert sorted(a.skip_reasons.values()) == ["başlık yok", "geçerli URL yok", "geçerli URL yok"]


def test_items_without_any_identity_are_dropped():
    a = adapter({SEC_URL: rss("<item><title>x</title></item>"), FEDM_URL: rss(""), FEDE_URL: rss("")})
    assert a.fetch(WINDOW) == []


def test_max_items_limits_newest_first_regardless_of_feed_order():
    items = "".join(item(title=f"T{d}", link=f"https://s.example/{d}", pub=f"Mon, {d:02d} Oct 2026 10:00:00 GMT") for d in (1, 5, 3, 7, 2))
    a = adapter({SEC_URL: rss(items), FEDM_URL: rss(""), FEDE_URL: rss("")}, max_items=2)
    got = [r.payload["title"] for r in a.fetch(Window(NOW - timedelta(days=90), NOW))]
    assert got == ["T7", "T5"]


def test_window_drops_old_items():
    old = item(title="Eski", link="https://s.example/old", pub="Mon, 01 Jun 2026 10:00:00 GMT")
    a = adapter({SEC_URL: rss(old + SEC1), FEDM_URL: rss(""), FEDE_URL: rss("")})
    assert [r.payload["title"] for r in a.fetch(WINDOW)] == ["SEC Charges Example Corp"]


def test_single_watchlist_company_in_title_is_linked_but_ambiguous_or_none_is_not():
    one = adapter({SEC_URL: rss(item(title="SEC charges NVIDIA executive", link="https://s.example/1") +
                                item(title="Microsoft and Nvidia probe", link="https://s.example/2") +
                                item(title="Random release", link="https://s.example/3")), FEDM_URL: rss(""), FEDE_URL: rss("")})
    out = {r.payload["link"]: one.normalize(r) for r in one.fetch(WINDOW)}
    assert out["https://s.example/1"].companies == ("NVIDIA Corp.",)
    assert out["https://s.example/2"].companies == () and out["https://s.example/3"].companies == ()  # yanlış şirkete bağlanmadı


def test_sec_feed_without_identifying_user_agent_is_a_failure_for_that_feed_only():
    a = adapter(with_sec=False)
    raws = a.fetch(WINDOW)
    assert a.failed == 1 and a.attempted == 3 and "SEC_USER_AGENT" in a.warnings[0]
    assert {r.payload["feed"] for r in raws} == {"fed_monetary"}


def test_http_errors_and_garbage_do_not_stop_other_feeds():
    a = adapter({SEC_URL: 500, FEDM_URL: "<html>blocked</html", FEDE_URL: rss(item(title="Enf", link="https://f.example/e"))})
    raws = a.fetch(WINDOW)
    assert [r.payload["feed"] for r in raws] == ["fed_enforcement"] and a.failed == 2


# ---------------- koşucu / uygulama entegrasyonu ----------------
def test_runner_stores_raw_normalizes_and_groups_without_marking_news_verified(live_db):
    (r,) = run_all(live_db, [adapter()], days=30, now_fn=lambda: NOW)
    assert r.status == "ok" and r.fetched == 3 and r.new_raw == 3 and r.new_events == 3
    assert live_db.scalar(select(func.count()).select_from(RawRecord)) == 3
    src = live_db.scalars(select(SourceArticle).order_by(SourceArticle.id)).first()
    assert src.provider == "official_rss" and src.source_type == "regulator" and src.published_at_estimated is False
    assert src.ingested_at is not None and src.published_at != src.ingested_at  # yayın ve alınma zamanı ayrı alanlar
    for e in live_db.scalars(select(Event)):
        assert not e.is_demo and e.kind == "event" and e.event_type in {"legal_regulatory", "macro_policy"} and e.classification_note
        assert e.verification_status == "confirmed_by_primary_source"  # yalnızca "resmî belge mevcut"; editoryal doğrulama DEĞİL


def test_rerun_is_idempotent_and_same_url_in_two_feeds_is_one_record(live_db):
    shared = item(title="Ortak duyuru", link="https://www.federalreserve.gov/x/shared.htm")
    mapping = {SEC_URL: rss(SEC1), FEDM_URL: rss(shared), FEDE_URL: rss(shared)}
    (r1,) = run_all(live_db, [adapter(mapping)], days=30, now_fn=lambda: NOW, force=True)
    assert r1.new_events == 2 and r1.duplicates == 1  # aynı URL ikinci akışta tekrar sayıldı
    before = [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)]
    (r2,) = run_all(live_db, [adapter(mapping)], days=30, now_fn=lambda: NOW, force=True)
    assert r2.new_raw == 0 and r2.new_events == 0
    assert [live_db.scalar(select(func.count()).select_from(m)) for m in (Event, SourceArticle, RawRecord)] == before


def test_similar_titles_never_merge_events(live_db):
    two = item(title="SEC charges firm over fraud", link="https://s.example/a") + item(title="SEC charges firm over fraud", link="https://s.example/b")
    (r,) = run_all(live_db, [adapter({SEC_URL: rss(two), FEDM_URL: rss(""), FEDE_URL: rss("")})], days=30, now_fn=lambda: NOW)
    assert r.new_events == 2 and r.attached == 0  # aynı başlık bile birleştirme gerekçesi değil


def test_partial_status_when_one_feed_fails_and_data_is_kept(live_db):
    (r,) = run_all(live_db, [adapter({SEC_URL: 500, FEDM_URL: rss(FED1), FEDE_URL: rss("")})], days=30, now_fn=lambda: NOW)
    assert r.status == "partial" and r.new_events == 1 and "sec_press" in r.message


def test_api_lists_regulator_announcements_as_events_with_real_publication_date(live_db, api):
    run_all(live_db, [adapter()], days=30, now_fn=lambda: NOW)
    ev = api.get("/api/events?demo=false").json()
    assert len(ev) == 3 and {e["kind"] for e in ev} == {"event"}
    fed = next(e for e in ev if "FOMC" in e["title"])
    assert fed["published_at"] == "2026-10-07T14:00:00" and fed["category"] == "macro" and fed["verification_status"] == "confirmed_by_primary_source"
    d = api.get(f"/api/events/{fed['id']}").json()
    s = d["sources"][0]
    assert s["source_type"] == "regulator" and s["published_at"] == "2026-10-07T14:00:00"
    assert s["ingested_at"] and s["ingested_at"] != s["published_at"] and s["published_at_estimated"] is False
    assert d["verification_scope"] == "document" and s["url"].startswith("https://www.federalreserve.gov/")


# ---------------- Alpha Vantage: ücretsiz anahtar engeli (gerçek yanıt metniyle) ----------------
REAL_PREMIUM_MSG = ("Thank you for using Alpha Vantage! This is a premium endpoint. You may subscribe to any of the premium plans at "
                    "https://www.alphavantage.co/premium/ to instantly unlock all premium endpoints")


def test_alpha_vantage_real_free_key_premium_response_maps_to_unavailable_and_is_not_retried():
    calls = []

    def h(req):
        calls.append(1)
        return json_resp({"Information": REAL_PREMIUM_MSG})

    http, _ = client(h, secrets=("AVKEY",), max_retries=0)
    a = AlphaVantageAdapter("AVKEY", ["NVDA", "XOM"], http, max_requests=2, now=lambda: NOW)
    with pytest.raises(ProviderUnavailable) as e:
        a.fetch(WINDOW)
    assert len(calls) == 1 and "AVKEY" not in str(e.value)  # engelden sonra ikinci ticker için istek atılmadı


def test_alpha_vantage_requires_explicit_enable_flag_to_avoid_wasting_quota():
    http, _ = client(lambda r: json_resp({}), secrets=("K",))
    assert AlphaVantageAdapter("K", ["NVDA"], http, enabled=False).is_configured() is False
    assert AlphaVantageAdapter("K", ["NVDA"], http, enabled=True).is_configured() is True
    assert AlphaVantageAdapter(None, ["NVDA"], http, enabled=True).is_configured() is False


def test_alpha_vantage_runner_reports_unavailable_and_never_creates_events(live_db):
    http, _ = client(lambda r: json_resp({"Information": REAL_PREMIUM_MSG}), secrets=("K",), max_retries=0)
    (r,) = run_all(live_db, [AlphaVantageAdapter("K", ["NVDA"], http, now=lambda: NOW)], days=7, now_fn=lambda: NOW)
    assert r.status == "unavailable" and r.new_events == 0 and live_db.scalar(select(func.count()).select_from(Event)) == 0
