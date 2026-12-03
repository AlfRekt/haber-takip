"""M10.13: per-feed results for official_rss (ok / error / empty), stored on the run and shown by the status API.
No network: httpx.MockTransport; temporary DB."""
from datetime import datetime, timedelta

from app.config import settings
from app.ingestion.base import Window
from app.ingestion.official_rss import FEEDS, OfficialRssAdapter
from app.ingestion.runner import run_adapter
from app.models import IngestionRun

from .ingestion.helpers import NOW, client
from .ingestion.test_official_rss import FED1, SEC1, handler_for, rss

FEEDS3 = FEEDS[:3]
SEC_URL, FEDM_URL, FEDE_URL = (f.url for f in FEEDS3)
WINDOW = Window(since=NOW - timedelta(days=30), until=NOW)


def adapter(mapping):
    h = handler_for(mapping)
    clients = {"generic": client(h, max_retries=0)[0], "sec": client(h, max_retries=0)[0]}
    return OfficialRssAdapter(True, clients, feeds=FEEDS3, now=lambda: NOW)


def test_each_feed_gets_ok_error_or_empty():
    a = adapter({SEC_URL: rss(SEC1), FEDM_URL: rss(""), FEDE_URL: 500})
    a.fetch(WINDOW)
    by = {u["key"]: u for u in a.unit_results}
    assert by[FEEDS3[0].key]["status"] == "ok" and by[FEEDS3[0].key]["items"] == 1
    assert by[FEEDS3[1].key]["status"] == "empty" and "boş" in by[FEEDS3[1].key]["message"]
    assert by[FEEDS3[2].key]["status"] == "error"
    assert a.failed == 2 and a.attempted == 3  # empty counts as a failed unit


def test_runner_stores_units_and_empty_feed_makes_run_partial(session_factory):
    with session_factory() as s:
        rep = run_adapter(s, adapter({SEC_URL: rss(SEC1), FEDM_URL: rss(FED1), FEDE_URL: rss("")}), WINDOW, force=True,
                          now_fn=lambda: NOW)
        run = s.query(IngestionRun).one()
    assert rep.status == "partial" and "akış boş döndü" in run.message
    assert [u["status"] for u in run.units] == ["ok", "ok", "empty"]


def test_single_unit_sources_store_no_units(session_factory):
    a = adapter({})
    a.enabled = False
    with session_factory() as s:
        run_adapter(s, a, WINDOW, now_fn=lambda: NOW)
        assert s.query(IngestionRun).one().units is None  # disabled: no units


def _run(s, finished, units, status="ok"):
    s.add(IngestionRun(provider="official_rss", started_at=finished, finished_at=finished, status=status, units=units))


def test_status_api_reports_streak_and_last_ok(api, session_factory, monkeypatch):
    monkeypatch.setattr(settings, "official_rss_enabled", True)
    t0 = datetime(2026, 12, 1, 8, 0)
    ok = lambda k: {"key": k, "status": "ok", "items": 5, "message": ""}  # noqa: E731
    empty = lambda k: {"key": k, "status": "empty", "items": 0, "message": "akış boş döndü"}  # noqa: E731
    with session_factory() as s:
        s.add(IngestionRun(provider="official_rss", started_at=t0, finished_at=t0, status="ok", units=None))  # pre-M10.13
        _run(s, t0 + timedelta(hours=1), [ok("a"), ok("b")])
        _run(s, t0 + timedelta(hours=2), [ok("a"), empty("b")], "partial")
        _run(s, t0 + timedelta(hours=3), None, "skipped_recent")  # not an attempt
        _run(s, t0 + timedelta(hours=4), [ok("a"), empty("b")], "partial")
        s.commit()
    by = {x["name"]: x for x in api.get("/api/sources/status").json()}
    units = {u["key"]: u for u in by["official_rss"]["units"]}
    assert units["a"]["status"] == "ok" and units["a"]["consecutive_problems"] == 0
    assert units["a"]["last_ok_at"] == "2026-12-01T12:00:00"
    assert units["b"]["status"] == "empty" and units["b"]["consecutive_problems"] == 2
    assert units["b"]["last_ok_at"] == "2026-12-01T09:00:00"
    assert by["sec_edgar"]["units"] is None


def test_feed_never_ok_in_history_has_no_last_ok(api, session_factory, monkeypatch):
    monkeypatch.setattr(settings, "official_rss_enabled", True)
    with session_factory() as s:
        _run(s, datetime(2026, 12, 1, 8, 0), [{"key": "x", "status": "error", "items": 0, "message": "HTTP 500"}], "error")
        s.commit()
    [u] = next(x for x in api.get("/api/sources/status").json() if x["name"] == "official_rss")["units"]
    assert u["consecutive_problems"] == 1 and u["last_ok_at"] is None and u["message"] == "HTTP 500"


def test_old_database_gets_units_column_without_losing_rows(tmp_path):
    import sqlite3

    from sqlalchemy import create_engine, inspect

    from app.db import ensure_columns
    path = tmp_path / "old.db"
    c = sqlite3.connect(path)
    c.execute("CREATE TABLE ingestion_runs (id INTEGER PRIMARY KEY, provider VARCHAR(40), started_at DATETIME, "
              "finished_at DATETIME, status VARCHAR(30), fetched INT, new_raw INT, attached INT, new_events INT, "
              "duplicates INT, skipped INT, message VARCHAR(500))")
    c.execute("INSERT INTO ingestion_runs VALUES (1,'official_rss','2026-12-01','2026-12-01','ok',1,1,0,1,0,0,'')")
    c.commit()
    c.close()
    eng = create_engine(f"sqlite:///{path}")
    ensure_columns(eng)
    ensure_columns(eng)  # idempotent
    assert "units" in {col["name"] for col in inspect(eng).get_columns("ingestion_runs")}
    with eng.connect() as conn:
        assert conn.exec_driver_sql("SELECT id, status, units FROM ingestion_runs").all() == [(1, "ok", None)]
    eng.dispose()
