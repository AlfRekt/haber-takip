"""M10.62 kuru çalıştırma etkisi (gerçek DB'ye YAZMAZ). Kullanım:
python docs/review/m1062/weekly_impact.py <önce.db> <sonra.db>
<sonra.db>: önce.db'nin kopyasına `reclassify --type-changes-only --apply` uygulanmış hâli (yalnız kopyada).
Çıktı: kural başına geçişler, haftalık rapordan (varsayılan görünüm) çıkan olaylar, ilk 10/20 etkisi."""
import sqlite3, sys
from collections import Counter
sys.path.insert(0, "backend")
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db import get_db, make_engine
from app.main import app


def weekly(path):
    S = sessionmaker(bind=make_engine(f"sqlite:///{path}"), autoflush=False, expire_on_commit=False)

    def _db():
        with S() as s:
            yield s
    app.dependency_overrides[get_db] = _db
    r = TestClient(app).get("/api/report/weekly?demo=false").json()
    app.dependency_overrides.clear()
    return r


pre, post = weekly(sys.argv[1]), weekly(sys.argv[2])
a, b = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True), sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
old = {i: (t, k, n) for i, t, k, n in a.execute("select id,event_type,kind,classification_note from events")}
moved = Counter()
for i, t, k, n in b.execute("select id,event_type,kind,classification_note from events"):
    if old[i][:2] != (t, k):
        moved[(old[i][0] or "-", old[i][1], t or "-", k, n.split(":")[0])] += 1
print("# Geçişler (önce tür/kind -> sonra tür/kind, kural)")
for key, c in sorted(moved.items(), key=lambda x: -x[1]):
    print(f"  {c:>4}  {key}")
pe = [e for e in pre["events"]]
po_ids = {e["id"] for e in post["events"]}
gone = [e for e in pe if e["id"] not in po_ids]
print(f"\n# Haftalık rapor (varsayılan dönem {pre['period_start']}–{pre['period_end']}): {len(pe)} -> {len(post['events'])} olay; çıkan {len(gone)}")
rank = {e["id"]: n for n, e in enumerate(pe, 1)}
for e in sorted(gone, key=lambda e: -e["importance_score"]):
    print(f"  sıra {rank[e['id']]:>3} | #{e['id']:<5} puan {e['importance_score']:>5} | {e['title'][:85]}")
for n in (5, 10, 20):
    print(f"ilk {n}: çıkan {sum(1 for e in pe[:n] if e['id'] not in po_ids)}")
print("\nilk 5 önce:", [e["id"] for e in pre["top_events"]], "sonra:", [e["id"] for e in post["top_events"]])
print("devam eden olaylar:", len(pre["continuing_events"]), "->", len(post["continuing_events"]))
