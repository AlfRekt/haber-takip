"""M10.65: Nvidia 10-Q manual merges (board-approved pairs only).

Dry run (default): copies the DB to a temp file, applies the plan there, prints the after-state. The real DB is
opened read-only for the copy and never written.
    python docs/review/m1065/m1065_merge.py backend/haber_takip.db
Apply (only after board approval + backup):
    python docs/review/m1065/m1065_merge.py backend/haber_takip.db --apply
"""
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "backend"))
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.models import Event  # noqa: E402
from app.regroup import Plan, PlannedMerge, apply, ensure_merge_schema  # noqa: E402

REASON = "M10.65: kurul onaylı elle birleştirme (Nvidia 10-Q zinciri, aynı gelişme, yeni bilgi yok)."
# into_id: [from_ids]  — one group per development, see docs/review/m1065_nvidia_10q.md
GROUPS = {
    577: [578, 576],                 # G1 4 Ara: 10-Q'nun gecikeceği haberi (dosyalama öncesi)
    597: [598, 599, 614, 595, 636],  # G2 4-5 Ara: gecikme bildirimi + material weakness
    756: [762, 775],                 # G3 7-8 Ara: bazı yöneticiler ek süre istiyor, 9 Ara son tarihi
}


def main(db_path: str, do_apply: bool) -> None:
    if do_apply:
        target = db_path
    else:
        target = str(Path(tempfile.mkdtemp()) / "dry.db")
        src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        dst = sqlite3.connect(target)
        src.backup(dst)
        src.close(), dst.close()
    eng = create_engine(f"sqlite:///{target}")
    ensure_merge_schema(eng)
    with Session(eng) as db:
        ids = [i for k, v in GROUPS.items() for i in [k, *v]]
        bad = [i for i in ids if (e := db.get(Event, i)) is None or e.kind != "event" or e.is_demo]
        if bad:
            sys.exit(f"not live events: {bad}")
        before = {i: (db.get(Event, i).importance_score, db.get(Event, i).verification_status) for i in GROUPS}
        merges = [PlannedMerge(from_id=f, into_id=k, reasons=[REASON]) for k, v in GROUPS.items() for f in v]
        counts = apply(db, Plan(merges=merges))
        print(("APPLIED to " if do_apply else "DRY RUN (temp copy) ") + target, counts)
        for k, v in GROUPS.items():
            e = db.get(Event, k)
            print(f"#{k} <- {v} | {before[k][0]} {before[k][1]} -> {e.importance_score} {e.verification_status} "
                  f"| type={e.event_type or '-'} | sources={len(e.sources)} | {e.title[:80]}")
            for s in e.sources:
                print(f"    s{s.id} {s.publisher} {s.published_at:%Y-%m-%d %H:%M}")


if __name__ == "__main__":
    main(sys.argv[1], "--apply" in sys.argv[2:])
