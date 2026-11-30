"""M7.5: M7.2 yorum kurallarının açık kalan durumları (yeni özgül kalıplar + BNPL / ay adı 'May' önleyici düzeltmeleri).
Tüm başlıklar KURGUSAL DEMO başlıklardır (gerçek haber değildir)."""
import pytest

from app.ingestion.classify import classify_source, classify_title
from app.ingestion.reclassify import reclassify
from app.models import Event

from .test_m72_commentary import _mk

NA = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("Is DEMO Acme a Screaming Buy or a Value Trap?", "commentary.hype2"),
    ("DEMO Acme Is a No-Brainer Right Now", "commentary.hype2"),
    ("DEMO Acme Is Down 30% Over the Past Month. Is This a Buying Opportunity?", "commentary.hype2"),
    ("DEMO CEO Is Back: 5 AI Stocks Poised to Soar After Acme's Reversal", "commentary.poised"),
    ("DEMO chip stocks are set to rally", "commentary.poised"),
    ("DEMO CEO Is Back: These 10 AI Stocks Are Riding Acme's Rebound", "commentary.listicle"),
    ("The 3 Best DEMO Chip Stocks for 2027", "commentary.listicle"),
    ("DEMO Acme Is Back Near $150. Here's What $1,000 Could Be Worth in 5 Years", "commentary.dollar_invested"),
    ("DEMO Coin vs Acme: $1,000 Invested 3 Years Ago, Which Is Worth More Now?", "commentary.dollar_invested"),
    ("Not Widgetco. This Is the 1 Company DEMO Acme Should Worry About Most.", "commentary.not_x_this_is"),
    ("Can DEMO Acme Stock Sustain Margins as Data Center Spending Climbs?", "commentary.stock_question"),
    ("Will DEMO Acme shares keep climbing?", "commentary.stock_question"),
    ("How tariffs may hit DEMO Acme", "commentary.why_how_speculative"),  # kip 'may' hâlâ sinyal
    ("DEMO Acme: Sell Now Before the Hype Fades", "commentary.buy_sell_now"),
])
def test_m75_patterns_positive(title, rule):
    c = classify_source(title, "DEMO Wire", NA)
    assert (c.event_type, c.kind, c.rule) == ("commentary", "document", rule)


@pytest.mark.parametrize("title", [
    "DEMO Klarna expands buy now, pay later in Europe",
    "DEMO Acme adds buy now pay later option",
    "How DEMO Acme sales rose in May",
    "How DEMO Acme Changed In May",
    "How DEMO Acme results due May 28 will land",  # 'will' sinyal değil; 'May 28' ay adı
    "How DEMO Acme did since May, 2026",
    "How DEMO Acme fared in mid-May",
    "DEMO Acme results due May 28",
    "Why Is DEMO Acme Stock Rallying Today?",  # why/how sorusu: olay açıklayan haber
    "DEMO Acme, 3 other chip stocks fall after export rule",
    "Is DEMO Acme under investigation?",  # hisse işareti yok
    "DEMO Acme shares fell; is the deal off",  # '?' ile bitmiyor
    "Will DEMO Acme buy Widgetco?",  # gerçek satın alma sorusu: 'buy' hisse işareti değil
])
def test_m75_negatives(title):
    assert classify_source(title, "DEMO Wire", NA).event_type != "commentary"


@pytest.mark.parametrize("stype", ["company_pr", "regulator", "news", "press_release_wire", None])
def test_m75_non_aggregated_sources_are_never_commentary(stype):
    for t in ("Is DEMO Acme a Screaming Buy?", "Can DEMO Acme Stock Keep Rising?", "These 5 DEMO AI Stocks Are Hot"):
        assert classify_source(t, "DEMO Wire", stype) == classify_title(t)


def test_reclassify_dry_run_writes_nothing_apply_is_idempotent(session_factory):
    t = "Is DEMO Acme a Screaming Buy or a Value Trap?"
    with session_factory() as db:
        cm = _mk(db, "cm", t, "Yahoo")
        pr = _mk(db, "pr", t, "Acme IR", "company_pr", "official_rss")
        snap = lambda e: (e.verification_status, e.verification_reason, e.event_date, e.published_at, e.title, e.companies,
                          [(s.url, s.publisher, s.source_type, s.published_at) for s in e.sources])
        before = {i: snap(db.get(Event, i)) for i in (cm, pr)}

        assert {c.event_id for c in reclassify(db) if c.after == ("commentary", "document")} == {cm}
        db.expire_all()
        assert db.get(Event, cm).kind == "event"  # kuru: yazmaz

        reclassify(db, apply=True)
        db.expire_all()
        e = db.get(Event, cm)
        assert (e.event_type, e.kind, e.importance_score) == ("commentary", "document", 0.0)
        assert e.classification_note.startswith("commentary.hype2: yorum/analiz yazısı")
        assert db.get(Event, pr).event_type != "commentary"
        assert {i: snap(db.get(Event, i)) for i in (cm, pr)} == before
        assert reclassify(db, apply=True) == []
