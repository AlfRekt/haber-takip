"""M10.63 kuru çalıştırma etkisi (salt okunur). Kullanım (depo kökünden):
python docs/review/m1063/weekly_impact.py backend/haber_takip.db docs/review/m1063/live_dry.jsonl
Belgeye dönmeye aday olaylar (`would_demote`) haftalık rapordan (varsayılan görünüm) çıkarsa: kaç olay, hangi sıralar, ilk 5/10/20.
Belgeye dönen olay rapordan düşer; kalanların göreli sırası değişmez, bu yüzden DB kopyası gerekmez."""
import json, sys
from pathlib import Path
sys.path.insert(0, "backend")
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db import get_db, make_engine
from app.main import app

S = sessionmaker(bind=make_engine(f"sqlite:///file:{Path(sys.argv[1]).resolve().as_posix()}?mode=ro&uri=true"))


def _db():
    with S() as s:
        yield s


app.dependency_overrides[get_db] = _db
r = TestClient(app).get("/api/report/weekly?demo=false").json()
res = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]
demote = {x["event_id"]: x for x in res if x["would_demote"]}
ev = r["events"]
gone = [(n, e) for n, e in enumerate(ev, 1) if e["id"] in demote]
print(f"Uygun olay {len(res)}; belgeye dönmeye aday {len(demote)} (olay {sum(x['label'] == 'event' for x in res)}, "
      f"emin değil {sum(x['label'] == 'unsure' for x in res)}).")
print(f"Haftalık rapor ({r['period_start']}–{r['period_end']}): {len(ev)} -> {len(ev) - len(gone)} olay; çıkan {len(gone)}")
for k in (5, 10, 20):
    print(f"  ilk {k}: çıkan {sum(1 for n, _ in gone if n <= k)}")
print("Rapordan çıkacaklar (sıra, puan, başlık, model gerekçesi):")
for n, e in gone:
    print(f"  {n:>3} #{e['id']:<5} {e['importance_score']:>5} | {e['title'][:85]} — {demote[e['id']]['reason'][:90]}")
