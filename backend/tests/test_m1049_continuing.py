"""M10.49: weekly report lists older events (event date ≤7 days before the window) that got a real-published source inside
the window, in a separate `continuing_events` list. Fixed clock, fictional data."""
from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient

from app.db import get_db
from app.main import create_app
from app.models import Event, SourceArticle
from app.routers import events as events_router

TODAY = date(2026, 3, 15)  # default window: Mar 9..15


def _ev(title, event_day, source_days, score=50.0, estimated=False, kind="event", month=3):
    when = datetime(2026, month, event_day, 12, 0)
    srcs = [SourceArticle(url=f"https://example.test/{title}/{i}", publisher="Example", published_at=datetime(2026, 3, d, 8, 0),
                          ingested_at=datetime(2026, 3, 15, 9, 0), source_type="news", published_at_estimated=estimated)
            for i, d in enumerate(source_days)]
    return Event(slug=f"m1049-{title}", title=title, summary=title, category="us_tech", event_type="other", event_date=when,
                 published_at=when, why_it_matters="", market_impact="", importance_score=score, verification_status="single_source",
                 is_demo=False, kind=kind, companies=[], sectors=[], countries=[], sources=srcs)


@pytest.fixture()
def client(session_factory, monkeypatch):
    monkeypatch.setattr(events_router, "_today", lambda: TODAY)
    app = create_app()

    def override():
        with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override
    return TestClient(app)


def _add(session_factory, *rows):
    with session_factory() as s:
        s.add_all(rows)
        s.commit()


def test_older_event_with_source_in_window_is_listed_separately(client, session_factory):
    _add(session_factory,
         _ev("new", 10, [10], score=30),
         _ev("carry", 8, [8, 9, 13], score=90),     # event date 1 day before window, 2 sources inside
         _ev("quiet", 8, [8], score=80),            # no source inside the window
         _ev("estimated", 7, [12], estimated=True),  # inside only by ingestion/first-seen time → not counted
         _ev("too-old", 1, [12], score=99),         # 8 days before the window start → outside the bound
         _ev("edge", 2, [11], score=40),            # exactly 7 days before → inside the bound
         _ev("doc", 8, [12], kind="document"))
    r = client.get("/api/report/weekly").json()
    assert [e["title"] for e in r["events"]] == ["new"]
    assert [e["title"] for e in r["top_events"]] == ["new"]  # carry (90) does not take the top spot
    assert r["category_counts"] == {"us_tech": 1}
    cont = r["continuing_events"]
    assert [e["title"] for e in cont] == ["carry", "edge"]  # importance order
    assert cont[0]["sources_in_period"] == 2 and cont[0]["last_source_published_at"].startswith("2026-03-13T08:00")
    assert cont[0]["event_date"].startswith("2026-03-08") and cont[0]["importance_score"] == 90  # unchanged
    assert "2 olay bu dönemde yeni kaynak aldı" in r["executive_summary"]


def test_explicit_window_and_filters_apply(client, session_factory):
    _add(session_factory, _ev("carry", 8, [9], score=60), _ev("low", 8, [9], score=20))
    r = client.get("/api/report/weekly?date_from=2026-03-09&date_to=2026-03-09&min_score=50").json()
    assert [e["title"] for e in r["continuing_events"]] == ["carry"]
    # source after date_to does not count
    assert client.get("/api/report/weekly?date_from=2026-03-01&date_to=2026-03-07").json()["continuing_events"] == []


def test_no_window_no_continuing(client, session_factory):
    _add(session_factory, _ev("carry", 8, [9]))
    r = client.get("/api/report/weekly?period=all").json()
    assert r["continuing_events"] == [] and [e["title"] for e in r["events"]] == ["carry"]
    assert "yeni kaynak aldı" not in r["executive_summary"]
