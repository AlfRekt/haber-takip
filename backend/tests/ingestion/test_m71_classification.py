"""M7.1: pazar araştırması → belge, tahmin tutarı puan sayılmaz, yeni içerik kuralları, reclassify kapsamı.
Tüm başlıklar KURGUSAL DEMO başlıklardır (gerçek haber değildir)."""
from datetime import datetime

import pytest

from app.ingestion.classify import TOPIC_LABELS, classify_title, topic_for
from app.ingestion.reclassify import reclassify
from app.ingestion.watchlist import provisional_inputs_for_title
from app.models import Event, SourceArticle

T = datetime(2026, 11, 20, 12, 0)


@pytest.mark.parametrize("title", [
    "DEMO Widget Analytics Market to Reach $12.5 Billion by 2031 as Demand Grows",
    "DEMO Quantum Sensor Market Report 2026 | 18.2% CAGR and $4B Revenue Opportunity",
    "DEMO Edge AI Market Size, Share and Forecast 2026-2033",
    "DEMO Robotics Industry Report: Growth Expected by 2030",
])
def test_market_research_press_releases_become_documents(title):
    c = classify_title(title)
    assert (c.event_type, c.kind, c.rule) == ("market_research", "document", "routine.market_research")
    assert TOPIC_LABELS[topic_for("market_research")] == "Pazar araştırması raporu"


@pytest.mark.parametrize("title", [
    "DEMO Nvidia market cap to reach $6 trillion by 2027, analyst says",  # piyasa değeri, pazar raporu değil
    "DEMO oil market tightens as OPEC+ extends cuts",
    "DEMO Widget market report shows weak demand",  # tahmin işareti yok: tek sinyal
])
def test_market_research_negatives(title):
    assert classify_title(title).rule != "routine.market_research"


def test_forecast_amount_is_not_financial_magnitude_but_plain_amounts_are():
    forecast = "DEMO Acme expected to reach $20 billion revenue by 2030"
    assert provisional_inputs_for_title("", True, forecast)["financial_magnitude"] == 0.2
    assert "tahmin/projeksiyon" in classify_title(forecast).note
    for f in ("DEMO Acme sales projected at $5 billion", "DEMO Acme $3 billion CAGR story", "DEMO Acme forecasts $2 billion"):
        assert provisional_inputs_for_title("", True, f)["financial_magnitude"] == 0.2
    plain = "DEMO Acme to invest $20 billion in new plants"
    assert provisional_inputs_for_title("investment", True, plain)["financial_magnitude"] == 0.9
    assert "tahmin" not in classify_title(plain).note
    assert "tahmin" not in classify_title("DEMO Acme outlook by 2030").note  # tutar yoksa not eklenmez


@pytest.mark.parametrize("title,etype,rule", [
    ("DEMO Acme faces new U.S. export controls on advanced chips", "export_control", "content.export_control_phrase"),
    ("DEMO US tightens restrictions on China AI chip sales", "export_control", "content.export_control"),
    ("DEMO Report links shell firms to smuggled GPUs bound for Chinese data centers", "export_control", "content.export_control"),
    ("DEMO Board reinstates founder as CEO", "management_change", "content.management_return"),
    ("DEMO Acme CFO resigns after audit", "management_change", "content.management_return"),
    ("DEMO Acme CEO to testify before Senate committee", "legal_regulatory", "content.congress_hearing"),
    ("DEMO Lawmakers' scrutiny of Acme grows in Congress", "legal_regulatory", "content.congress_hearing"),
    ("DEMO Acme cuts 1,200 jobs in cost drive", "restructuring", "content.layoff"),
    ("DEMO Acme fired its driver team after bug", "restructuring", "content.layoff"),
    ("DEMO Acme raises full-year outlook", "earnings", "content.guidance"),
    ("DEMO Acme lowers revenue forecast on weak demand", "earnings", "content.guidance"),
])
def test_new_content_rules_positive(title, etype, rule):
    c = classify_title(title)
    assert (c.event_type, c.kind, c.rule) == (etype, "event", rule)


@pytest.mark.parametrize("title", [
    "DEMO Acme ships new chips to China",  # kısıtlama sinyali yok
    "DEMO China eases restrictions on property buyers",  # çip/teknoloji sinyali yok
    "DEMO Acme CEO returns from vacation",  # iade/istifa fiili yok
    "DEMO Acme hearing aid sales rise",  # Kongre yok
    "DEMO Fed cuts rates after weak jobs report",  # makro bağlam: işten çıkarma değil
    "DEMO Nomura cuts Acme price target",
    "DEMO Acme issues new bonds",  # guidance yok
    "DEMO Widget Market Forecast: Revenue Outlook to Grow by 2030",  # pazar raporu, guidance değil
])
def test_new_content_rules_negative(title):
    assert classify_title(title).rule not in {"content.export_control", "content.export_control_phrase", "content.management_return",
                                               "content.congress_hearing", "content.layoff", "content.guidance"}


@pytest.mark.parametrize("title,types", [
    ("DEMO Acme CEO to testify before Senate on export controls", {"export_control", "legal_regulatory"}),
    ("DEMO Reinstated Acme CEO faces Senate hearing", {"legal_regulatory", "management_change"}),
    ("DEMO Acme cuts 500 jobs as it lowers full-year outlook", {"earnings", "restructuring"}),
])
def test_conflicting_new_rules_stay_unclassified(title, types):
    c = classify_title(title)
    assert (c.event_type, c.rule) == ("", "unclassified") and set(c.candidates) == types and "çakışıyor" in c.reason


def test_guidance_and_results_share_type_so_no_conflict():
    c = classify_title("DEMO Acme reports third quarter results and raises full-year guidance")
    assert c.event_type == "earnings"


def _mk(db, slug, title, provider, source_type):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="", event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="",
              score_inputs={"financial_magnitude": 0.7}, importance_score=54.5, score_factors=[], is_demo=False, kind="event",
              verification_status="single_source", verification_reason="DEMO gerekçe")
    e.sources.append(SourceArticle(url=f"https://example.test/{slug}", title=title, publisher="DEMO", published_at=T, ingested_at=T,
                                   source_type=source_type, provider=provider, is_demo=False))
    db.add(e)
    db.commit()
    return e.id


def test_reclassify_covers_aggregated_news_dry_run_writes_nothing_apply_is_idempotent(session_factory):
    with session_factory() as db:
        mr = _mk(db, "mr", "DEMO Widget Market to Reach $9 Billion by 2030", "gnews", "news_aggregated")
        ec = _mk(db, "ec", "DEMO Acme faces new export curbs", "finnhub", "news_aggregated")
        snap = lambda e: (e.verification_status, e.verification_reason, e.event_date, e.published_at, e.title,
                          [(s.url, s.source_type, s.published_at) for s in e.sources])
        before = {i: snap(db.get(Event, i)) for i in (mr, ec)}

        assert {c.event_id for c in reclassify(db)} == {mr, ec}
        db.expire_all()
        assert db.get(Event, mr).kind == "event" and db.get(Event, mr).importance_score == 54.5  # kuru: yazmaz

        reclassify(db, apply=True)
        db.expire_all()
        m, x = db.get(Event, mr), db.get(Event, ec)
        assert (m.event_type, m.kind, m.importance_score) == ("market_research", "document", 0.0)
        assert x.event_type == "export_control" and x.classification_note.startswith("content.export_control_phrase")
        assert {i: snap(db.get(Event, i)) for i in (mr, ec)} == before  # doğrulama/kaynak/tarih değişmez
        assert reclassify(db, apply=True) == []
