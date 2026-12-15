"""M10.51: yerel Ollama analizlerini kendiliğinden üretir (olay detayındaki düğmeyle aynı yol: `service.generate`).

    python -m app.tools.auto_analyze                  # kuru çalıştırma (varsayılan): salt okunur, model çağrılmaz, liste + süre tahmini
    python -m app.tools.auto_analyze --apply          # AUTO_ANALYSIS_ENABLED=true ise en çok N analiz üretir
    python -m app.tools.auto_analyze --apply --limit 1  # en çok 1 analiz

Seçim: canlı (`is_demo=False`) `kind=event`, olay tarihi haftalık rapor penceresinde (bugün dahil son 7 gün, UTC),
önem puanı >= AUTO_ANALYSIS_MIN_SCORE ve bu sağlayıcıyla HİÇ analizi olmayan olaylar; puana göre azalan sırada.
Analizi olup bayatlamış (yeni kaynak/başlık) olaylar yeniden üretilmez: arayüz "bayat" der, düğme yeniden üretir.
Analiz için uygun kaynağı olmayan olaylar atlanır (model çağrılmaz). Başarısız olay en çok MAX_ATTEMPTS kez denenir
(sayaç veritabanının yanındaki `auto_analyze.attempts.json`); Ollama yanıt vermezse çalıştırma durur, kapalıysa sessizce
atlanır (çıkış 0). Tek çalıştırma kilidi: `auto_analyze.lock`. Yazma = analiz başına tek kısa INSERT (düğmeyle aynı).
"""
import argparse
import json
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..analysis import service
from ..ingestion.lock import LOCKED_EXIT_CODE, IngestLock, IngestLocked
from ..models import Event, EventAnalysisRow

MAX_ATTEMPTS = 2
ATTEMPTS_FILE = "auto_analyze.attempts.json"
PROVIDER = "ollama"
EST_SECONDS = (15, 60)  # ölçüm 2026-12-15: sıcak model ~15 sn; eski 21 analizde medyan 32, en uzun 111 sn


def candidates(db: Session, today, min_score: float, attempts: dict[str, int]) -> tuple[list[Event], list[str]]:
    """(analiz edilecek olaylar, atlananların açıklamaları). Hiçbir şey yazmaz."""
    start = datetime.combine(today - timedelta(days=6), time.min)
    end = datetime.combine(today + timedelta(days=1), time.min)
    analyzed = select(EventAnalysisRow.event_id).where(EventAnalysisRow.provider == PROVIDER)
    stmt = (select(Event).where(Event.kind == "event", Event.is_demo.is_(False), Event.event_date >= start, Event.event_date < end,
                                Event.importance_score >= min_score, Event.id.not_in(analyzed))
            .order_by(Event.importance_score.desc(), Event.event_date.desc(), Event.id))
    out, skipped = [], []
    for e in db.scalars(stmt):
        if attempts.get(str(e.id), 0) >= MAX_ATTEMPTS:
            skipped.append(f"#{e.id}: {MAX_ATTEMPTS} denemede üretilemedi (sayaç: {ATTEMPTS_FILE})")
        elif service.prepare(e)[0].support_level == "insufficient":
            skipped.append(f"#{e.id}: analiz için uygun kaynak yok")
        else:
            out.append(e)
    return out, skipped


def run(db: Session, provider, events: list[Event], attempts: dict[str, int]) -> list[str]:
    """Olayları sırayla analiz eder; başarısızlıkları `attempts` içinde sayar. Ollama yanıt vermezse durur."""
    lines = []
    for e in events:
        try:
            a = service.generate(db, e.id, provider)
        except service.AnalysisProviderFailure as exc:
            db.rollback()
            attempts[str(e.id)] = attempts.get(str(e.id), 0) + 1
            lines.append(f"  #{e.id} HATA ({exc.kind}): {exc.message[:120]}")
            if exc.kind == "unavailable":
                lines.append("  Ollama yanıt vermedi; çalıştırma durduruldu (sonraki çalıştırma yeniden dener).")
                break
            continue
        except service.NotAnalyzable as exc:  # seçimle yarışma (kaynak bu arada değişti): sayılmaz
            lines.append(f"  #{e.id} atlandı: {exc}")
            continue
        except IntegrityError:  # aynı girdi bu arada düğmeyle üretildi (benzersiz kısıt): sayılmaz
            db.rollback()
            lines.append(f"  #{e.id} atlandı: analiz bu arada başka yoldan kaydedildi")
            continue
        lines.append(f"  #{e.id} analiz #{a.meta.analysis_id} ({a.meta.duration_seconds} sn, çıkarılan ifade {a.meta.dropped_statements})")
    return lines


def _load_attempts(p: Path) -> dict[str, int]:
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {str(k): int(v) for k, v in data.items()} if isinstance(data, dict) else {}


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine
    from ..routers.analysis import make_ollama

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="analizleri üret (AUTO_ANALYSIS_ENABLED=true gerekir)")
    ap.add_argument("--limit", type=int, default=settings.auto_analysis_max_per_run, help="çalıştırma başına en çok N analiz")
    args = ap.parse_args(argv)
    if args.limit < 1:
        raise SystemExit("--limit en az 1 olmalı.")
    if default_engine.url.get_backend_name() != "sqlite":
        raise SystemExit("Yalnız SQLite desteklenir.")
    path = Path(default_engine.url.database).resolve()
    attempts_path = path.parent / ATTEMPTS_FILE
    attempts = _load_attempts(attempts_path)
    today = datetime.now(UTC).date()

    if not args.apply:  # salt okunur bağlantı: yanlışlıkla bile yazamaz; model çağrılmaz
        engine = create_engine(f"sqlite:///file:{path.as_posix()}?mode=ro&uri=true")
        with Session(engine) as db:
            todo, skipped = candidates(db, today, settings.auto_analysis_min_score, attempts)
            print(f"Bayrak AUTO_ANALYSIS_ENABLED={'açık' if settings.auto_analysis_enabled else 'KAPALI'}; eşik önem >= "
                  f"{settings.auto_analysis_min_score:g}; pencere {today - timedelta(days=6)} – {today} (UTC); çalıştırma başına en çok {args.limit}.")
            print(f"Analizi olmayan aday: {len(todo)}, atlanan: {len(skipped)}")
            for i, e in enumerate(todo):
                print(f"  {'*' if i < args.limit else ' '} #{e.id:<5} {e.importance_score:5.1f}  {e.event_date:%Y-%m-%d}  {e.title[:80]}")
            for s in skipped:
                print("  atlandı", s)
            lo, hi = (len(todo) * s for s in EST_SECONDS)
            print(f"Tahmini toplam GPU süresi: {lo / 60:.1f}–{hi / 60:.1f} dk (analiz başına {EST_SECONDS[0]}–{EST_SECONDS[1]} sn). "
                  f"'*' = bu çalıştırmada üretilecekler.")
        print("\nKuru çalıştırma: hiçbir şey yazılmadı, model çağrılmadı (--apply ile üretilir).")
        return 0

    if not settings.auto_analysis_enabled:
        print("Otomatik analiz kapalı (AUTO_ANALYSIS_ENABLED=false); hiçbir şey yapılmadı.")
        return 0
    lock = IngestLock(path.parent / "auto_analyze.lock", stale_after=timedelta(hours=1))
    try:
        lock.acquire()
    except IngestLocked:
        print("Otomatik analiz: başka bir çalıştırma sürüyor; atlandı.")
        return LOCKED_EXIT_CODE
    try:
        provider = make_ollama()
        ok, detail = provider.status()
        if not ok:
            print(f"Otomatik analiz atlandı: {detail}")
            return 0
        engine = create_engine(f"sqlite:///{path.as_posix()}")
        with Session(engine) as db:
            todo, _ = candidates(db, today, settings.auto_analysis_min_score, attempts)
            lines = run(db, provider, todo[:args.limit], attempts)
        attempts_path.write_text(json.dumps(attempts), encoding="utf-8")
        print(f"Otomatik analiz: aday {len(todo)}, denenen {min(len(todo), args.limit)}, kalan {max(len(todo) - args.limit, 0)}")
        for s in lines:
            print(s)
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    raise SystemExit(main())
