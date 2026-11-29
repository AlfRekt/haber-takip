"""M7.2: yorum/analiz yazıları `commentary` belgesi olur (yalnız news_aggregated; iki-sinyal ilkesi).
Tüm başlıklar KURGUSAL DEMO başlıklardır (gerçek haber değildir)."""
from datetime import datetime

import pytest

from app.ingestion.classify import TOPIC_LABELS, classify_source, classify_title, topic_for
from app.ingestion.reclassify import reclassify
from app.models import Event, SourceArticle

T = datetime(2026, 11, 20, 12, 0)
NA = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("DEMO Should You Buy Acme Stock Before Its CEO Testifies?", "commentary.should_you"),
    ("DEMO Should investors watch Acme this week", "commentary.should_you"),
    ("What Acme Investors Should Watch During the Senate Hearing (DEMO)", "commentary.what_investors"),
    ("DEMO Is Acme Stock a Buy Right Now?", "commentary.is_it_a_buy"),
    ("DEMO 3 AI Stocks to Buy in December", "commentary.stocks_to"),
    ("DEMO Acme: Sell Before the Hype Fades", "commentary.buy_sell_now"),
    ("Prediction: DEMO Acme Will Double by 2030", "commentary.prediction"),
    ("DEMO Acme shares slipped. Here's why", "commentary.heres_why"),
    ("Here's Why I'm Buying DEMO Acme Stock Now", "commentary.heres_why"),
    ("DEMO 5 Reasons to Own Acme", "commentary.n_reasons"),
    ("DEMO This Unstoppable Chip Stock Keeps Rising", "commentary.hype"),
    ("DEMO A Millionaire-Maker Stock in Plain Sight", "commentary.hype"),
    ("DEMO Better AI Stock to Buy: Acme or Widgetco?", "commentary.stocks_to"),  # 'better/best … stock to buy' de bu kuralla
    ("How DEMO Acme's CEO return could deepen rift over chip curbs", "commentary.why_how_speculative"),
    ("DEMO Backlogs: Why Acme's Risk Differs From Widgetco's", "commentary.why_how_speculative"),
    ("Why DEMO Acme vs. Widgetco is the real fight", "commentary.why_how_speculative"),
])
def test_commentary_patterns_positive(title, rule):
    c = classify_source(title, "DEMO Wire", NA)
    assert (c.event_type, c.kind, c.rule) == ("commentary", "document", rule)
    assert TOPIC_LABELS[topic_for("commentary")] == "Yorum ve analiz yazısı"


@pytest.mark.parametrize("title", [
    "Why DEMO Acme shares fell today",  # why tek başına: olay açıklayan haber
    "How DEMO Acme's new chip works",
    "DEMO Acme reports third quarter results",
    "DEMO Acme to acquire Widgetco, here is the deal",
    "DEMO Acme stock drop is a sell-off in chips",  # 'a sell-off' tavsiye değil
    "Trump backs DEMO Acme's comeback. Here's why",  # here's why tek başına: hisse/tavsiye sinyali yok
])
def test_why_how_alone_or_plain_news_is_not_commentary(title):
    assert classify_source(title, "DEMO Wire", NA).rule != "commentary.why_how_speculative"
    assert classify_source(title, "DEMO Wire", NA).event_type != "commentary"


def test_publisher_signal_seekingalpha_only():
    t = "DEMO Acme: The CapEx Is Turning Into Cash"
    c = classify_source(t, "SeekingAlpha", NA)
    assert (c.event_type, c.kind, c.rule) == ("commentary", "document", "commentary.publisher")
    assert "yayıncı görüş platformu: SeekingAlpha" in c.note
    assert classify_source(t, "Yahoo", NA) == classify_title(t)  # Yahoo yeniden yayımlayıcı: sinyal değil


@pytest.mark.parametrize("stype", ["company_pr", "regulator", "news", "press_release_wire", None])
def test_non_aggregated_sources_are_never_commentary(stype):
    for t in ("DEMO Should You Buy Acme Stock Now?", "How DEMO Acme could change the market"):
        assert classify_source(t, "SeekingAlpha", stype) == classify_title(t)


def test_commentary_precedes_content_rules():
    t = "DEMO Should You Buy Acme Stock Before CEO Testifies Before Senate?"
    assert classify_title(t).event_type == "legal_regulatory"
    assert classify_source(t, "Yahoo", NA).rule == "commentary.should_you"


def _mk(db, slug, title, publisher, source_type="news_aggregated", provider="finnhub"):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="", event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="",
              score_inputs={"financial_magnitude": 0.7}, importance_score=54.5, score_factors=[], is_demo=False, kind="event",
              verification_status="single_source", verification_reason="DEMO gerekçe")
    e.sources.append(SourceArticle(url=f"https://example.test/{slug}", title=title, publisher=publisher, published_at=T,
                                   ingested_at=T, source_type=source_type, provider=provider, is_demo=False))
    db.add(e)
    db.commit()
    return e.id


def test_reclassify_dry_run_writes_nothing_apply_is_idempotent(session_factory):
    with session_factory() as db:
        sa = _mk(db, "sa", "DEMO Acme: Cash Flow Story", "SeekingAlpha")
        sy = _mk(db, "sy", "DEMO Should You Buy Acme Stock Now?", "Yahoo")
        pr = _mk(db, "pr", "DEMO Should You Buy Acme Stock Now?", "Acme IR", "company_pr", "official_rss")
        snap = lambda e: (e.verification_status, e.verification_reason, e.event_date, e.published_at, e.title, e.companies,
                          [(s.url, s.publisher, s.source_type, s.published_at) for s in e.sources])
        before = {i: snap(db.get(Event, i)) for i in (sa, sy, pr)}

        assert {c.event_id for c in reclassify(db) if c.after == ("commentary", "document")} == {sa, sy}
        db.expire_all()
        assert db.get(Event, sa).kind == "event" and db.get(Event, sa).importance_score == 54.5  # kuru: yazmaz

        reclassify(db, apply=True)
        db.expire_all()
        for i in (sa, sy):
            e = db.get(Event, i)
            assert (e.event_type, e.kind, e.importance_score) == ("commentary", "document", 0.0)
        assert db.get(Event, pr).event_type != "commentary"
        assert db.get(Event, sa).classification_note.startswith("commentary.publisher: yayıncı görüş platformu: SeekingAlpha")
        assert {i: snap(db.get(Event, i)) for i in (sa, sy, pr)} == before
        assert reclassify(db, apply=True) == []


def test_mixed_source_events_are_not_commentary(session_factory):
    with session_factory() as db:
        i = _mk(db, "mix", "DEMO Should You Buy Acme Stock Now?", "Yahoo")
        e = db.get(Event, i)
        e.sources.append(SourceArticle(url="https://ir.example.test/x", title="DEMO Acme news", publisher="Acme IR", published_at=T,
                                       ingested_at=T, source_type="company_pr", provider="official_rss", is_demo=False))
        db.commit()
        assert all(c.after[0] != "commentary" for c in reclassify(db))
