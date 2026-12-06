"""M10.24: resmî düzenleyici duyurularının türüne göre önem girdileri. Ağsız; başlıklar gerçek akışlardan (2026-12-05)."""
from datetime import datetime

import pytest

from app.ingestion.regulator_kind import apply_kind, note_for, regulator_kind
from app.models import Event, SourceArticle
from app.scoring import score
from app.tools import rescore_regulator

CASES = [
    ("Federal Reserve Board announces termination of enforcement action with SNB Bancshares and Bank of Eufaula", "enforcement_terminated"),
    ("Federal Reserve Board issues enforcement action with former employee of Sandy Spring Bank", "enforcement_individual"),
    ("Minutes of the Federal Open Market Committee, September 15-16, 2026", "minutes"),
    ("Minutes of the Board's discount rate meetings on October 19 and October 28, 2026", "minutes"),
    ("Federal Reserve issues FOMC statement", "monetary_decision"),
    ("Federal Reserve Board and Federal Open Market Committee release economic projections from the September 15-16 FOMC meeting", "monetary_decision"),
    ("Federal Reserve Board announces enforcement action against American Express Company", "enforcement"),
    ("SEC Charges Freedom Holding Corp. and CEO Timur Turlov with Fraud", "enforcement"),
    ("SEC: Eight Entities Used Fake Crypto Asset Trading Platforms to Steal More Than $37 Million From U.S. Investors", "enforcement"),
    ("SEC Proposes Executive and Director Compensation Disclosure Reforms", "rulemaking"),
    ("SEC Issues Proposal to Restructure the Consolidated Audit Trail", "rulemaking"),
    ("SEC Publishes Guidance Regarding Proxy Voting Responsibilities for Investment Advisers", "guidance_or_event"),
    ("SEC Coordinates with Global Financial Regulators to Raise Fraud Awareness During World Investor Week", "guidance_or_event"),
    ("SEC Investor Advisory Committee to Host Dec. 3 Virtual Meeting", "guidance_or_event"),
    ("SEC Seeks Final Judgment Against Former Western Asset Co-CIO Ken Leech", "enforcement_individual"),  # M10.24b, #13
    ("SEC Charges Acme Corp. and Its Former CEO with Fraud", "enforcement"),  # şirket de suçlanıyor
    ("SEC Charges Acme Corp. and Former CFO John Doe", "enforcement"),
    ("SEC Charges Former Acme Portfolio Manager With Cherry-Picking", "enforcement_individual"),
]


@pytest.mark.parametrize("title,key", CASES)
def test_kind_from_real_titles(title, key):
    assert regulator_kind(title).key == key


def test_unknown_title_changes_nothing():
    assert regulator_kind("Federal Reserve Board names new website") is None
    base = {"financial_magnitude": 0.2, "entity_importance": 0.3, "regulatory_impact": 0.5, "market_spread": 0.3, "novelty": 0.5}
    assert apply_kind(base, None) == base and note_for(None) == ""


def test_kind_keeps_amount_and_entity_and_orders_scores():
    base = {"financial_magnitude": 0.5, "entity_importance": 0.7, "regulatory_impact": 0.5, "market_spread": 0.3, "novelty": 0.5}
    s = {k: score(apply_kind(base, regulator_kind(t)))[0] for t, k in CASES}
    out = apply_kind(base, regulator_kind(CASES[0][0]))
    assert out["financial_magnitude"] == 0.5 and out["entity_importance"] == 0.7
    assert s["monetary_decision"] > s["enforcement"] > s["minutes"] > s["enforcement_individual"] > s["enforcement_terminated"]
    assert s["enforcement"] > s["guidance_or_event"] and s["rulemaking"] > s["guidance_or_event"]


T = datetime(2026, 11, 1, 12, 0)


def _ev(db, slug, title, provider="official_rss", stype="regulator", note=None):
    inputs = {"financial_magnitude": 0.2, "entity_importance": 0.3, "regulatory_impact": 0.5, "market_spread": 0.3, "novelty": 0.5}
    e = Event(slug=slug, title=title, summary=title, category="regulation", event_type="legal_regulatory", event_date=T, published_at=T,
              companies=[], sectors=[], countries=["ABD"], why_it_matters="", market_impact="", kind="event",
              verification_status="confirmed_by_primary_source", score_inputs=inputs, importance_score=score(inputs)[0],
              classification_note=note)
    e.sources.append(SourceArticle(url=f"https://x.example/{slug}", title=title, publisher="Fed", published_at=T, ingested_at=T,
                                   source_type=stype, provider=provider))
    db.add(e)
    db.commit()
    return e


def test_rescore_plan_is_idempotent_and_skips_non_regulator_events(session_factory):
    with session_factory() as db:
        term = _ev(db, "t", "Federal Reserve Board announces termination of enforcement action with Bank X", note="konu notu")
        news = _ev(db, "n", "Federal Reserve Board announces termination of enforcement action with Bank Y", provider="gnews", stype="news_aggregated")
        changes = rescore_regulator.plan(db)
        assert [c.event.id for c in changes] == [term.id]
        c = changes[0]
        assert c.new_score < c.old_score and c.new_note.startswith("konu notu Duyuru türü: Yaptırımın sona erdirilmesi")
        for c in changes:  # --apply ile aynı yazma
            c.event.score_inputs = c.new_inputs
            c.event.importance_score, c.event.score_factors = score(c.new_inputs)
            c.event.classification_note = c.new_note
        db.commit()
        assert rescore_regulator.plan(db) == []  # ikinci çalıştırma: değişiklik yok
        assert db.get(Event, news.id).importance_score == score(news.score_inputs)[0]


def test_rescore_replaces_stale_kind_label(session_factory):
    """M10.24b: kural değişince eski 'Duyuru türü' etiketi yerinde güncellenir, ikinci kez eklenmez."""
    title = "SEC Seeks Final Judgment Against Former Western Asset Co-CIO Ken Leech"
    with session_factory() as db:
        old = note_for(regulator_kind("SEC Charges Acme Corp."))
        e = _ev(db, "l", title, note=f"konu notu {old}")
        [c] = rescore_regulator.plan(db)
        assert c.new_note == "konu notu " + note_for(regulator_kind(title)) and c.new_note.count("Duyuru türü:") == 1
        c.event.score_inputs, c.event.classification_note = c.new_inputs, c.new_note
        db.commit()
        assert rescore_regulator.plan(db) == [] and e.id


def test_ingestion_applies_kind_to_regulator_feed_items():
    """Fed yaptırım akışı: yaptırımın sona ermesi < yeni yaptırım; not türü açıklar. Şirket akışı etkilenmez (M3.2 testi)."""
    from datetime import timedelta

    import httpx

    from app.ingestion.base import Window
    from app.ingestion.official_rss import FEEDS, OfficialRssAdapter
    from tests.ingestion.helpers import NOW, client
    feed = next(f for f in FEEDS if f.key == "fed_enforcement")
    xml = ('<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'
           '<item><title>Federal Reserve Board announces termination of enforcement action with SNB Bancshares</title>'
           '<link>https://www.federalreserve.gov/a1.htm</link><pubDate>Tue, 06 Oct 26 16:15:00 -0400</pubDate><guid>a1</guid></item>'
           '<item><title>Federal Reserve Board announces enforcement action against American Express Company</title>'
           '<link>https://www.federalreserve.gov/a2.htm</link><pubDate>Mon, 28 Sep 26 16:05:00 -0400</pubDate><guid>a2</guid></item>'
           '</channel></rss>')
    a = OfficialRssAdapter(True, {"generic": client(lambda r: httpx.Response(200, text=xml), max_retries=0)[0]}, feeds=[feed], now=lambda: NOW)
    cands = {r.payload["guid"]: a.normalize(r) for r in a.fetch(Window(NOW - timedelta(days=60), NOW))}
    ended, new = cands["a1"], cands["a2"]
    assert ended.kind == new.kind == "event"
    assert score(ended.score_inputs)[0] < score(new.score_inputs)[0]
    assert "Duyuru türü: Yaptırımın sona erdirilmesi" in ended.classification_note
    assert "Duyuru türü: Kurum veya şirkete yönelik yaptırım" in new.classification_note
