"""M2.6: eski (M2.5) SQLite şemasını veriyi koruyarak yükselten migration."""
from sqlalchemy import create_engine, inspect, text

from app.db import ensure_columns


def _old_db():
    eng = create_engine("sqlite://")
    with eng.begin() as c:
        c.execute(text("CREATE TABLE events (id INTEGER PRIMARY KEY, title TEXT, event_type TEXT, is_demo BOOLEAN, "
                       "importance_score FLOAT, score_factors JSON)"))
        c.execute(text("CREATE TABLE source_articles (id INTEGER PRIMARY KEY, event_id INTEGER, url TEXT)"))
        rows = [
            (1, "8-K olay", "earnings", 0, 48.0), (2, "10-Q", "periodic_report", 0, 36.0),
            (3, "EIA", "energy_data", 0, 12.0), (4, "demo", "periodic_report", 1, 50.0), (5, "demo2", "lawsuit", 1, 82.0),
        ]
        for r in rows:
            c.execute(text("INSERT INTO events VALUES (:i,:t,:e,:d,:s,'[1]')"),
                      dict(i=r[0], t=r[1], e=r[2], d=r[3], s=r[4]))
        c.execute(text("INSERT INTO source_articles VALUES (1,1,'https://x.example/a')"))
    return eng


def kinds(eng):
    with eng.connect() as c:
        return dict(c.execute(text("SELECT id, kind FROM events")).all())


def test_adds_columns_backfills_live_records_and_keeps_all_data():
    eng = _old_db()
    ensure_columns(eng)
    cols = {c["name"] for c in inspect(eng).get_columns("events")}
    assert "kind" in cols and "attached_by_rule" in {c["name"] for c in inspect(eng).get_columns("source_articles")}
    assert kinds(eng) == {1: "event", 2: "document", 3: "indicator", 4: "event", 5: "event"}  # demo dokunulmadı
    with eng.connect() as c:
        assert c.execute(text("SELECT count(*) FROM events")).scalar() == 5
        assert c.execute(text("SELECT count(*) FROM source_articles")).scalar() == 1
        assert c.execute(text("SELECT url, attached_by_rule FROM source_articles")).one() == ("https://x.example/a", 0)
        scores = dict(c.execute(text("SELECT id, importance_score FROM events")).all())
    assert scores == {1: 48.0, 2: 0.0, 3: 0.0, 4: 50.0, 5: 82.0}  # yalnızca belge/gösterge puanı sıfırlandı


def test_is_idempotent_and_does_not_rebackfill_after_manual_change():
    eng = _old_db()
    ensure_columns(eng)
    with eng.begin() as c:
        c.execute(text("UPDATE events SET kind='event' WHERE id=2"))  # kullanıcı/üst katman kararı
    ensure_columns(eng)
    ensure_columns(eng)
    assert kinds(eng)[2] == "event"
