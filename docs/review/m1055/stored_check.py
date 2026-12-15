"""M10.55: yeni korumaları (kaynakta olmayan faiz kararı; 'amacıyla' niyet kalıbı) KAYITLI analizlerin öğelerine YAZMADAN uygular ve
M10.50 etiketleriyle (human_labels; Review Analyst agent etiketleri) karşılaştırır. DB mode=ro. Kullanım (backend/ içinden): python stored_check.py"""
import json, sqlite3, sys
sys.path.insert(0, ".")
from app.analysis.concepts import fold
from app.analysis.strict import fabricated_outcome, intent_cause_problem

c = sqlite3.connect("file:haber_takip.db?mode=ro", uri=True)
labels = {}
for aid, layer, idx, text, label in c.execute("select analysis_id, layer, item_index, item_text, label from human_labels"):
    labels[(aid, fold(text))] = (layer, label)
n_items, hits = 0, []
for aid, eid, payload in c.execute("select id, event_id, payload from event_analyses where is_demo = 0 order by id"):
    p = json.loads(payload)
    src = {s["ref"]: fold(" ".join(x for x in (s.get("title"), s.get("excerpt")) if x)) for s in p["sources"]}
    ct = p["content"]
    items = [("interpretation", i["text"], src.get(i.get("evidence_ref") or "", " ".join(src.values())), i.get("evidence", ""), i.get("kind", ""))
             for i in ct.get("interpretations", [])]
    items += [("prediction", f"{x['rationale']} {x['strongest_counter']}", " ".join(src.get(r, "") for r in x["evidence_refs"]), "", "")
              for x in (ct.get("prediction") or {}).get("items", [])]
    # korumanın daha önce çıkardığı öğeler: yeni koruma da yakalar mı (yalnız bilgi)
    items += [("guard_removed:" + (u.get("layer") or "?"), u.get("removed_text") or "", " ".join(src.values()), "", "")
              for u in ct.get("unknowns", []) if u.get("origin") == "guard" and u.get("removed_text")]
    for layer, text, s, ev, kind in items:
        n_items += 1
        why = fabricated_outcome(text, s)
        if not why and layer == "interpretation" and "amac" in fold(text):  # kayıtlı yorumlar eski korumayı geçti: 'amac-' yeni kalıp
            why = intent_cause_problem(text, ev, kind)
        if why:
            lab = next((v[1] for (a, t), v in labels.items() if a == aid and (t in fold(text) or fold(text)[:80] in t)), "etiket yok")
            hits.append((aid, eid, layer, text, why, lab))
print(f"denetlenen öğe: {n_items}; yeni korumanın yakaladığı: {len(hits)}")
for aid, eid, layer, text, why, label in hits:
    print(f"A{aid} #{eid} {layer} [M10.50: {label}]\n   {text[:200]}\n   -> {why[:160]}")
