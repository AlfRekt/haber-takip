"""M4.2 — source-level freshness: single config, status rule, API fields. Temporary DB only; no network/model."""
from datetime import UTC, datetime, timedelta, timezone

import pytest

from app.config import settings
from app.ingestion.runner import build_adapters
from app.ingestion.schedule import SCHEDULE, freshness, to_utc_naive
from app.models import IngestionRun

NOW = datetime(2026, 11, 27, 12, 0, 0)  # naive = UTC


def fr(last_success=None, attempt="ok", stale_h=48, configured=True, now=NOW):
    return freshness(configured=configured, last_success_at=last_success, last_attempt_status=attempt,
                     stale_after_h=stale_h, now=now)


def test_exactly_at_threshold_is_fresh_and_just_over_is_stale():
    assert fr(NOW - timedelta(hours=48)) == "fresh"
    assert fr(NOW - timedelta(hours=48, seconds=1)) == "stale"


def test_never_run_and_disabled():
    assert fr(None, attempt=None) == "never_run"
    assert fr(None, attempt=None, configured=False) == "disabled"
    assert fr(NOW - timedelta(days=30), configured=False) == "disabled"  # off is not stale


@pytest.mark.parametrize("status", ["error", "rate_limited", "quota_exceeded", "auth_error", "unavailable"])
def test_latest_attempt_error_is_failing_even_with_recent_success(status):
    assert fr(NOW - timedelta(minutes=5), attempt=status) == "failing"
    assert fr(None, attempt=status) == "failing"


def test_partial_counts_as_success_and_no_threshold_never_goes_stale():
    assert fr(NOW - timedelta(hours=1), attempt="partial") == "fresh"
    assert fr(NOW - timedelta(days=365), stale_h=None) == "fresh"


def test_timezone_naive_and_aware_are_compared_in_utc():
    istanbul = timezone(timedelta(hours=3))
    assert to_utc_naive(datetime(2026, 11, 27, 15, 0, tzinfo=istanbul)) == datetime(2026, 11, 27, 12, 0)
    assert to_utc_naive(NOW) == NOW
    # aware now (+03:00) 48h after a naive-UTC success: exactly at threshold -> fresh; one second later -> stale
    aware_now = datetime(2026, 11, 29, 15, 0, tzinfo=istanbul)
    assert fr(NOW, now=aware_now) == "fresh"
    assert fr(NOW, now=aware_now + timedelta(seconds=1)) == "stale"
    assert fr(NOW.replace(tzinfo=UTC), now=NOW + timedelta(hours=49)) == "stale"


def test_every_registered_adapter_has_a_schedule_and_interval_comes_from_it():
    adapters = build_adapters(settings, http_factory=None)
    assert {a.name for a in adapters} == set(SCHEDULE)
    for a in adapters:
        assert a.min_run_interval_minutes == SCHEDULE[a.name].min_interval_min
    # values mirror docs/DATA_SOURCES.md "M4.1" table
    assert {k: (v.min_interval_min, v.stale_after_h) for k, v in SCHEDULE.items()} == {
        "sec_edgar": (60, 48), "eia": (360, 192), "official_rss": (60, 48), "finnhub": (60, 48),
        "gnews": (360, 36), "alpha_vantage": (240, None), "gdelt": (60, None),
        "house_fd_index": (1440, 72), "house_fd_pdf": (360, 72), "alpaca": (60, 24), "npr": (60, 24),
    }


def _run(s, provider, status, finished, message=""):
    s.add(IngestionRun(provider=provider, started_at=finished, finished_at=finished, status=status, message=message))


def test_status_endpoint_reports_freshness_last_success_and_last_error(api, session_factory, monkeypatch):
    monkeypatch.setattr(settings, "sec_user_agent", "Test test@example.com")
    monkeypatch.setattr(settings, "eia_api_key", "K")
    monkeypatch.setattr(settings, "finnhub_api_key", "K")
    monkeypatch.setattr(settings, "official_rss_enabled", True)
    monkeypatch.setattr(settings, "alpha_vantage_api_key", None)
    with session_factory() as s:
        _run(s, "sec_edgar", "ok", NOW - timedelta(hours=49))                        # stale
        _run(s, "eia", "ok", NOW - timedelta(hours=1))
        _run(s, "eia", "rate_limited", NOW - timedelta(minutes=30), "rate limit")    # failing
        _run(s, "finnhub", "error", NOW - timedelta(hours=3), "eski hata")
        _run(s, "finnhub", "ok", NOW - timedelta(hours=2))
        _run(s, "finnhub", "skipped_recent", NOW - timedelta(minutes=1))            # not an attempt -> fresh
        s.commit()
    by = {x["name"]: x for x in api.get("/api/sources/status", params={"now": "2026-11-27T15:00:00+03:00"}).json()}
    assert by["sec_edgar"]["freshness"] == "stale" and by["sec_edgar"]["stale_after_hours"] == 48
    assert by["sec_edgar"]["last_success_at"] == "2026-11-25T11:00:00" and by["sec_edgar"]["last_error_at"] is None
    assert by["eia"]["freshness"] == "failing" and by["eia"]["last_error_message"] == "rate limit"
    assert by["eia"]["last_error_at"] == "2026-11-27T11:30:00" and by["eia"]["last_success_at"] == "2026-11-27T11:00:00"
    assert by["finnhub"]["freshness"] == "fresh" and by["finnhub"]["last_error_message"] == "eski hata"
    assert by["official_rss"]["freshness"] == "never_run" and by["official_rss"]["last_success_at"] is None
    assert by["alpha_vantage"]["freshness"] == "disabled" and by["alpha_vantage"]["stale_after_hours"] is None
