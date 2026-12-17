"""M10.64: canlı analizlerin (#41-#50) ekranda görünen + korumaların çıkardığı öğeleri kör dosyaya yazar.
DB yalnız mode=ro okunur. Çıktılar git dışı: blind_items.md, key/key.json.
Çıkarılan tahminler (2, eski M10.53 koruması; yön/ufuk kaydı yok) ve birebir kopya çıkarmaları ("Aynı metin başka bir yorumda zaten var") dahil edilmez: içerik olarak gösterilenin aynısı."""
import json, random, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE.parents[2] / "backend" / "haber_takip.db"
KIND_TR = {"why_it_matters": "Neden önemli", "affected": "Etkilenen", "mechanism": "Mekanizma",
           "inference": "Çıkarım", "scenario_positive": "Olumlu senaryo", "scenario_negative": "Olumsuz senaryo",
           "prediction": "Tahmin gerekçesi"}
EXACT_DUP = "Aynı metin başka bir yorumda zaten var"

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
rng = random.Random(1064)
events, key, n = [], {}, 0
for aid, eid, created, payload in c.execute(
        "select id, event_id, created_at, payload from event_analyses where id between 41 and 50 order by id"):
    p = json.loads(payload); ct = p["content"]
    title = c.execute("select title from events where id=?", (eid,)).fetchone()[0]
    items = [dict(status="shown", kind=i["kind"], text=i["text"], evidence=i.get("evidence") or "",
                  ref=i.get("evidence_ref") or "") for i in ct["interpretations"]]
    for pr in ct["prediction"]["items"]:
        items.append(dict(status="shown", kind="prediction", text=pr["rationale"], evidence="", ref=",".join(pr["evidence_refs"]),
                          extra=f"yön {pr['direction']}, ufuk {pr['horizon']}; en güçlü karşı argüman: «{pr['strongest_counter']}»"))
    for u in ct["unknowns"]:
        if u.get("removed_text") and u["layer"] == "interpretations" and EXACT_DUP not in u["reason"]:
            # çıkarılan yorumun türü kayıtta yok; körlük için hepsi "Çıkarım" gösterilir (gerçek tür bilinmiyor)
            items.append(dict(status="removed", kind="inference",
                              text=u["removed_text"], evidence="", ref="", reason=u["reason"]))
    events.append((aid, eid, created, title, p["sources"], items))

rng.shuffle(events)
lines = []
for e_no, (aid, eid, created, title, sources, items) in enumerate(events, 1):
    lines += [f"\n## Olay E{e_no:02d}: {title}", "", "Kaynaklar:"]
    lines += [f"- {s['ref']} — {s['publisher']}: «{s['title']}» — {s['url']}" for s in sources]
    rng.shuffle(items)
    lines += ["", "| Kimlik | Tür | Metin | Ek bilgi (tahmin) |", "|---|---|---|---|"]
    for it in items:
        n += 1; iid = f"L{n:03d}"
        key[iid] = dict(analysis_id=aid, event_id=eid, created_at=created, **it)
        kind = KIND_TR[it["kind"]]
        ctx = it.get("extra") or "—"  # çıkarılan öğelerin alıntısı kayıtlı değil; körlük için yorumlarda alıntı gösterilmez
        lines.append(f"| {iid} | {kind} | {it['text'].replace('|', '/')} | {ctx.replace('|', '/')} |")

hdr = ("# M10.64 kör değerlendirme öğeleri\n\nSıra karışık; analiz kimliği, istem sürümü ve koruma bilgisi yok. "
       "Rubrik: `docs/review/m1064/RUBRIC.md`.\n")
(HERE / "blind_items.md").write_text(hdr + "\n".join(lines) + "\n", encoding="utf-8")
(HERE / "key").mkdir(exist_ok=True)
(HERE / "key" / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
print(n, "öğe;", sum(v["status"] == "shown" for v in key.values()), "gösterilen")
