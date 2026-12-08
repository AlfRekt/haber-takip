"""M10.37: daha önce ATLANAN ham kayıtları güncel kurallarla yeniden değerlendirir (ağ isteği yok).

    python -m app.tools.renormalize_skipped --provider npr              # dry run (salt okunur): hangi kayıtlar olaya dönüşür
    python -m app.tools.renormalize_skipped --provider npr --apply      # SQLite yedeği alır, sonra yazar
    python -m app.tools.renormalize_skipped --provider npr --days 14    # yalnız son N günde alınan ham kayıtlar (varsayılan 14)

Neden: toplayıcı aynı (sağlayıcı, kimlik) ham kaydını bir daha normalize etmez. Kural değişince (ör. izleme listesine şirket
eklenmesi, yeni başlık kuralı) eski atlanan kayıtlar böylece yeniden değerlendirilir. Yalnız saklanan meta veri (başlık,
bağlantı, tarih) kullanılır; adaptörün kendi `normalize` kuralı ve mevcut gruplama/doğrulama katmanı (`apply_grouping`)
çalışır, olay doğrudan yazılmaz. Olaya dönüşen ham kayıt `normalized=True` olur; tekrar çalıştırmak aynı kaydı iki kez
işlemez (idempotent). Hâlâ atlanan kaydın notu güncel gerekçeyle yenilenir.
"""
import argparse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from ..grouping_service import apply_grouping
from ..ingestion.base import RawRecord
from ..models import RawRecord as RawRow
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite

# Yalnız normalize'ı saklanan başlık meta verisine dayanan haber adaptörleri (ağ/durum gerektirmez).
PROVIDERS = ("npr", "gnews", "finnhub", "gdelt", "alpaca")


def plan(db: Session, adapter, since: datetime):
    """[(ham satır, aday ya da None, atlama gerekçesi)] — hiçbir şey yazmaz."""
    rows = db.scalars(select(RawRow).where(RawRow.provider == adapter.name, RawRow.normalized.is_(False),
                                           RawRow.fetched_at >= since).order_by(RawRow.id)).all()
    out = []
    for row in rows:
        cand = adapter.normalize(RawRecord(row.provider, row.provider_id, row.fetched_at, row.payload))
        out.append((row, cand, None if cand else adapter.skip_reasons.get(row.provider_id, "normalize edilemedi veya kapsam dışı")))
    return out


def apply(db: Session, planned) -> dict:
    stats = {"new_events": 0, "attached": 0, "duplicates": 0, "still_skipped": 0}
    candidates = []
    for row, cand, reason in planned:
        if cand is None:
            row.note = reason[:300]
            stats["still_skipped"] += 1
        else:
            row.normalized, row.note = True, None
            candidates.append(cand)
    db.flush()
    for _, outcome in apply_grouping(db, candidates):  # commit burada
        key = "attached" if outcome.action == "attached" else "new_events" if outcome.action.startswith("new_event") else "duplicates"
        stats[key] += 1
    db.commit()
    return stats


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine
    from ..ingestion.runner import build_adapters

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--provider", required=True, choices=PROVIDERS)
    ap.add_argument("--days", type=int, default=14, help="yalnız son N günde alınan ham kayıtlar (varsayılan 14)")
    ap.add_argument("--apply", action="store_true", help="yaz (önce SQLite yedeği)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    args = ap.parse_args(argv)

    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")
    adapter = next(a for a in build_adapters(settings, None) if a.name == args.provider)  # http yok: ağ isteği yapılamaz
    since = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=max(1, args.days))
    if args.apply:
        print("Yedek:", backup_sqlite(path, args.backup_dir, f"pre-m1037-renormalize-{args.provider}"))
        engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    else:  # salt okunur: yanlışlıkla bile yazamaz
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
    with Session(engine) as db:
        planned = plan(db, adapter, since)
        hits = [(r, c) for r, c, _ in planned if c is not None]
        print(f"Atlanmış ham kayıt: {len(planned)}; artık olaya aday: {len(hits)}")
        for r, c in hits:
            print(f"  raw #{r.id:<6} {c.event_type or '-':<16} {(c.classification_note or '').split(':')[0]:<24} {c.title[:80]}")
        if args.apply:
            print("Yazıldı:", apply(db, planned))
        else:
            db.rollback()
            print("Dry run: hiçbir şey yazılmadı (--apply ile yazılır).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
