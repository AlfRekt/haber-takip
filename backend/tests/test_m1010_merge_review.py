"""M10.10: birleştirme önerileri için insan onayı / reddi. Ağsız; kayıtlar kurgusal DEMO verisidir."""
from datetime import datetime

from sqlalchemy import select

from app.models import Event, MergeSuggestion, SourceArticle
from app.regroup import MERGED_KIND, event_merges, resolve_event_id

T = datetime(2026, 11, 27, 12, 0)


def mk_event(db, slug, title, publisher, stype, is_demo=False, kind="event"):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="", event_date=T, published_at=T, companies=["Acme Corp."],
              sectors=[], countries=[], why_it_matters="", market_impact="", kind=kind, verification_status="single_source", is_demo=is_demo,
              score_inputs={"financial_magnitude": 0.2})
    e.sources.append(SourceArticle(url=f"https://x.example/{slug}", title=title, publisher=publisher, published_at=T, ingested_at=T,
                                   source_type=stype, provider="finnhub"))
    db.add(e)
    db.flush()
    return e


def mk_pair(db, **kw):
    a = mk_event(db, "a", "DEMO Acme expands AI chip plant", "Acme Newsroom", "company_pr", **kw)
    b = mk_event(db, "b", "DEMO Acme to expand chip plant, report says", "Demo Wire", "news_aggregated", **kw)
    sug = MergeSuggestion(event_id=b.id, other_event_id=a.id, reasons=["Başlık benzerliği orta", "Farklı kaynak ailesi"], created_at=T)
    db.add(sug)
    db.commit()
    return a.id, b.id, sug.id


def test_review_lists_pending_pair_with_older_event_as_target_and_writes_nothing(api, session_factory):
    with session_factory() as db:
        a, b, sid = mk_pair(db)
    items = [i for i in api.get("/api/grouping/review").json() if i["id"] == sid]
    assert len(items) == 1
    it = items[0]
    assert (it["into"]["id"], it["other"]["id"]) == (a, b)
    assert it["merged_source_count"] == 2 and it["merged_verification_status"]
    assert it["into"]["sources"][0]["publisher"] == "Acme Newsroom" and it["reasons"] == ["Başlık benzerliği orta", "Farklı kaynak ailesi"]
    with session_factory() as db:
        assert db.get(MergeSuggestion, sid).status == "pending" and db.get(Event, b).kind == "event"


def test_approve_merges_like_regroup_and_nothing_is_deleted(api, session_factory):
    with session_factory() as db:
        a, b, sid = mk_pair(db)
    r = api.post(f"/api/grouping/suggestions/{sid}/merge")
    assert r.status_code == 200 and r.json() == {"suggestion_id": sid, "decision": "merged", "into_event_id": a, "from_event_id": b}
    with session_factory() as db:
        ea, eb = db.get(Event, a), db.get(Event, b)
        assert eb is not None and eb.kind == MERGED_KIND and len(ea.sources) == 2 and not eb.sources
        assert resolve_event_id(db, b) == a
        row = db.execute(select(event_merges).where(event_merges.c.from_event_id == b)).one()
        assert row.into_event_id == a and row.reasons[0].startswith("Kullanıcı onayıyla")
        assert db.get(MergeSuggestion, sid) is None  # çözülen öneri birleştirmeyle kalkar (kayıt event_merges'te)
    assert api.get(f"/api/events/{b}").json()["redirected_from"] == b


def test_reject_keeps_events_apart_and_record_prevents_resuggestion(api, session_factory):
    with session_factory() as db:
        a, b, sid = mk_pair(db)
    r = api.post(f"/api/grouping/suggestions/{sid}/reject")
    assert r.status_code == 200 and r.json()["decision"] == "rejected"
    with session_factory() as db:
        sug = db.get(MergeSuggestion, sid)
        assert sug.status == "rejected" and sug.decided_at is not None
        assert db.get(Event, a).kind == "event" and db.get(Event, b).kind == "event"
    assert sid not in [i["id"] for i in api.get("/api/grouping/review").json()]
    assert all(s["event_id"] != a for s in api.get(f"/api/events/{b}").json()["related_suggestions"])  # reddedilen öneri detayda yok
    from app.regroup import _suggest
    with session_factory() as db:
        assert _suggest(db, b, a, ["yeniden"], T) is False  # aynı çift yeniden eklenmez


def test_second_decision_is_refused(api, session_factory):
    with session_factory() as db:
        _, _, sid = mk_pair(db)
    assert api.post(f"/api/grouping/suggestions/{sid}/reject").status_code == 200
    assert api.post(f"/api/grouping/suggestions/{sid}/merge").status_code == 409
    assert api.post(f"/api/grouping/suggestions/{sid}/reject").status_code == 409
    assert api.post("/api/grouping/suggestions/999999/merge").status_code == 404


def test_pairs_that_cannot_be_merged_are_not_listed_and_merge_is_refused(api, session_factory):
    with session_factory() as db:
        a, b, sid = mk_pair(db)
        db.get(Event, a).kind = "document"  # sonradan belgeye dönüşmüş taraf
        db.commit()
    assert sid not in [i["id"] for i in api.get("/api/grouping/review").json()]
    assert api.post(f"/api/grouping/suggestions/{sid}/merge").status_code == 409
    with session_factory() as db:
        assert db.get(MergeSuggestion, sid).status == "pending"


def test_demo_and_live_events_are_never_merged(api, session_factory):
    with session_factory() as db:
        a = mk_event(db, "live", "DEMO Acme plant", "P", "news_aggregated")
        b = mk_event(db, "demo", "DEMO Acme plant (demo)", "Q", "news_aggregated", is_demo=True)
        sug = MergeSuggestion(event_id=b.id, other_event_id=a.id, reasons=[], created_at=T)
        db.add(sug)
        db.commit()
        sid = sug.id
    assert api.post(f"/api/grouping/suggestions/{sid}/merge").status_code == 409


def test_status_column_is_added_to_old_databases(tmp_path):
    from sqlalchemy import create_engine, inspect, text

    from app.db import ensure_columns
    eng = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with eng.begin() as c:
        c.execute(text("CREATE TABLE merge_suggestions (id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL, other_event_id INTEGER NOT NULL, "
                       "reasons JSON NOT NULL, created_at DATETIME NOT NULL)"))
        c.execute(text("INSERT INTO merge_suggestions VALUES (1, 1, 2, '[]', '2026-11-01 00:00:00')"))
    ensure_columns(eng)
    ensure_columns(eng)  # idempotent
    assert {"status", "decided_at"} <= {col["name"] for col in inspect(eng).get_columns("merge_suggestions")}
    with eng.connect() as c:
        assert c.execute(text("SELECT status FROM merge_suggestions WHERE id=1")).scalar() == "pending"
