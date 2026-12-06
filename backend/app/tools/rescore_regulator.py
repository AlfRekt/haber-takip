"""M10.24: kayıtlı resmî düzenleyici duyurularını (SEC, Fed) duyuru TÜRÜNE göre yeniden puanlar.

    python -m app.tools.rescore_regulator              # dry run (varsayılan): önce/sonra tablosu, hiçbir şey yazmaz (salt okunur)
    python -m app.tools.rescore_regulator --apply      # SQLite yedeği alır, sonra yazar
    python -m app.tools.rescore_regulator --db PATH    # başka bir SQLite dosyası (ör. kopya)

Yalnız TÜM kaynakları `official_rss` + `regulator` olan olaylar ele alınır (birleştirilmiş/karışık olaylara dokunulmaz).
Toplama koduyla aynı kural (`regulator_kind.apply_kind`) kullanılır: düzenleyici etki / yayılım / yenilik türe göre ayarlanır,
finansal büyüklük ve varlık önemi KORUNUR. Tekrar çalıştırmak aynı sonucu verir (idempotent); not yalnız bir kez eklenir.
"""
import argparse
import re
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from ..ingestion.regulator_kind import apply_kind, note_for, regulator_kind
from ..models import Event
from ..scoring import score
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite


_MARKER = re.compile(r"Duyuru türü: .*?\(önem girdileri türe göre ayarlandı\)\.")


@dataclass
class Change:
    event: Event
    kind_label: str
    old_score: float
    new_score: float
    new_inputs: dict
    new_note: str | None


def plan(db: Session) -> list[Change]:
    out = []
    for e in db.scalars(select(Event).where(Event.kind == "event", Event.is_demo.is_(False))).all():
        srcs = list(e.sources)
        if not srcs or not all(s.provider == "official_rss" and s.source_type == "regulator" for s in srcs):
            continue
        rk = regulator_kind(srcs[0].title or e.title)
        if rk is None or not e.score_inputs:
            continue
        inputs = apply_kind(e.score_inputs, rk)
        new_score, _ = score(inputs)
        marker = note_for(rk)
        note = e.classification_note or ""
        if "Duyuru türü:" in note:  # tür kuralı değiştiyse eski etiketi yerinde güncelle
            note = _MARKER.sub(marker, note, count=1)
        else:
            note = " ".join(x for x in (note, marker) if x)
        if inputs == e.score_inputs and note == (e.classification_note or ""):
            continue
        out.append(Change(e, rk.label, e.importance_score, new_score, inputs, (note or None) and note[:400]))
    return out


def main(argv=None) -> int:
    from ..db import engine as default_engine

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="yaz (önce SQLite yedeği)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    args = ap.parse_args(argv)

    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")
    if args.apply:
        print("Yedek:", backup_sqlite(path, args.backup_dir, "pre-m1024-rescore"))
        engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    else:  # salt okunur: yanlışlıkla bile yazamaz
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
    with Session(engine) as db:
        changes = plan(db)
        print(f"Değişecek olay: {len(changes)}")
        for c in sorted(changes, key=lambda c: -c.new_score):
            print(f"  #{c.event.id:<5} {c.old_score:5.1f} -> {c.new_score:5.1f}  {c.kind_label:<45} {c.event.title[:70]}")
        if args.apply:
            for c in changes:
                c.event.score_inputs = c.new_inputs
                c.event.importance_score, c.event.score_factors = score(c.new_inputs)
                c.event.classification_note = c.new_note
            db.commit()
            print("Yazıldı.")
        else:
            db.rollback()
            print("Dry run: hiçbir şey yazılmadı (--apply ile yazılır).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
