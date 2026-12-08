"""M10.30: AI tahminlerini fiyatla karşılaştırır (tahmin takibi). Kurallar: `app/prediction_tracking.py`.

    python -m app.tools.track_predictions                  # kuru çalıştırma (varsayılan): salt okunur, ağ yok, liste
    python -m app.tools.track_predictions --apply          # SQLite yedeği + Alpaca günlük kapanışları + yazma
    python -m app.tools.track_predictions --apply --no-backup   # zamanlanmış görev için (yedek almaz)
    python -m app.tools.track_predictions --db PATH        # başka bir SQLite dosyası (ör. kopya)
    python -m app.tools.track_predictions --apply --no-backup --once-per-hours 20 --quiet   # scripts/collect-due.cmd (günde bir)

`--apply` yeni tahminleri kaydeder, başlangıç kapanışlarını yazar ve vadesi geçenleri çözer. Çözülen kayıt bir daha
hesaplanmaz; tekrar çalıştırmak güvenlidir. `--once-per-hours N`: veritabanının yanındaki `track_predictions.stamp`
dosyası son N saat içinde yazılmışsa hiçbir şey yapmadan çıkar (zamanlanmış görev 15 dakikada bir çağırır; takip günde bir
çalışır). Damga, fiyat hatasında da yazılır: kalıcı bir yetki hatası her 15 dakikada istek göndermesin. Alpaca anahtarları yalnız `backend/.env` içinden okunur, yazdırılmaz.
"""
import argparse
import time
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from ..ingestion import alpaca_bars
from ..ingestion.runner import make_http_factory
from ..models import Base, PredictionOutcome
from ..prediction_tracking import new_items, update
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite


def _line(r: PredictionOutcome) -> str:
    arrow = {"up": "↑", "down": "↓"}.get(r.direction, "?")
    res = (f" getiri {r.return_pct:+.2f}% / SPY {r.benchmark_return_pct:+.2f}% → {'TUTTU' if r.hit else 'tutmadı'}"
           f" (SPY'ye göre {'tuttu' if r.excess_hit else 'tutmadı'})") if r.status == "resolved" else ""
    return (f"  analiz #{r.analysis_id:<4} olay #{r.event_id:<5} {r.entity[:22]:<22} {r.ticker or '-':<6} {arrow} {r.horizon:<7} "
            f"vade {r.due_date}  {r.status:<11}{res} {r.reason}")


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="fiyatları çek ve yaz")
    ap.add_argument("--no-backup", action="store_true", help="--apply ile yedek alma (zamanlanmış görev)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    ap.add_argument("--once-per-hours", type=float, help="--apply ile: son N saatte çalıştıysa atla (damga dosyası)")
    ap.add_argument("--quiet", action="store_true", help="yalnız özet satırı (kayıt listesi yazdırılmaz)")
    args = ap.parse_args(argv)

    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")
    now = datetime.now(UTC).replace(tzinfo=None)
    if not args.apply:  # salt okunur: yanlışlıkla bile yazamaz; ağ isteği yok
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
        has_table = inspect(engine).has_table(PredictionOutcome.__tablename__)
        with Session(engine) as db:
            rows = list(db.scalars(select(PredictionOutcome))) if has_table else []
            fresh = new_items(db, {(r.analysis_id, r.item_index) for r in rows})
            if not has_table:
                print("prediction_outcomes tablosu yok: --apply ile oluşturulur.")
            print(f"Kayıtlı: {len(rows)}, yeni eklenecek: {len(fresh)}")
            for r in rows + fresh:
                print(_line(r))
        print("\nKuru çalıştırma: hiçbir şey yazılmadı, fiyat istenmedi (--apply ile yazılır).")
        return 0

    stamp = Path(path).resolve().parent / "track_predictions.stamp"
    if args.once_per_hours and stamp.exists() and time.time() - stamp.stat().st_mtime < args.once_per_hours * 3600:
        print(f"Tahmin takibi atlandı: son {args.once_per_hours:g} saat içinde çalıştı ({stamp.name}).")
        return 0
    if not args.no_backup:
        print("Yedek:", backup_sqlite(path, DEFAULT_BACKUP_DIR, "pre-track-predictions"))
    engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    Base.metadata.create_all(engine, tables=[PredictionOutcome.__table__])
    http = alpaca_bars.build_http(settings, make_http_factory(settings.http_timeout_seconds))
    fetch = (lambda syms, s, e: alpaca_bars.fetch_daily_closes(http, syms, s, e)) if http else None
    with Session(engine) as db:
        rep = update(db, fetch, now, alpaca_bars.SOURCE_LABEL)
        if args.once_per_hours:
            stamp.touch()
        if rep.error:
            db.rollback()
            print(f"Fiyat alınamadı, hiçbir şey yazılmadı: {rep.error}")
            return 1
        db.commit()
        rows = list(db.scalars(select(PredictionOutcome).order_by(PredictionOutcome.id)))
    if http is None:
        print("Uyarı: ALPACA_API_KEY_ID / ALPACA_API_SECRET_KEY yok; yalnız yeni tahminler kaydedildi, fiyat istenmedi.")
    print(f"Yeni kayıt: {rep.added}, başlangıç fiyatı yazılan: {rep.baselines}, çözülen: {rep.resolved}, veri yok: {rep.no_data}"
          + (f"; istenen semboller: {', '.join(rep.fetched_symbols)}" if rep.fetched_symbols else "; fiyat isteği gerekmedi"))
    if not args.quiet:
        for r in rows:
            print(_line(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
