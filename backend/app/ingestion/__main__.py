"""CLI:  python -m app.ingestion [--providers sec_edgar,eia] [--days 14] [--force | --due]

--due (M4.3, zamanlayıcı için): yalnızca aralığı dolmuş kaynakları çalıştırır; herhangi bir kaynak
hata verirse çıkış kodu 1, aksi halde 0.

M10.12: aynı anda yalnız bir toplama çalışır (kilit dosyası `ingest.lock`). Başka bir toplama sürerken
çalıştırılırsa hiçbir şey yazmadan çıkış kodu 3 döner.

Kasıtlı olarak HTTP endpoint'i yoktur: tarayıcıdan tetiklenen toplama, kota/limit aşımına yol açabilir.
"""
import argparse
import logging

from ..config import settings
from ..db import SessionLocal, engine, ensure_columns
from ..indicators import backfill_from_raw
from ..models import Base
from .house_ptr_pdf import apply_pdf_limit
from .lock import LOCKED_EXIT_CODE, IngestLock, IngestLocked
from .runner import build_adapters, failures, make_http_factory, run_all, run_due


def main() -> int:
    ap = argparse.ArgumentParser(description="Canlı veri kaynaklarından toplama")
    ap.add_argument("--providers", help="virgülle: sec_edgar,eia,official_rss,finnhub,alpha_vantage,gdelt,gnews,alpaca,house_fd_index,house_fd_pdf (varsayılan: hepsi)")
    ap.add_argument("--days", type=int, default=settings.ingest_lookback_days)
    ap.add_argument("--limit", type=int, help="house_fd_pdf: bu çalıştırmada en çok N PDF (ayar ve kod tavanını aşamaz)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--force", action="store_true", help="en az-aralık korumasını atla (kotaya dikkat)")
    mode.add_argument("--due", action="store_true", help="yalnızca aralığı dolmuş kaynaklar (zamanlanmış görev)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    lock = IngestLock(settings.ingest_lock_path)
    try:
        lock.acquire()
    except IngestLocked as e:
        print(f"KİLİTLİ: {e}")
        return LOCKED_EXIT_CODE
    if lock.replaced_stale:
        logging.warning("Eski (takılı kalmış) toplama kilidi devralındı.")
    try:
        return _run(args)
    finally:
        lock.release()


def _run(args) -> int:
    Base.metadata.create_all(engine)
    ensure_columns(engine)
    with SessionLocal() as _db:
        backfill_from_raw(_db)  # M2.7: ağsız, idempotent
    only = set(args.providers.split(",")) if args.providers else None
    adapters = build_adapters(settings, make_http_factory(settings.http_timeout_seconds))
    if args.limit is not None:
        apply_pdf_limit(adapters, args.limit)
    with SessionLocal() as db:
        if args.due:
            adapters = [a for a in adapters if not only or a.name in only]
            reports = run_due(db, adapters, days=args.days)
        else:
            reports = run_all(db, adapters, days=args.days, force=args.force, only=only)
    for r in reports:
        print(f"{r.provider:14} {r.status:15} alınan={r.fetched} yeni_ham={r.new_raw} eklenen={r.attached} "
              f"yeni_olay={r.new_events} tekrar={r.duplicates} atlanan={r.skipped}"
              + (f"  | {r.message}" if r.message else ""))
    if args.due:
        n = {s: sum(r.status == s for r in reports) for s in ("not_due", "disabled")}
        failed = failures(reports)
        print(f"Özet: çalışan={len(reports) - n['not_due'] - n['disabled']} zamanı_gelmemiş={n['not_due']} "
              f"kapalı={n['disabled']} hatalı={len(failed)}")
        return 1 if failed else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
