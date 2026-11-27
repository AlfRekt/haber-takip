from types import SimpleNamespace as S

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import create_app
from app.scoring import WEIGHTS, score
from app.seed import seed_demo
from app.verification import verify


def src(pub="A", stype="news", wire=None, contradicts=False):
    return S(publisher=pub, source_type=stype, wire_origin=wire, contradicts=contradicts)


# --- doğrulama ---
def test_no_sources_unverified():
    assert verify([]).status == "unverified"


def test_primary_source_confirms():
    assert verify([src(stype="primary_filing")]).status == "confirmed_by_primary_source"


def test_wire_copies_are_not_independent():
    v = verify([src("A", wire="ajans"), src("B", wire="ajans"), src("C", wire="ajans")])
    assert v.status == "single_source"
    assert v.independent_sources == 1


def test_two_independent_origins_corroborated():
    v = verify([src("A", wire="ajans1"), src("B", wire="ajans2")])
    assert v.status == "corroborated"


def test_contradiction_is_disputed_even_with_primary():
    assert verify([src(stype="regulator"), src("B", contradicts=True)]).status == "disputed"


# --- puanlama ---
def test_weights_sum_to_one():
    assert sum(w for w, _ in WEIGHTS.values()) == pytest.approx(1.0)


def test_score_bounds_and_explainable():
    total, factors = score({k: 1.0 for k in WEIGHTS})
    assert total == 100.0
    assert len(factors) == len(WEIGHTS)
    assert sum(f["points"] for f in factors) == pytest.approx(total)
    assert score({"financial_magnitude": 5})[0] == 30.0  # 1'e kırpılır
    assert score({})[0] == 0.0


# --- API ---
def test_test_sessions_get_their_own_dbapi_connection(session_factory):
    # Regression (HABA-6): an open test session and the TestClient worker thread must not share one sqlite3 connection.
    with session_factory() as a, session_factory() as b:
        assert a.connection().connection.dbapi_connection is not b.connection().connection.dbapi_connection


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    with Session() as s:
        seed_demo(s)
        seed_demo(s)  # idempotent olmalı

    app = create_app()

    def override():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = override
    return TestClient(app)  # lifespan çalıştırılmaz (with kullanılmadı)


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_seed_idempotent_and_demo_labeled(client):
    events = client.get("/api/events").json()
    assert len(events) == 5
    assert all(e["is_demo"] and e["title"].startswith("[DEMO]") for e in events)


def test_events_sorted_by_importance(client):
    scores = [e["importance_score"] for e in client.get("/api/events").json()]
    assert scores == sorted(scores, reverse=True)


def test_filter_category_and_invalid(client):
    assert {e["category"] for e in client.get("/api/events?category=macro").json()} == {"macro"}
    assert client.get("/api/events?category=bogus").status_code == 422


def test_detail_has_sources_and_reasons(client):
    eid = client.get("/api/events").json()[0]["id"]
    d = client.get(f"/api/events/{eid}").json()
    assert d["sources"] and d["score_factors"] and d["verification_reason"]
    assert all(s["is_demo"] for s in d["sources"])


def test_wire_event_is_single_source(client):
    ev = next(e for e in client.get("/api/events").json() if "Bulut" in e["title"])
    d = client.get(f"/api/events/{ev['id']}").json()
    assert d["source_count"] == 3
    assert d["verification_status"] == "single_source"


def test_disputed_event(client):
    ev = next(e for e in client.get("/api/events").json() if "ihracat" in e["title"])
    assert ev["verification_status"] == "disputed"


def test_404(client):
    assert client.get("/api/events/9999").status_code == 404


def test_weekly_report_marked_demo(client):
    r = client.get("/api/report/weekly").json()
    assert r["is_demo"] is True
    assert r["executive_summary"].startswith("DEMO")
    assert len(r["events"]) == 5
