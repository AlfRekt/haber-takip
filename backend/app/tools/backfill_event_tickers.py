"""M5.6: fill `Event.tickers` for existing events that have none.

    python -m app.tools.backfill_event_tickers            # dry run: count + examples, writes nothing
    python -m app.tools.backfill_event_tickers --apply    # backs up the SQLite DB first, then writes

Rules, in order (no text, title or name-similarity inference, no external lookup):
1. The event's own structured data: each source's stored raw record is re-normalized by its adapter and the
   candidate's `tickers` (request symbol, CIK->watchlist, feed owner...) are taken, exactly as live ingestion would.
2. Otherwise the M5.5 rule A: exact canonical watchlist name + strong source (basis "watchlist_canonical_name").
Only events with empty `tickers` are touched, so a re-run changes nothing.
"""
import argparse
import sqlite3
from datetime import datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..congress_match import TICKER_BASIS, canonical_name_tickers
from ..grouping_service import merge_tickers
from ..models import Event, RawRecord

DEFAULT_BACKUP_DIR = Path(r"C:\Users\Alf\HaberTakip-backups")


def _structured(db: Session, event: Event, adapters: dict) -> list[tuple[str, str]]:
    found = []
    for s in event.sources:
        adapter = adapters.get(s.provider)
        if adapter is None or not s.external_id or not hasattr(adapter, "normalize"):
            continue
        raw = db.scalar(select(RawRecord).where(RawRecord.provider == s.provider, RawRecord.provider_id == s.external_id))
        if raw is None:
            continue
        cand = adapter.normalize(raw)
        if cand is not None:
            found += cand.tickers
    return found


def plan(db: Session, adapters: dict) -> list[tuple[Event, list[dict]]]:
    changes = []
    for event in db.scalars(select(Event).order_by(Event.id)):
        if event.tickers:
            continue
        pairs = _structured(db, event, adapters)
        if not pairs:
            pairs = [(t, TICKER_BASIS) for t in canonical_name_tickers(event)[0]]
        if pairs:
            changes.append((event, merge_tickers([], pairs)))
    return changes


def backup_sqlite(db_path: str, backup_dir: Path, label: str = "pre-m56-backfill") -> Path:
    backup_dir.mkdir(parents=True, exist_ok=True)
    dest = backup_dir / f"haber_takip.{label}.{datetime.now():%Y%m%d-%H%M%S}.db"
    src, dst = sqlite3.connect(db_path), sqlite3.connect(dest)
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
    return dest


def main(argv=None) -> int:
    from ..config import settings
    from ..db import SessionLocal, engine, ensure_columns
    from ..ingestion.runner import build_adapters

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="write changes (after a DB backup)")
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    args = ap.parse_args(argv)

    if args.apply:  # backup before any schema change or write
        if engine.url.get_backend_name() != "sqlite":
            raise SystemExit("--apply: automatic backup supports SQLite only; back up the database manually first.")
        print("Yedek:", backup_sqlite(engine.url.database, args.backup_dir))
    ensure_columns(engine)
    adapters = {a.name: a for a in build_adapters(settings, None)}
    with SessionLocal() as db:
        changes = plan(db, adapters)
        print(f"Değişecek olay: {len(changes)}")
        for event, tickers in changes[:10]:
            print(f"  #{event.id} {event.title[:70]!r} -> " + ", ".join(f"{t['ticker']} ({t['basis']})" for t in tickers))
        if args.apply:
            for event, tickers in changes:
                event.tickers = tickers
            db.commit()
            print("Yazıldı.")
        else:
            print("Dry run: hiçbir şey yazılmadı (--apply ile yazılır).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
