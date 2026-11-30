"""M7.4: haftalık özet/derleme yazıları `roundup` belgesi olur (yalnız news_aggregated; yalnız özgül başlık kalıpları).
Tüm başlıklar KURGUSAL DEMO başlıklardır (gerçek haber değildir)."""
import pytest

from app.ingestion.classify import TOPIC_LABELS, classify_source, classify_title, straighten_quotes, topic_for
from app.ingestion.reclassify import reclassify
from app.models import Event

from .test_m72_commentary import _mk

NA = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("DEMO Tech This Week: Acme CEO returns, Widgetco's $44 bn mega-deal", "roundup.this_week_prefix"),
    ("This Week: DEMO Acme and Widgetco headline a busy market", "roundup.this_week_prefix"),
    ("Crypto Markets This Week: DEMO token rally", "roundup.this_week_prefix"),
    ("This Week in Explainers: DEMO chips, tariffs and rates", "roundup.this_week_prefix"),
    ("DEMO Acme earnings, Fed minutes: What to watch this week", "roundup.what_to_watch"),
    ("DEMO markets: what to watch next week", "roundup.what_to_watch"),
    ("DEMO Week Ahead: Acme earnings and jobs data", "roundup.week_review"),
    ("DEMO Tech Week in Review", "roundup.week_review"),
    ("The Week That Was in DEMO chips", "roundup.week_review"),
    ("DEMO AI stocks: Mag 7 Voices This Week", "roundup.voices_this_week"),
    ("DEMO Weekly Recap: Acme, Widgetco and more", "roundup.periodic_digest"),
    ("DEMO weekly round-up of chip news", "roundup.periodic_digest"),
    ("DEMO Morning Brief: Acme shares jump", "roundup.periodic_digest"),
    ("DEMO Daily Wrap - stocks close higher", "roundup.periodic_digest"),
    ("Roundup: DEMO Acme, Widgetco news", "roundup.label"),
    ("DEMO Chip Digest: Acme to acquire Widgetco", "roundup.label"),
    ("DEMO Earnings Recap: Acme beats, Widgetco misses", "roundup.label"),
])
def test_roundup_patterns_positive(title, rule):
    c = classify_source(title, "DEMO Wire", NA)
    assert (c.event_type, c.kind, c.rule) == ("roundup", "document", rule)
    assert TOPIC_LABELS[topic_for("roundup")] == "Haftalık özet / derleme yazısı"


@pytest.mark.parametrize("title", [
    "DEMO F1 Grand Prix streams live on Acme TV this weekend",
    "DEMO Acme shares fell this week",
    "DEMO Acme to report earnings this week",
    "DEMO Acme recaps its product lineup",
    "DEMO Acme stock jumps after weekly sales data",
    "DEMO Acme brief filed in court against Widgetco",
])
def test_roundup_negatives(title):
    assert classify_source(title, "DEMO Wire", NA).event_type != "roundup"


def test_curly_quotes_are_straightened_for_matching():
    t = "DEMO Acme slipped. Here’s why I’m buying the stock"
    assert straighten_quotes(t) == "DEMO Acme slipped. Here's why I'm buying the stock"
    c = classify_source(t, "DEMO Wire", NA)
    assert (c.event_type, c.rule) == ("commentary", "commentary.heres_why")


@pytest.mark.parametrize("stype", ["company_pr", "regulator", "news", "press_release_wire", None])
def test_non_aggregated_sources_are_never_roundup(stype):
    t = "DEMO Tech This Week: Acme to acquire Widgetco"
    assert classify_source(t, "DEMO Wire", stype) == classify_title(t)


def test_roundup_precedes_content_and_commentary_rules():
    t = "DEMO Tech This Week: Acme to acquire Widgetco for $44 billion"
    assert classify_title(t).event_type == "m_and_a"
    assert classify_source(t, "SeekingAlpha", NA).rule == "roundup.this_week_prefix"
    assert classify_source("DEMO Week Ahead: Should You Buy Acme Stock?", "DEMO Wire", NA).event_type == "roundup"


def test_reclassify_dry_run_writes_nothing_apply_is_idempotent(session_factory):
    t = "DEMO Tech This Week: Acme CEO returns, Widgetco’s $44 bn mega-deal"  # kıvrık tırnak saklı başlıkta kalır
    with session_factory() as db:
        ru = _mk(db, "ru", t, "Yahoo")
        pr = _mk(db, "pr", t, "Acme IR", "company_pr", "official_rss")
        snap = lambda e: (e.verification_status, e.verification_reason, e.event_date, e.published_at, e.title, e.companies,
                          [(s.url, s.publisher, s.source_type, s.published_at) for s in e.sources])
        before = {i: snap(db.get(Event, i)) for i in (ru, pr)}

        assert {c.event_id for c in reclassify(db) if c.after == ("roundup", "document")} == {ru}
        db.expire_all()
        assert db.get(Event, ru).kind == "event" and db.get(Event, ru).importance_score == 54.5  # kuru: yazmaz

        reclassify(db, apply=True)
        db.expire_all()
        e = db.get(Event, ru)
        assert (e.event_type, e.kind, e.importance_score) == ("roundup", "document", 0.0)
        assert e.classification_note.startswith("roundup.this_week_prefix: haftalık özet/derleme yazısı")
        assert db.get(Event, pr).event_type != "roundup"
        assert {i: snap(db.get(Event, i)) for i in (ru, pr)} == before
        assert reclassify(db, apply=True) == []
