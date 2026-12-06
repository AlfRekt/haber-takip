"""M10.29: NPR bölüm RSS akışları. Ağsız; akışlar elle yazılmış taklit yanıtlardır (biçim: 2026-12-06 canlı örneği)."""
from datetime import timedelta

import httpx
import pytest

from app.analysis.permissions import PERMISSIONS, validate_registry
from app.ingestion.base import Window
from app.ingestion.classify import classify_source
from app.ingestion.npr_rss import FEEDS, NprFeed, NprRssAdapter, build, wire_origin_for
from app.ingestion.reclassify import reclassify
from app.ingestion.schedule import SCHEDULE
from app.models import Event, SourceArticle

from .helpers import NOW, client

BIZ, TECH = NprFeed("npr_business", "https://feeds.npr.org/1006/rss.xml", "macro"), NprFeed("npr_technology", "https://feeds.npr.org/1019/rss.xml", "us_tech")


def item(title, guid, pub="Sun, 11 Oct 2026 05:00:00 -0500", creator="Rafael Nam", link=None):
    link = link or guid
    pub_xml = f"<pubDate>{pub}</pubDate>" if pub else ""
    return (f"<item><title>{title}</title><description>GİZLİ ÖZET {guid}</description>{pub_xml}<link>{link}</link>"
            f"<guid>{guid}</guid><content:encoded><![CDATA[<p>TAM METİN {guid}</p>]]></content:encoded>"
            f"<dc:creator>{creator}</dc:creator></item>")


def rss(*items):
    return ('<?xml version="1.0" encoding="UTF-8"?><rss xmlns:content="http://purl.org/rss/1.0/modules/content/" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" version="2.0"><channel><title>NPR Topics</title>' + "".join(items) + "</channel></rss>")


U = "https://www.npr.org/2026/10/11/nx-s1-{}/story"


def adapter(routes, feeds=(BIZ, TECH), **kw):
    def handler(req):
        body = routes.get(str(req.url))
        return httpx.Response(body, text="") if isinstance(body, int) else httpx.Response(200, text=body or "")
    http, _ = client(handler, max_retries=0)
    return NprRssAdapter(True, http, feeds=list(feeds), now=lambda: NOW, **kw)


def run(a):
    raws = a.fetch(Window(NOW - timedelta(days=7), NOW))
    return raws, {r.provider_id: a.normalize(r) for r in raws}


def test_feed_registry_is_the_verified_list_and_source_is_registered():
    assert [f.url for f in FEEDS] == [f"https://feeds.npr.org/{n}/rss.xml" for n in (1006, 1019, 1017, 1131)]  # World (1004) yok
    assert "npr" in SCHEDULE and validate_registry() == []
    assert PERMISSIONS["npr"].external_ai == "prohibited" and PERMISSIONS["npr"].local_ok


def test_only_allowed_fields_are_stored_and_duplicates_across_feeds_collapse():
    shared = item("Microsoft lays off 2,000 workers", U.format(1))
    a = adapter({BIZ.url: rss(shared, item("How a famous investor got rich", U.format(2))), TECH.url: rss(shared)})
    raws, cands = run(a)
    assert [r.provider_id for r in raws] == [U.format(1), U.format(2)]  # ortak haber tek ham kayıt
    for r in raws:
        assert set(r.payload) == {"feed", "title", "link", "guid", "pub_date", "creator"}
        assert "GİZLİ ÖZET" not in str(r.payload) and "TAM METİN" not in str(r.payload)
    assert [u["status"] for u in a.unit_results] == ["ok", "ok"]


def test_watchlist_company_story_becomes_original_news_event():
    a = adapter({BIZ.url: rss(item("Microsoft lays off 2,000 workers", U.format(1))), TECH.url: rss()}, feeds=(BIZ,))
    _, cands = run(a)
    c = cands[U.format(1)]
    assert (c.source_type, c.publisher, c.provider, c.kind) == ("news", "NPR", "npr", "event")
    assert c.companies == ("Microsoft Corp.",) and c.category == "us_tech" and c.event_type == "restructuring"
    assert c.wire_origin is None and not c.published_at_estimated
    assert c.published_at.isoformat() == "2026-10-11T10:00:00"  # -0500 → UTC


def test_classified_story_without_company_uses_feed_category():
    a = adapter({TECH.url: rss(item("New export curbs hit AI chip shipments to China", U.format(3)))}, feeds=(TECH,))
    _, cands = run(a)
    c = cands[U.format(3)]
    assert c is not None and c.event_type == "export_control" and c.companies == () and c.category == "us_tech"


def test_non_market_and_invalid_items_are_skipped_with_reasons():
    a = adapter({BIZ.url: rss(
        item("How a famous investor got rich", U.format(2)),
        item("Microsoft lays off 2,000 workers", U.format(4), link="https://example.com/copy"),
        item("Microsoft lays off 3,000 workers", U.format(5), pub=""),
    )}, feeds=(BIZ,))
    raws, cands = run(a)
    assert all(v is None for v in cands.values())
    reasons = a.skip_reasons
    assert "piyasa ilgisi belirsiz" in reasons[U.format(2)]
    assert "npr.org" in reasons[U.format(4)]
    assert "uydurulmadı" in reasons[U.format(5)]


def test_associated_press_story_is_marked_as_wire_copy():
    assert wire_origin_for("The Associated Press") == "AP" and wire_origin_for("AP") == "AP"
    assert wire_origin_for("Rafael Nam") is None and wire_origin_for(None) is None
    a = adapter({BIZ.url: rss(item("Microsoft lays off 2,000 workers", U.format(1), creator="The Associated Press"))}, feeds=(BIZ,))
    _, cands = run(a)
    assert cands[U.format(1)].wire_origin == "AP"


def test_one_failing_feed_does_not_stop_others_and_empty_feed_is_a_problem():
    a = adapter({BIZ.url: 503, TECH.url: rss()})
    raws, _ = run(a)
    assert raws == [] and a.failed == 2
    assert [(u["key"], u["status"]) for u in a.unit_results] == [("npr_business", "error"), ("npr_technology", "empty")]


def test_disabled_by_default_and_feed_selection():
    class S:
        npr_enabled = False
        npr_feed_keys = "npr_energy"
        npr_max_items = 99
    off = build(S(), lambda **kw: object())
    assert not off.is_configured() and off.http is None and [f.key for f in off.feeds] == ["npr_energy"] and off.max_items == 25


# --- canlı çalıştırma bulguları (2026-12-06): "recall" yanlış pozitifi ve Kongre ifadesi türü ---

@pytest.mark.parametrize("title, expected", [
    ("DEMO Acme CEO said 'I do not recall' 138 times when questioned", ""),  # hatırlama, geri çağırma değil
    ("DEMO Acme CEO said he could not recall the meeting", ""),
    ("DEMO Acme CEO: I don’t recall", ""),
    ("DEMO Acme recalls 2 million vehicles", "restructuring"),  # gerçek ürün geri çağırma korunur
    ("DEMO Acme issues recall of chargers", "restructuring"),
])
def test_recall_means_product_recall_only(title, expected):
    assert classify_source(title, "DEMO", "news").event_type == expected


@pytest.mark.parametrize("title, expected", [
    ("DEMO Acme CEO testifies to Senate committee", "legal_regulatory"),
    ("What we learned from DEMO Acme CEO's Senate testimony", "legal_regulatory"),
    ("DEMO Acme CEO to face questioning from DC lawmakers", "legal_regulatory"),
    ("DEMO Acme CEO faces congressional grilling on China", "legal_regulatory"),
    ("DEMO Acme CEO hearing aid launch", ""),  # Kongre sözcüğü yok
    ("DEMO Senate passes budget bill", ""),  # ifade/sorgu sözcüğü yok
])
def test_congressional_scrutiny_is_legal_regulatory(title, expected):
    assert classify_source(title, "DEMO", "news").event_type == expected


def _ev(db, slug, title, provider, event_type, score_inputs, importance):
    T = NOW
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type=event_type, event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="",
              score_inputs=score_inputs, importance_score=importance, score_factors=[], is_demo=False, kind="event",
              verification_status="single_source", verification_reason="DEMO gerekçe")
    e.sources.append(SourceArticle(url=f"https://example.test/{slug}", title=title, publisher="DEMO", published_at=T, ingested_at=T,
                                   source_type="news", provider=provider, is_demo=False))
    db.add(e)
    db.commit()
    return e.id


def test_type_changes_only_skips_score_only_drift_and_covers_npr(session_factory):
    with session_factory() as db:
        npr = _ev(db, "npr", "DEMO Acme CEO said 'I do not recall' when questioned by the House", "npr", "restructuring", {}, 33.5)
        # Kendi puanı (ör. M10.24 duyuru türü puanı) olan, türü DEĞİŞMEYEN olay: yalnız puan farkı → dokunulmaz
        kept = _ev(db, "kept", "DEMO SEC charges Acme with fraud", "official_rss", "legal_regulatory", {"financial_magnitude": 0.1}, 23.0)
        assert {c.event_id for c in reclassify(db)} == {npr, kept}  # genel kip ikisini de değiştirirdi
        changes = reclassify(db, apply=True, type_changes_only=True)
        assert [c.event_id for c in changes] == [npr]
        db.expire_all()
        assert db.get(Event, npr).event_type == "legal_regulatory"
        assert (db.get(Event, kept).importance_score, db.get(Event, kept).score_inputs) == (23.0, {"financial_magnitude": 0.1})
        assert reclassify(db, apply=True, type_changes_only=True) == []
