"""M2.6 P0-3: belge varlığı haber iddiasını doğrulamaz; kural eşleşmesi doğrulamayı yükseltmez."""
from datetime import datetime, timedelta
from types import SimpleNamespace as S

from sqlalchemy import select

from app.grouping import ArticleCandidate
from app.grouping_service import apply_grouping
from app.models import Event
from app.verification import verify

T = datetime(2026, 10, 8, 20, 0)


def src(pub="A", stype="news", wire=None, contradicts=False, rule=False):
    return S(publisher=pub, source_type=stype, wire_origin=wire, contradicts=contradicts, attached_by_rule=rule)


# ---------- saf doğrulama ----------
def test_document_only_event_is_document_scope_and_says_existence_only():
    v = verify([src("SEC", "primary_filing")])
    assert v.status == "confirmed_by_primary_source" and v.scope == "document" and v.has_primary_document
    assert "VARLIĞINI" in v.reason and "doğrulanmamıştır" in v.reason


def test_primary_plus_rule_attached_news_does_not_confirm_the_news_claim():
    v = verify([src("SEC", "primary_filing"), src("Haber A", rule=True)])
    assert v.status == "single_source" and v.scope == "claim" and v.has_primary_document
    assert "doğrulamaz" in v.reason


def test_rule_attached_primary_document_on_a_news_event_does_not_confirm_it():
    v = verify([src("Haber A"), src("SEC", "primary_filing", rule=True)])
    assert v.status == "single_source" and v.has_primary_document


def test_mixed_event_with_two_independent_news_is_corroborated_by_news_only():
    v = verify([src("SEC", "primary_filing"), src("Haber A", rule=True), src("Haber B", rule=True)])
    assert v.status == "corroborated" and v.independent_sources == 2 and v.scope == "claim"


def test_mixed_event_wire_copies_stay_single_source():
    v = verify([src("SEC", "primary_filing"), src("S1", wire="ajans", rule=True), src("S2", wire="ajans", rule=True)])
    assert v.status == "single_source"


def test_curated_primary_plus_news_without_rule_attachment_is_unchanged_for_demo_data():
    assert verify([src("Mahkeme", "regulator"), src("Haber")]).status == "confirmed_by_primary_source"


def test_contradiction_still_wins():
    assert verify([src("SEC", "primary_filing"), src("Haber", contradicts=True, rule=True)]).status == "disputed"


# ---------- grouping servisiyle uçtan uca ----------
def _filing(**kw):
    base = dict(url="https://www.sec.gov/Archives/edgar/data/1/000/x.htm", publisher="SEC EDGAR",
                title="NVIDIA Corp.: 8-K — Faaliyet sonuçları ve mali durum", published_at=T,
                event_date=datetime(2026, 10, 7), source_type="primary_filing", event_type="earnings",
                companies=("NVIDIA Corp.",), category="us_tech", provider="sec_edgar", external_id="0001-26-1")
    base.update(kw)
    return ArticleCandidate(**base)


def _news(**kw):
    base = dict(url="https://haber.example/nvda-earnings", publisher="Haber Sitesi",
                title="NVIDIA Corp.: 8-K — Faaliyet sonuçları ve mali durum", published_at=T + timedelta(hours=2),
                source_type="news", event_type="earnings", companies=("NVIDIA Corp.",), category="us_tech")
    base.update(kw)
    return ArticleCandidate(**base)


def test_news_about_a_filing_is_never_auto_merged_it_only_gets_a_relation_suggestion(db, api):
    """M3.2: resmî belge ↔ bağımsız haber FARKLI kaynak ailesidir: otomatik birleştirme yok, yalnızca öneri."""
    from app.models import MergeSuggestion
    apply_grouping(db, [_filing()])
    filing_ev = next(e for e in db.scalars(select(Event)) if "NVIDIA Corp." in e.companies)
    assert filing_ev.verification_status == "confirmed_by_primary_source"  # yalnızca belge
    ((_, out),) = apply_grouping(db, [_news()])
    assert out.action == "new_event_uncertain"  # başlıklar aynı, şirket/tür/tarih aynı ama aile farklı: BİRLEŞMEDİ
    db.refresh(filing_ev)
    assert len(filing_ev.sources) == 1 and filing_ev.verification_status == "confirmed_by_primary_source"  # belge olayı ezilmedi
    events = [e for e in db.scalars(select(Event)) if "NVIDIA Corp." in e.companies]
    assert len(events) == 2
    news_ev = next(e for e in events if e.id != filing_ev.id)
    assert news_ev.verification_status == "single_source"  # haber, belge sayesinde "doğrulanmış" OLMADI
    (sug,) = db.scalars(select(MergeSuggestion)).all()
    assert {sug.event_id, sug.other_event_id} == {filing_ev.id, news_ev.id}
    assert any("Farklı kaynak ailesi" in r and "tek başına" in r for r in sug.reasons)
    d = api.get(f"/api/events/{news_ev.id}").json()
    assert d["related_suggestions"][0]["event_id"] == filing_ev.id and d["related_suggestions"][0]["source_types"] == ["primary_filing"]
    d2 = api.get(f"/api/events/{filing_ev.id}").json()
    assert d2["related_suggestions"][0]["event_id"] == news_ev.id  # iki yönde görünür


def test_filing_after_news_also_only_suggests(db):
    from app.models import MergeSuggestion
    apply_grouping(db, [_news()])
    ((_, out),) = apply_grouping(db, [_filing()])
    assert out.action == "new_event_uncertain"
    evs = [e for e in db.scalars(select(Event)) if "NVIDIA Corp." in e.companies]
    assert len(evs) == 2 and {e.verification_status for e in evs} == {"single_source", "confirmed_by_primary_source"}
    assert len(db.scalars(select(MergeSuggestion)).all()) == 1


def test_standalone_filing_event_reports_document_scope(db, api):
    apply_grouping(db, [_filing()])
    ev = next(e for e in db.scalars(select(Event)) if "NVIDIA Corp." in e.companies)
    d = api.get(f"/api/events/{ev.id}").json()
    assert d["verification_status"] == "confirmed_by_primary_source"
    assert d["verification_scope"] == "document" and "VARLIĞINI" in d["verification_reason"]
