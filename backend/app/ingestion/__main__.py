"""CLI:  python -m app.ingestion [--providers sec_edgar,eia] [--days 14] [--force]

Kasıtlı olarak HTTP endpoint'i yoktur: tarayıcıdan tetiklenen toplama, kota/limit aşımına yol açabilir.
"""
import argparse
import logging

from ..config import settings
from ..db import SessionLocal, engine, ensure_columns
from ..indicators import backfill_from_raw
from ..models import Base
from .runner import build_adapters, make_http_factory, run_all


def main() -> int:
    ap = argparse.ArgumentParser(description="Canlı veri kaynaklarından toplama")
    ap.add_argument("--providers", help="virgülle: sec_edgar,eia,official_rss,finnhub,alpha_vantage,gdelt,gnews (varsayılan: hepsi)")
    ap.add_argument("--days", type=int, default=settings.ingest_lookback_days)
    ap.add_argument("--force", action="store_true", help="en az-aralık korumasını atla (kotaya dikkat)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    Base.metadata.create_all(engine)
    ensure_columns(engine)
    with SessionLocal() as _db:
        backfill_from_raw(_db)  # M2.7: ağsız, idempotent
    only = set(args.providers.split(",")) if args.providers else None
    adapters = build_adapters(settings, make_http_factory(settings.http_timeout_seconds))
    with SessionLocal() as db:
        reports = run_all(db, adapters, days=args.days, force=args.force, only=only)
    for r in reports:
        print(f"{r.provider:14} {r.status:15} alınan={r.fetched} yeni_ham={r.new_raw} eklenen={r.attached} "
              f"yeni_olay={r.new_events} tekrar={r.duplicates} atlanan={r.skipped}"
              + (f"  | {r.message}" if r.message else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
