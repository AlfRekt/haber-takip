"""M7.0: weekly report default period, live-first data, structured summary. Fixed clock, fictional data."""
from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient

from app.db import get_db
from app.main import create_app
from app.models import Event
from app.routers import events as events_router
from app.seed import seed_demo

TODAY = date(2026, 3, 15)
NOW = datetime(2026, 3, 15, 12, 0)


def _live(title, day, score=50.0, category="us_tech", status="single_source", kind="event"):
    when = datetime(2026, 3, day, 23, 59)
    return Event(slug=f"m70-{title}", title=title, summary=title, category=category, event_type="other", event_date=when,
                 published_at=when, why_it_matters="", market_impact="", importance_score=score, verification_status=status, is_demo=False, kind=kind,
                 companies=[], sectors=[], countries=[])


@pytest.fixture()
def client(session_factory, monkeypatch):
    monkeypatch.setattr(events_router, "_today", lambda: TODAY)
    app = create_app()

    def override():
        with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override
    return TestClient(app)


def _add(session_factory, *rows, demo=False):
    with session_factory() as s:
        if demo:
            seed_demo(s, now=NOW)  # demo events 1-5 days before NOW
        s.add_all(rows)
        s.commit()


def test_default_period_is_last_7_days_inclusive(client, session_factory):
    # Mar 9 = first day (today-6), Mar 15 = today; Mar 8 is outside
    _add(session_factory, _live("edge-start", 9), _live("today", 15), _live("too-old", 8))
    r = client.get("/api/report/weekly").json()
    assert {e["title"] for e in r["events"]} == {"edge-start", "today"}
    assert (r["period_start"], r["period_end"], r["period_default"]) == ("2026-03-09", "2026-03-15", True)
    assert r["filters_applied"] is False


def test_explicit_dates_override_default_and_period_all(client, session_factory):
    _add(session_factory, _live("old", 1), _live("today", 15))
    r = client.get("/api/report/weekly?date_from=2026-03-01&date_to=2026-03-01").json()
    assert [e["title"] for e in r["events"]] == ["old"]
    assert (r["period_start"], r["period_end"], r["period_default"]) == ("2026-03-01", "2026-03-01", False)
    r = client.get("/api/report/weekly?period=all").json()
    assert {e["title"] for e in r["events"]} == {"old", "today"}
    assert (r["period_start"], r["period_end"], r["period_default"]) == (None, None, False)
    assert client.get("/api/report/weekly?period=month").status_code == 422


def test_live_present_hides_demo_by_default(client, session_factory):
    _add(session_factory, _live("live", 14), demo=True)
    r = client.get("/api/report/weekly").json()
    assert [e["title"] for e in r["events"]] == ["live"]
    assert r["is_demo"] is False and not r["executive_summary"].startswith("DEMO")
    every = client.get("/api/report/weekly?demo=all").json()
    assert len(every["events"]) == 6 and every["is_demo"] is True and every["executive_summary"].startswith("DEMO VERİSİ —")
    only_demo = client.get("/api/report/weekly?demo=true").json()
    assert len(only_demo["events"]) == 5 and all(e["is_demo"] for e in only_demo["events"])
    assert client.get("/api/report/weekly?demo=maybe").status_code == 422


def test_no_live_data_shows_demo(client, session_factory):
    _add(session_factory, demo=True)
    r = client.get("/api/report/weekly").json()
    assert len(r["events"]) == 5 and r["is_demo"] is True
    assert r["executive_summary"].startswith("DEMO VERİSİ —") and r["filters_applied"] is False


def test_empty_default_week_with_older_live_data(client, session_factory):
    _add(session_factory, _live("old", 1), demo=True)
    r = client.get("/api/report/weekly?date_from=2026-02-01&date_to=2026-02-07").json()
    assert r["events"] == [] and r["is_demo"] is False  # live-only view: no DEMO banner on empty result


def test_structured_summary(client, session_factory):
    rows = [_live(f"e{i}", 10 + (i % 5), score=float(i * 10), category="macro" if i % 2 else "us_tech",
                  status="corroborated" if i < 3 else "single_source") for i in range(1, 8)]
    rows.append(_live("doc", 14, score=99.0, kind="document"))
    _add(session_factory, *rows)
    r = client.get("/api/report/weekly").json()
    assert [t["title"] for t in r["top_events"]] == ["e7", "e6", "e5", "e4", "e3"]  # max 5, by score, events only
    assert set(r["top_events"][0]) == {"id", "title", "category", "importance_score", "verification_status"}
    assert r["category_counts"] == {"macro": 4, "us_tech": 3}
    assert r["verification_counts"] == {"confirmed_by_primary_source": 0, "corroborated": 2, "single_source": 5,
                                        "disputed": 0, "unverified": 0}
    docs = client.get("/api/report/weekly?kind=document").json()
    assert docs["top_events"] == [] and "kaynak kayıtlarıdır" in docs["executive_summary"]


def test_events_endpoint_unchanged(client, session_factory):
    _add(session_factory, _live("live", 14), _live("old", 1), demo=True)
    assert len(client.get("/api/events").json()) == 7  # no default period, no live-first
    assert len(client.get("/api/events?demo=true").json()) == 5
    assert client.get("/api/events?demo=all").status_code == 422  # bool param as before
