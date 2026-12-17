"""M10.63b ikinci yeni kör örneklem (salt okunur). Kullanım: python docs/review/m1063/sample_b.py backend/haber_takip.db
sample.py ile aynı yöntem; evren = ŞU AN türü boş canlı olaylar EKSİ M10.61'in 100 ve M10.63'ün 60 olayı. Tohum 10632, N=80.
Önceki 160 öğe istem/ön koşul ayarında kullanıldı; bu set yalnız nihai test içindir. Çıktılar (git dışı): b/ klasörü."""
import json, random, sqlite3, sys
from collections import Counter
from pathlib import Path

N, SEED, CUT = 80, 10632, "2026-12-10"
out = Path(__file__).parent / "b"
out.mkdir(exist_ok=True)
old = {k["event_id"] for p in (out.parent.parent / "m1061" / "key", out.parent / "key")
       for k in json.loads((p / "blind_key.json").read_text(encoding="utf-8")).values()}
db = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
evs = db.execute("select id,title,coalesce(event_date,published_at) from events where is_demo=0 and kind='event' "
                 "and event_type='' order by id").fetchall()
src = {}
for eid, url, pub, pa, st in db.execute("select event_id,url,publisher,published_at,source_type from source_articles order by id"):
    src.setdefault(eid, []).append(dict(url=url, publisher=pub, published_at=(pa or "")[:16], source_type=st or ""))
pop = []
for eid, title, d in evs:
    if eid in old:
        continue
    ss = src.get(eid, [])
    types = {s["source_type"] for s in ss}
    st = types.pop() if len(types) == 1 and types & {"news_aggregated", "company_pr"} else "other"
    pop.append(dict(id=eid, title=title, date=(d or "")[:10], window="last7" if (d or "")[:10] >= CUT else "before", stype=st))
strata = Counter((p["window"], p["stype"]) for p in pop)
quota = {k: N * v / len(pop) for k, v in strata.items()}
alloc = {k: int(q) for k, q in quota.items()}
for k in sorted(quota, key=lambda k: (-(quota[k] - alloc[k]), k))[: N - sum(alloc.values())]:
    alloc[k] += 1
rng = random.Random(SEED)
chosen = []
for k in sorted(alloc):
    chosen += rng.sample(sorted(p["id"] for p in pop if (p["window"], p["stype"]) == k), alloc[k])
rng.shuffle(chosen)
byid = {p["id"]: p for p in pop}
key, lines = {}, []
for i, eid in enumerate(chosen, 1):
    iid = f"W{i:03d}"
    key[iid] = dict(event_id=eid, window=byid[eid]["window"], stype=byid[eid]["stype"])
    lines += [f"\n## {iid}", f"Başlık: {byid[eid]['title']}", ""]
    for s in src.get(eid, [])[:3]:
        lines.append(f"- {s['publisher']} · {s['source_type']} · yayın {s['published_at']} · {s['url']}")
    if len(src.get(eid, [])) > 3:
        lines.append(f"- (+{len(src[eid]) - 3} kaynak daha)")
(out / "key").mkdir(exist_ok=True)
(out / "labels").mkdir(exist_ok=True)
json.dump(dict(snapshot_count=len(pop), strata={f"{a}/{b}": v for (a, b), v in sorted(strata.items())},
               alloc={f"{a}/{b}": v for (a, b), v in sorted(alloc.items())}, population=pop),
          open(out / "population.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
(out / "key" / "blind_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
(out / "blind_items.md").write_text(f"# M10.63b kör değerlendirme öğeleri ({N})\n\nSıra karışık; olay kimliği, puan ve önceki etiketler yok.\n"
                                     + "\n".join(lines) + "\n", encoding="utf-8")
print(len(pop), dict(strata), dict(alloc))
