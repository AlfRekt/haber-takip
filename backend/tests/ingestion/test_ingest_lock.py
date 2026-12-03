"""M10.12: one collection at a time (scheduled --due vs manual run)."""
import sys
from datetime import UTC, datetime, timedelta

import pytest

from app.ingestion import __main__ as cli
from app.ingestion.lock import LOCKED_EXIT_CODE, IngestLock, IngestLocked

T0 = datetime(2026, 12, 3, 10, 0, tzinfo=UTC)


def clock(t):
    return lambda: t


def test_second_lock_is_refused_and_first_is_untouched(tmp_path):
    p = tmp_path / "ingest.lock"
    with IngestLock(p, now_fn=clock(T0)):
        content = p.read_text(encoding="utf-8")
        with pytest.raises(IngestLocked, match="Başka bir toplama çalışıyor"):
            IngestLock(p, now_fn=clock(T0 + timedelta(minutes=5))).acquire()
        assert p.read_text(encoding="utf-8") == content  # the refused run did not overwrite it
    assert not p.exists()  # released


def test_lock_file_holds_only_pid_and_start_time(tmp_path):
    p = tmp_path / "ingest.lock"
    with IngestLock(p, now_fn=clock(T0)):
        keys = [line.split("=", 1)[0] for line in p.read_text(encoding="utf-8").splitlines()]
    assert keys == ["pid", "started_at"]


def test_lock_is_released_on_error(tmp_path):
    p = tmp_path / "ingest.lock"
    with pytest.raises(ValueError):
        with IngestLock(p, now_fn=clock(T0)):
            raise ValueError("boom")
    assert not p.exists()


def test_stale_lock_is_taken_over_only_after_threshold(tmp_path):
    p = tmp_path / "ingest.lock"
    IngestLock(p, now_fn=clock(T0)).acquire()  # "crashed" run: never released
    with pytest.raises(IngestLocked):
        IngestLock(p, now_fn=clock(T0 + timedelta(hours=3))).acquire()  # exactly at the threshold: still held
    later = IngestLock(p, now_fn=clock(T0 + timedelta(hours=3, minutes=1)))
    later.acquire()
    assert later.held and later.replaced_stale
    later.release()
    assert not p.exists()


def test_garbled_lock_uses_file_time(tmp_path):
    p = tmp_path / "ingest.lock"
    p.write_text("garbage", encoding="utf-8")
    with pytest.raises(IngestLocked):  # file was just written: fresh
        IngestLock(p).acquire()


def test_cli_exits_3_without_running_when_locked(tmp_path, monkeypatch, capsys):
    p = tmp_path / "ingest.lock"
    monkeypatch.setattr(cli.settings, "ingest_lock_path", str(p))
    ran = []
    monkeypatch.setattr(cli, "_run", lambda args: ran.append(args) or 0)
    monkeypatch.setattr(sys, "argv", ["app.ingestion", "--due"])
    with IngestLock(p):
        assert cli.main() == LOCKED_EXIT_CODE
    assert ran == []
    assert "KİLİTLİ" in capsys.readouterr().out
    assert cli.main() == 0 and len(ran) == 1  # free again: runs, and releases
    assert not p.exists()
