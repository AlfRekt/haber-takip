"""M10.60 ölçüm (salt okunur). Kullanım: python docs/review/m1060/measure.py <db>"""
import json, random, sqlite3, sys
from collections import Counter
sys.path.insert(0, "backend")
from app.ingestion.classify import classify_source
from app.ingestion.reclassify import TITLE_CLASSIFIED_PROVIDERS

db = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
rows = db.execute("select id,title,importance_score,coalesce(event_date,published_at),classification_note from events "
                  "where is_demo=0 and kind='event' and event_type=''").fetchall()
src = {}
for eid, t, pub, st, prov in db.execute("select event_id,title,publisher,source_type,provider from source_articles"):
    src.setdefault(eid, []).append((t, pub, st, prov))
out = []
for eid, title, sc, d, note in rows:
    ss = src.get(eid, [])
    types, pubs = {s[2] for s in ss}, {s[1] for s in ss}
    cls = classify_source(title, pubs.pop() if len(pubs) == 1 else None, types.pop() if len(types) == 1 else None)
    r = cls.reason
    why = "conflict" if r.startswith("belirsiz") else "weak_only" if r.startswith("yalnızca") else "no_rule" if r.startswith("hiçbir") else "now_" + (cls.event_type or "?")
    out.append(dict(id=eid, title=title, score=sc, date=(d or "")[:10], why=why, cand=list(cls.candidates),
                    providers=sorted({s[3] for s in ss}), stypes=sorted({s[2] or "" for s in ss}), n_src=len(ss),
                    eligible=bool(ss) and all(s[3] in TITLE_CLASSIFIED_PROVIDERS for s in ss)))
json.dump(out, open("docs/review/m1060/empty.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), Counter(o["why"] for o in out), Counter(o["eligible"] for o in out))
print("conflict pairs", Counter(tuple(o["cand"]) for o in out if o["why"] == "conflict").most_common())
print("providers", Counter(p for o in out for p in o["providers"]).most_common())
print("stypes", Counter(tuple(o["stypes"]) for o in out).most_common(6))
for lo, hi in [("2026-12-09", "2026-12-15"), ("2026-11-16", "2026-12-15"), ("2026-12-16", "2099")]:
    sel = [o for o in out if lo <= o["date"] <= hi]
    print(lo, hi, len(sel), "score bins", sorted(Counter(min(int(o["score"] // 10) * 10, 60) for o in sel).items()))
print("all score bins", sorted(Counter(min(int(o["score"] // 10) * 10, 60) for o in out).items()))
print("dates", sorted(Counter(o["date"][:7] for o in out).items()))
