"""M10.43: mevcut olayların başlığını en güçlü kaynağın başlığına çeker (`headline.retitle`, canlı yol ile aynı kural).

    python -m app.tools.retitle_events              # dry run (varsayılan): eski -> yeni başlık listesi, salt okunur
    python -m app.tools.retitle_events --apply      # SQLite yedeği alır, sonra yazar
    python -m app.tools.retitle_events --db PATH    # başka bir SQLite dosyası (ör. kopya)

Yalnız canlı (DEMO olmayan) `kind=event` olaylar. Yalnız `title` (ve başlığın tekrarı olan `summary`) yazılır; puan, doğrulama,
tür ve gruplama alanlarına dokunulmaz. İdempotent: ikinci --apply 0 değişiklik bulur.
"""
import argparse
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from ..headline import best_source
from ..models import Event, EventAnalysisRow as EventAnalysis
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite


def plan(db: Session) -> list[tuple[Event, object]]:
    """(olay, seçilen kaynak) — yalnız başlığı değişecek olaylar."""
    out = []
    for e in db.scalars(select(Event).where(Event.kind == "event", Event.is_demo.is_(False)).order_by(Event.id)):
        best = best_source(e.sources, e.title)
        if best is not None and best.title != e.title:
            out.append((e, best))
    return out


def main(argv=None) -> int:
    from ..db import engine as default_engine
    from ..headline import retitle

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="yaz (önce SQLite yedeği)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    ap.add_argument("--show", type=int, nargs="*", default=[], help="yalnız bu olayların ayrıntısı (kimlik listesi)")
    args = ap.parse_args(argv)

    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")
    if args.apply:
        print("Yedek:", backup_sqlite(path, args.backup_dir, "pre-m1043-retitle"))
        engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    else:  # salt okunur: yanlışlıkla bile yazamaz
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
    with Session(engine) as db:
        changes = plan(db)
        analysed = set(db.scalars(select(EventAnalysis.event_id).distinct()))
        by_rule = [e.id for e, s in changes if s.attached_by_rule]
        print(f"Değişecek olay: {len(changes)} | özeti de değişecek (özet = başlık): "
              f"{sum((e.summary or '').strip() == (e.title or '').strip() for e, _ in changes)} | "
              f"önbellekli YZ analizi olan (yeniden üretilir): {sum(e.id in analysed for e, _ in changes)}")
        print(f"Kontrol edin: seçilen başlık kuralla (şirket/tür/tarih) eklenmiş bir kaynaktan ({len(by_rule)}): {by_rule}")
        for e, s in changes:
            if args.show and e.id not in args.show:
                continue
            print(f"  #{e.id:<5} [{s.source_type}/{s.publisher}{', kural' if s.attached_by_rule else ''}]\n"
                  f"         eski: {e.title}\n         yeni: {s.title}")
        if args.apply:
            n = sum(retitle(e) for e, _ in changes)
            db.commit()
            print(f"Yazıldı: {n} olay.")
        else:
            db.rollback()
            print("Dry run: hiçbir şey yazılmadı (--apply ile yazılır).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
