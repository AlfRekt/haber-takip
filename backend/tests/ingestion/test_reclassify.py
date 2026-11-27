"""M3.2: yeniden sınıflandırma aracı — kuru çalıştırma yazmaz, apply yalnızca sınıf alanlarını değiştirir."""
from datetime import datetime

import pytest

from sqlalchemy import func, select

from app.ingestion.reclassify import reclassify
from app.models import Event, SourceArticle

T = datetime(2026, 10, 10, 12, 0)


def mk(db, slug, title, provider="official_rss", kind="event", etype="product_or_partnership", companies=("NVIDIA Corp.",), demo=False):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type=etype, event_date=T, published_at=T,
              companies=list(companies), sectors=[], countries=[], why_it_matters="", market_impact="",
              score_inputs={"financial_magnitude": 0.9}, importance_score=99.0, score_factors=[], is_demo=demo, kind=kind)
    e.sources.append(SourceArticle(url=f"https://x/{slug}", title=title, publisher="P", published_at=T, ingested_at=T,
                                   source_type="company_pr", provider=provider, is_demo=demo))
    db.add(e)
    db.commit()
    return e.id


def test_dry_run_writes_nothing_and_apply_updates_only_classification_fields(session_factory):
    with session_factory() as db:
        routine = mk(db, "a", "NVIDIA to Report Financial Results for Third Quarter Fiscal 2027")
        vague = mk(db, "b", "Our thoughts on the future")
        sec = mk(db, "c", "Form 8-K", provider="sec_edgar", etype="other_8k")
        demo = mk(db, "d", "NVIDIA to Report Financial Results for Third Quarter Fiscal 2027", demo=True)
        before = db.scalar(select(func.count()).select_from(Event)), db.scalar(select(func.count()).select_from(SourceArticle))

        dry = reclassify(db)
        db.expire_all()
        assert {c.event_id for c in dry} == {routine, vague}
        assert db.get(Event, routine).kind == "event" and db.get(Event, routine).importance_score == 99.0

        applied = reclassify(db, apply=True)
        db.expire_all()
        assert {c.event_id for c in applied} == {routine, vague}
        r, v = db.get(Event, routine), db.get(Event, vague)
        assert r.kind == "document" and r.importance_score == 0.0 and r.classification_note.startswith("routine.")
        assert v.event_type == "" and v.kind == "event" and v.classification_note.startswith("unclassified:")
        assert v.importance_score != 99.0
        assert (db.get(Event, sec).importance_score, db.get(Event, demo).importance_score) == (99.0, 99.0)  # kapsam dışı
        assert before == (db.scalar(select(func.count()).select_from(Event)), db.scalar(select(func.count()).select_from(SourceArticle)))
        assert reclassify(db, apply=True) == []  # idempotent


def _wire_event(db):
    """Eski kayıt: PR Newswire URL'li gnews kaydı `news_aggregated` olarak saklanmış + bağımsız bir haber → corroborated."""
    from app.verification import verify
    e = Event(slug="w", title="t", summary="t", category="us_tech", event_type="", event_date=T, published_at=T,
              companies=[], sectors=[], countries=[], why_it_matters="", market_impact="", score_inputs={},
              importance_score=1.0, score_factors=[], is_demo=False, kind="event")
    for url, publisher, st, prov in [("https://www.prnewswire.com/news-releases/x.html", "PR Newswire", "news_aggregated", "gnews"),
                                     ("https://www.reuters.com/x", "Reuters", "news", "gdelt")]:
        e.sources.append(SourceArticle(url=url, title="t", publisher=publisher, published_at=T, ingested_at=T,
                                       source_type=st, provider=prov, is_demo=False))
    v = verify(e.sources)
    e.verification_status, e.verification_reason = v.status, v.reason
    db.add(e)
    db.commit()
    assert e.verification_status == "corroborated"
    return e.id


def test_source_types_dry_run_then_apply_then_idempotent(session_factory):
    from app.ingestion.reclassify import reclassify_source_types
    with session_factory() as db:
        eid = _wire_event(db)
        dry = reclassify_source_types(db)
        assert (dry.sources_changed, dry.events_affected, dict(dry.transitions)) == (1, 1, {("corroborated", "single_source"): 1})
        db.expire_all()
        e = db.get(Event, eid)
        assert e.verification_status == "corroborated" and {s.source_type for s in e.sources} == {"news_aggregated", "news"}

        applied = reclassify_source_types(db, apply=True)
        assert (applied.sources_changed, applied.events_affected) == (1, 1)
        db.expire_all()
        e = db.get(Event, eid)
        assert e.verification_status == "single_source" and "bülteni dağıtıcısı" in e.verification_reason
        assert {s.source_type for s in e.sources} == {"press_release_wire", "news"}

        again = reclassify_source_types(db, apply=True)
        assert (again.sources_changed, again.events_affected, dict(again.transitions)) == (0, 0, {})


def test_source_types_cli_db_flag_dry_run_writes_nothing(session_factory, tmp_path, monkeypatch, capsys):
    import sys
    from app.ingestion.reclassify import main
    with session_factory() as db:
        eid = _wire_event(db)
    monkeypatch.setattr(sys, "argv", ["reclassify", "--source-types", "--db", str(tmp_path / "test.db")])
    assert main() == 0
    out = capsys.readouterr().out
    assert "corroborated -> single_source: 1 olay" in out and "1 kaynak kaydı, 1 olay değişecek" in out
    with session_factory() as db:
        assert db.get(Event, eid).verification_status == "corroborated"
    missing = tmp_path / "yok.db"
    monkeypatch.setattr(sys, "argv", ["reclassify", "--source-types", "--db", str(missing)])
    with pytest.raises(SystemExit):
        main()
    assert not missing.exists()


def test_stale_auto_sentence_is_removed_but_source_text_is_kept(session_factory):
    from app.ingestion.reclassify import strip_stale_notes
    with session_factory() as db:
        a = mk(db, "s1", "Başlık A")
        b = mk(db, "s2", "Başlık B")
        ea, eb = db.get(Event, a), db.get(Event, b)
        ea.sources[0].claim = "Kaynak akışı yalnızca güncelleme zamanı (updated) veriyor: X. Başlık kuralıyla sınıflandırıldı: event.m_and_a."
        ea.summary = ea.sources[0].claim
        eb.sources[0].claim = "Başlık kuralıyla sınıflandırıldı: scheduled.results_notice."
        eb.summary = eb.sources[0].claim
        db.commit()
        assert strip_stale_notes(db) == 2 and db.get(Event, a).summary.endswith("var: X.") is False  # kuru: yazmaz
        assert strip_stale_notes(db, apply=True) == 2
        db.expire_all()
        ea, eb = db.get(Event, a), db.get(Event, b)
        assert ea.sources[0].claim == "Kaynak akışı yalnızca güncelleme zamanı (updated) veriyor: X." and ea.summary == ea.sources[0].claim
        assert eb.sources[0].claim is None and eb.summary == "Başlık B"
        assert strip_stale_notes(db, apply=True) == 0
