"""Single-run lock for collection (M10.12).

The scheduled task (`--due`) and a manual run must not write to the database at the same time: both would read
the same "last run" rows, fetch the same items and race on raw_records/events. A lock FILE is created with an
exclusive create (O_CREAT|O_EXCL), so two processes cannot both get it.

* A second run does not wait and does not write: it exits with code 3 and a Turkish message (the next scheduled
  tick tries again).
* A crashed run can leave the file behind. It is treated as stale only after `stale_after` (default 3 h, far
  longer than any real run). The owner's process is NOT probed: on Windows `os.kill(pid, 0)` would terminate it.
* The file holds only the pid and the start time (UTC). No settings, keys or paths are written to it.
"""
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

DEFAULT_STALE_AFTER = timedelta(hours=3)
LOCKED_EXIT_CODE = 3


class IngestLocked(RuntimeError):
    pass


def _now() -> datetime:
    return datetime.now(UTC)


class IngestLock:
    def __init__(self, path: str | Path, *, stale_after: timedelta = DEFAULT_STALE_AFTER, now_fn=_now):
        self.path = Path(path)
        self.stale_after = stale_after
        self.now_fn = now_fn
        self.held = False
        self.replaced_stale = False

    def _started_at(self) -> datetime | None:
        try:
            text = self.path.read_text(encoding="utf-8")
        except OSError:
            return None
        for line in text.splitlines():
            if line.startswith("started_at="):
                try:
                    return datetime.fromisoformat(line.split("=", 1)[1].strip())
                except ValueError:
                    return None
        return None

    def _create(self) -> bool:
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            return False
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(f"pid={os.getpid()}\nstarted_at={self.now_fn().isoformat()}\n")
        return True

    def acquire(self) -> None:
        if self._create():
            self.held = True
            return
        started = self._started_at()
        # Unreadable/garbled file: fall back to the file's own modification time.
        if started is None:
            try:
                started = datetime.fromtimestamp(self.path.stat().st_mtime, UTC)
            except OSError:  # removed in the meantime: try once more
                started = None
        if started is not None and self.now_fn() - started <= self.stale_after:
            raise IngestLocked(
                f"Başka bir toplama çalışıyor (başlangıç {started:%Y-%m-%d %H:%M} UTC). Bu çalıştırma hiçbir şey yazmadı; "
                f"sonraki zamanlanmış çalıştırma yeniden dener. Takılı kaldığından eminseniz '{self.path.name}' dosyasını silin.")
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass
        if not self._create():  # another process took it between unlink and create
            raise IngestLocked("Başka bir toplama az önce başladı. Bu çalıştırma hiçbir şey yazmadı.")
        self.held = True
        self.replaced_stale = started is not None

    def release(self) -> None:
        if self.held:
            try:
                self.path.unlink()
            except FileNotFoundError:
                pass
            self.held = False

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *exc):
        self.release()
        return False
