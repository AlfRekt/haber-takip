"""Per-source collection interval and staleness threshold (M4.2) — the SINGLE place these values live.

Values mirror the table in docs/DATA_SOURCES.md, section "M4.1 — Kaynak ritmi ve bayatlık eşikleri". Change both together.
Key = adapter `name` (same as `ingestion_runs.provider`).

Freshness rule (`freshness()`), evaluated in this order:
  1. adapter not configured                      -> "disabled"   (off is not stale)
  2. latest real attempt is an error status      -> "failing"    (skipped_recent/disabled are not attempts)
  3. no successful (ok/partial) run ever         -> "never_run"
  4. now - last success  >  stale_after          -> "stale"      (exactly at the threshold is still fresh)
  5. otherwise, or no threshold for this source  -> "fresh"
The age is of the last COLLECTION (finished_at of the run), never of an article's publication date.
"""
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class SourceSchedule:
    min_interval_min: int
    stale_after_h: int | None  # None: no staleness warning (source is effectively unusable today)


SCHEDULE: dict[str, SourceSchedule] = {
    "sec_edgar": SourceSchedule(60, 48),
    "eia": SourceSchedule(360, 192),
    "official_rss": SourceSchedule(60, 48),
    "finnhub": SourceSchedule(60, 48),
    "gnews": SourceSchedule(360, 36),
    "alpaca": SourceSchedule(60, 24),  # M9.1: one request/run, 200/min limit; ~15 min delay on Basic
    "npr": SourceSchedule(60, 24),  # M10.29: 4 section feeds, ~10 items each, several stories a day
    "alpha_vantage": SourceSchedule(240, None),
    "gdelt": SourceSchedule(60, None),
    "house_fd_index": SourceSchedule(1440, 72),  # index updated ~daily; 72h tolerates a weekend gap
    "house_fd_pdf": SourceSchedule(360, 72),  # <=10 PDFs per run, 4 runs/day: keeps up with ~1.5 new PTRs/day + backlog
}
DEFAULT_MIN_INTERVAL_MIN = 15  # adapters not in SCHEDULE (tests, new sources before review)

SUCCESS_STATUSES = ("ok", "partial")
NON_ATTEMPT_STATUSES = ("disabled", "skipped_recent")  # everything else that is not a success is a failure


def to_utc_naive(dt: datetime) -> datetime:
    """Naive values are already UTC (DB convention); aware values are converted to UTC."""
    return dt if dt.tzinfo is None else dt.astimezone(UTC).replace(tzinfo=None)


def freshness(*, configured: bool, last_success_at: datetime | None, last_attempt_status: str | None,
              stale_after_h: int | None, now: datetime) -> str:
    if not configured:
        return "disabled"
    if last_attempt_status is not None and last_attempt_status not in SUCCESS_STATUSES:
        return "failing"
    if last_success_at is None:
        return "never_run"
    if stale_after_h is not None and to_utc_naive(now) - to_utc_naive(last_success_at) > timedelta(hours=stale_after_h):
        return "stale"
    return "fresh"
