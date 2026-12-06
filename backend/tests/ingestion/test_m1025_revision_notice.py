"""M10.25: gösterge revizyon bildirimi (`GET /api/indicators/revisions`). Ağ yok; EIA yanıtları elle yazılmış taklitlerdir."""
from datetime import timedelta

from fastapi.testclient import TestClient

from app.db import get_db
from app.main import create_app
from app.routers.indicators import recent_revisions

from .test_m27_revisions import P_NEW, T0, T1, eia_body, live_db, rows, run  # noqa: F401 (fixture)


def test_revision_is_listed_with_old_and_new_value_and_event_link(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    assert recent_revisions(live_db, 7, now=T1) == []  # ilk alınan değerler revizyon değildir
    run(live_db, eia_body(rows=rows(new="424000")), T1)
    (r,) = recent_revisions(live_db, 7, now=T1)
    assert (r.series_id, r.period, r.previous_value, r.value, r.difference) == ("WCESTUS1", P_NEW, "424134", "424000", "-134")
    assert r.series_title == "ABD ham petrol stokları (SPR hariç)" and r.units == "MBBL" and r.change_kind == "value"
    assert r.detected_at == T1 and r.event_id is not None and r.is_demo is False


def test_window_excludes_older_revisions(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    run(live_db, eia_body(rows=rows(new="424000")), T1)
    assert recent_revisions(live_db, 7, now=T1 + timedelta(days=8)) == []
    assert len(recent_revisions(live_db, 30, now=T1 + timedelta(days=8))) == 1


def test_unit_change_has_no_difference_and_is_flagged(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    run(live_db, eia_body(rows=rows(units="MMBBL")), T1)
    revs = recent_revisions(live_db, 7, now=T1)
    assert revs and all(r.difference is None and r.data_quality == "unit_changed" for r in revs)


def test_api_validates_days_and_returns_empty_list(session_factory):
    app = create_app()

    def override():
        with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override
    c = TestClient(app)
    assert c.get("/api/indicators/revisions").json() == []
    assert c.get("/api/indicators/revisions?days=0").status_code == 422
    assert c.get("/api/indicators/revisions?days=91").status_code == 422
