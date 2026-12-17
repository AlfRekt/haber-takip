"""M10.63 dev/test bölmesi (salt okunur). Kullanım (depo kökünden): python docs/review/m1063/split.py backend/haber_takip.db
M10.61 kör etiketleri → altın etiket (event/event_no_type → event, not_event → not_event, undecidable hariç).
Ana küme = bugün hâlâ filtreye uygun olanlar (llm_filter_eligible). Tohum 1063 ile altın etikete göre tabakalı yarı yarıya:
dev (istem ayarı) / test (yalnız nihai sayı). M10.62 ile belgeye dönenler `converted` (ayrı rapor). Çıktı: split.json (git dışı)."""
import json, random, re, sys
from pathlib import Path

sys.path.insert(0, "backend")
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.ingestion.reclassify import llm_filter_eligible
from app.models import Event

here, m1061 = Path(__file__).parent, Path(__file__).parent.parent / "m1061"
key = json.loads((m1061 / "key" / "blind_key.json").read_text(encoding="utf-8"))
gold = {}
for line in (m1061 / "labels" / "blind_labels.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*(U\d{3})\s*\|\s*`?([^|`]+?)`?\s*\|\s*([^|]+?)\s*\|", line)
    if m and not m[2].startswith("undecidable"):
        gold[m[1]] = ("not_event" if m[2].startswith("not_event") else "event", m[3].strip())
db = Session(create_engine(f"sqlite:///file:{Path(sys.argv[1]).resolve().as_posix()}?mode=ro&uri=true"))
main, converted = [], []
for iid in sorted(gold):
    e = db.get(Event, key[iid]["event_id"])
    row = dict(iid=iid, event_id=e.id, gold=gold[iid][0], conf=gold[iid][1], kind=e.kind, event_type=e.event_type)
    (main if llm_filter_eligible(e) else converted).append(row)
rng = random.Random(1063)
dev, test = [], []
for g in ("event", "not_event"):
    rows = [r for r in main if r["gold"] == g]
    rng.shuffle(rows)
    dev += rows[: len(rows) // 2]
    test += rows[len(rows) // 2:]
json.dump(dict(dev=dev, test=test, converted=converted), open(here / "split.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for name, rows in (("dev", dev), ("test", test), ("converted", converted)):
    print(name, len(rows), {g: sum(r["gold"] == g for r in rows) for g in ("event", "not_event")})
