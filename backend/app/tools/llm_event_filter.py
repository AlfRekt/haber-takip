"""M10.63: yerel model "olay mı, değil mi" filtresinin SALT OKUNUR kuru çalıştırması. DB'ye hiçbir koşulda yazmaz.

    python -m app.tools.llm_event_filter --out sonuc.jsonl              # tüm uygun olaylar (llm_filter_eligible)
    python -m app.tools.llm_event_filter --ids 12,34 --out sonuc.jsonl  # yalnız bu olaylar (uygun olmasalar da; `eligible` alanı yazılır)

GPU'yu otomatik analizle paylaşmamak için çalışırken `auto_analyze.lock` tutulur; kilit doluysa çalışmaz. Çıktı satırı:
event_id, eligible, title, label, confidence, reason, would_demote, seconds. Sonda özet ve Ollama'nın bildirdiği VRAM.
"""
import argparse
import json
import time
from datetime import timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from ..analysis.event_filter import FilterItem, make_filter, should_demote
from ..ingestion.lock import LOCKED_EXIT_CODE, IngestLock, IngestLocked
from ..ingestion.reclassify import llm_filter_eligible
from ..models import Event


def run(db: Session, flt, ids: list[int] | None, out) -> dict:
    stmt = select(Event).order_by(Event.id)
    events = db.scalars(stmt.where(Event.id.in_(ids)) if ids else stmt).all()
    stats = {"judged": 0, "event": 0, "not_event": 0, "unsure": 0, "would_demote": 0, "seconds": 0.0}
    for e in events:
        ok = llm_filter_eligible(e)
        if not ids and not ok:
            continue
        item = FilterItem(e.title, tuple((s.publisher, s.source_type) for s in e.sources))
        t0 = time.perf_counter()
        v = flt.judge(item)
        dt = time.perf_counter() - t0
        stats["judged"] += 1
        stats[v.label] += 1
        stats["would_demote"] += should_demote(v)
        stats["seconds"] += dt
        out.write(json.dumps(dict(event_id=e.id, eligible=ok, title=e.title, label=v.label, confidence=v.confidence,
                                  reason=v.reason, would_demote=should_demote(v), seconds=round(dt, 2)), ensure_ascii=False) + "\n")
        out.flush()
    return stats


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", help="SQLite dosyası (varsayılan: ayarlardaki veritabanı)")
    ap.add_argument("--ids", help="virgülle ayrılmış olay kimlikleri")
    ap.add_argument("--out", required=True, help="JSONL çıktı dosyası")
    args = ap.parse_args(argv)
    if not args.db and default_engine.url.get_backend_name() != "sqlite":
        raise SystemExit("Yalnız SQLite desteklenir.")
    path = Path(args.db or default_engine.url.database).resolve()
    ids = [int(x) for x in args.ids.split(",") if x.strip()] if args.ids else None

    lock = IngestLock(path.parent / "auto_analyze.lock", stale_after=timedelta(hours=1))
    try:
        lock.acquire()
    except IngestLocked:
        print("auto_analyze.lock dolu (otomatik analiz sürüyor); GPU paylaşılmasın diye çalıştırılmadı.")
        return LOCKED_EXIT_CODE
    try:
        flt = make_filter(settings)
        ok, detail = flt._llm.status()
        if not ok:
            raise SystemExit(detail)
        engine = create_engine(f"sqlite:///file:{path.as_posix()}?mode=ro&uri=true")  # salt okunur: yanlışlıkla bile yazamaz
        with Session(engine) as db, open(args.out, "w", encoding="utf-8") as out:
            stats = run(db, flt, ids, out)
        try:
            ps = flt._llm._client.get("/api/ps", timeout=2.0).json().get("models", [])
            vram = {m.get("name"): round(m.get("size_vram", 0) / 2**30, 2) for m in ps}
        except Exception:  # yalnız bilgi amaçlı
            vram = {}
    finally:
        lock.release()
    n = stats["judged"] or 1
    print(f"Model {flt.model}, istem {flt.prompt_version}. Değerlendirilen {stats['judged']}: olay {stats['event']}, "
          f"olay değil {stats['not_event']}, emin değil {stats['unsure']}; belgeye dönmeye aday (yüksek güvenli olay değil) "
          f"{stats['would_demote']}. Ortalama {stats['seconds'] / n:.2f} sn/öğe. VRAM (GiB): {vram}. DB'ye yazılmadı.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
