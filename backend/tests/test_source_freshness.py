"""M4 — olay bazında 'Kaynağın son alınma zamanı' (`source_last_ingested_at`).

Değer YALNIZCA bağlı kaynakların `ingested_at` alanlarının en yenisidir; yayın tarihi (`published_at`) ve olay tarihi (`event_date`) ayrı kalır.
Kaynak yoksa None döner (tahmin edilmez). Gerçek veri kaynağı/ağ/model yok; yalnızca bellek içi veritabanı."""
from datetime import datetime

from app.models import Event


def _event_with_sources(session_factory, min_sources=2):
    with session_factory() as s:
        for e in s.query(Event).all():
            if len(e.sources) >= min_sources:
                return e.id
    raise AssertionError("tohum veride yeterli kaynaklı olay yok")


def test_latest_ingested_is_the_max_of_source_ingested_at_and_separate_from_published_and_event_date(api, session_factory):
    eid = _event_with_sources(session_factory)
    t = [datetime(2026, 10, 1, 8, 0, 0), datetime(2026, 10, 5, 17, 30, 0), datetime(2026, 10, 3, 9, 15, 0)]
    with session_factory() as s:
        e = s.get(Event, eid)
        for src, when in zip(e.sources, t * 3):
            src.ingested_at = when
        expected = max(src.ingested_at for src in e.sources)
        s.commit()
    listed = next(x for x in api.get("/api/events").json() if x["id"] == eid)
    for body in (listed, api.get(f"/api/events/{eid}").json()):
        assert body["source_last_ingested_at"] == expected.isoformat()
        assert body["source_last_ingested_at"] != body["event_date"]  # ayrı alan: olay tarihi değil
        assert body["published_at"] != body["source_last_ingested_at"]  # ayrı alan: yayın tarihi değil


def test_latest_ingested_ignores_published_dates_even_when_they_are_newer(api, session_factory):
    eid = _event_with_sources(session_factory)
    with session_factory() as s:
        e = s.get(Event, eid)
        for src in e.sources:
            src.ingested_at = datetime(2026, 10, 2, 12, 0, 0)
            src.published_at = datetime(2026, 12, 31, 23, 0, 0)  # alınma zamanından SONRA (yalnızca test girdisi)
            src.published_at_estimated = False
        s.commit()
    body = api.get(f"/api/events/{eid}").json()
    assert body["source_last_ingested_at"] == "2026-10-02T12:00:00"  # yayın tarihinden türetilmez


def test_event_without_sources_has_no_latest_ingested_and_none_is_invented(api, session_factory):
    eid = _event_with_sources(session_factory, min_sources=1)
    with session_factory() as s:
        e = s.get(Event, eid)
        e.sources.clear()
        s.commit()
    body = api.get(f"/api/events/{eid}").json()
    assert body["source_count"] == 0 and body["source_last_ingested_at"] is None
    listed = next(x for x in api.get("/api/events").json() if x["id"] == eid)
    assert listed["source_last_ingested_at"] is None


def test_field_is_present_for_every_listed_event_and_in_the_weekly_report(api):
    events = api.get("/api/events").json()
    assert events and all("source_last_ingested_at" in e for e in events)
    assert all(e["source_last_ingested_at"] is not None for e in events if e["source_count"] > 0)  # tohum kaynakların ingested_at değeri vardır
    weekly = api.get("/api/report/weekly").json()
    assert weekly["events"] and all("source_last_ingested_at" in e for e in weekly["events"])


def test_existing_date_fields_and_source_ingested_at_are_unchanged(api):
    eid = api.get("/api/events").json()[0]["id"]
    d = api.get(f"/api/events/{eid}").json()
    assert {"event_date", "event_date_precision", "published_at"} <= set(d)
    assert all("ingested_at" in s for s in d["sources"])
