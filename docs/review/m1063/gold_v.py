"""M10.63: HABA-106 kör etiketleri (V001–V060) → v_gold.json {"blind": [...]} (measure.py biçimi; undecidable hariç).
Kullanım (depo kökünden): python docs/review/m1063/gold_v.py backend/haber_takip.db [b]
(isteğe bağlı alt klasör: M10.63b W001–W080 seti; çıktı o klasörde)"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, "backend")
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.ingestion.reclassify import llm_filter_eligible
from app.models import Event

here = Path(__file__).parent / (sys.argv[2] if len(sys.argv) > 2 else "")
key = json.loads((here / "key" / "blind_key.json").read_text(encoding="utf-8"))
db = Session(create_engine(f"sqlite:///file:{Path(sys.argv[1]).resolve().as_posix()}?mode=ro&uri=true"))
rows = []
for line in (here / "labels" / "blind_labels.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*([VW]\d{3})\s*\|\s*`?([^|`]+?)`?\s*\|\s*([^|]+?)\s*\|", line)
    if m and not m[2].startswith("undecidable"):
        e = db.get(Event, key[m[1]]["event_id"])
        rows.append(dict(iid=m[1], event_id=e.id, gold="not_event" if m[2].startswith("not_event") else "event",
                         conf=m[3].strip(), eligible=llm_filter_eligible(e)))
json.dump(dict(blind=rows), open(here / "v_gold.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), {g: sum(r["gold"] == g for r in rows) for g in ("event", "not_event")}, "uygun değil:",
      [r["iid"] for r in rows if not r["eligible"]])
print(",".join(str(r["event_id"]) for r in rows))
