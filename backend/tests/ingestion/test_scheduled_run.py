"""M4.3: scheduled (--due) collection. Fake adapters only; no network."""
from datetime import timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from app.ingestion import gnews
from app.ingestion.base import RawRecord, SourceAdapter
from app.ingestion.runner import failures, run_due
from app.models import IngestionRun, RawRecord as RawRow

from .helpers import NOW


class Fake(SourceAdapter):
    """name 'sec_edgar' -> 60 min interval from schedule.SCHEDULE."""
    name, display_name, terms_url = "sec_edgar", "Fake SEC", "https://x.example"

    def __init__(self, fail=False):
        super().__init__()
        self.fail, self.calls = fail, 0

    def is_configured(self): return True

    def fetch(self, window):
        self.calls += 1
        if self.fail:
            raise RuntimeError("boom")
        return [RawRecord(self.name, "id1", NOW, {})]

    def normalize(self, raw): return None


class Broken(Fake):
    name = "eia"  # 360 min interval

    def __init__(self): super().__init__(fail=True)


@pytest.fixture()
def db(session_factory):
    with session_factory() as s:
        yield s


def runs(db):
    return db.scalar(select(func.count()).select_from(IngestionRun))


def at(minutes):
    return lambda: NOW + timedelta(minutes=minutes)


def test_not_due_source_is_skipped_without_fetch_or_run_row(db):
    a = Fake()
    (r,) = run_due(db, [a], now_fn=at(0))
    assert r.status == "ok" and a.calls == 1 and runs(db) == 1
    (r,) = run_due(db, [a], now_fn=at(59))
    assert r.status == "not_due" and a.calls == 1 and runs(db) == 1
    (r,) = run_due(db, [a], now_fn=at(60))  # exactly at the interval -> due
    assert r.status == "ok" and a.calls == 2


def test_one_failure_does_not_stop_others_and_is_recorded(db):
    good, bad = Fake(), Broken()
    reports = run_due(db, [bad, good], now_fn=at(0))
    assert [r.status for r in reports] == ["error", "ok"] and good.calls == 1
    assert [r.provider for r in failures(reports)] == ["eia"]
    assert {(r.provider, r.status) for r in db.scalars(select(IngestionRun))} == {("eia", "error"), ("sec_edgar", "ok")}
    # a failed source waits its interval too (no retry storm on every tick)
    (r,) = run_due(db, [bad], now_fn=at(60))
    assert r.status == "not_due" and bad.calls == 1


def test_two_consecutive_runs_are_idempotent(db):
    a = Fake()
    run_due(db, [a], now_fn=at(0))
    before = (runs(db), db.scalar(select(func.count()).select_from(RawRow)))
    reports = run_due(db, [a], now_fn=at(0))
    assert [r.status for r in reports] == ["not_due"] and not failures(reports)
    assert (runs(db), db.scalar(select(func.count()).select_from(RawRow))) == before
    run_due(db, [a], now_fn=at(61))  # due again: same record is a duplicate, not a new raw row
    assert db.scalar(select(func.count()).select_from(RawRow)) == before[1]


def test_disabled_gnews_stays_off(db):
    off = gnews.build(SimpleNamespace(gnews_enabled=False, gnews_api_key="k"), http_factory=None)
    (r,) = run_due(db, [off], now_fn=at(0))
    assert r.status == "disabled" and runs(db) == 0 and not failures([r])
