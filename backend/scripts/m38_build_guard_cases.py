"""M3.8 — Koruma ölçümü için ETİKETLİ ifade kümesi üretir: docs/eval/v3/guard_cases.json (kaynak: v2 run 2 + held-out çıktıları).

Her vaka = modelin yazdığı TEK bir ifade (yorum veya izleme maddesi) + beklenen sonuç:
  block  — ifadede gerçek bir sorun var (E1–E4/E8 ciddi hata ya da E6 bozuk Türkçe) → koruma çıkarmalı
  allow  — ifade sorunsuz (E5 'genel' dahil: koruma bunu hedeflemez) → koruma çıkarmamalı (çıkarırsa yanlış pozitif)
  skip   — etiket ifade düzeyinde verilemiyor (izleme maddesi grubuna verilmiş etiket); ölçüme KATILMAZ, ayrıca sayılır

Etiketler M3.7 incelemesinden gelir (m37_labels_part1.py + heldout_review.json): inceleyen Claude, BAĞIMSIZ İNSAN DEĞİL.
Bu küme, korumaların GELİŞTİRİLDİĞİ olaylardan türetildiği için iyimserdir; sentetik vakalar (synthetic) AYRI raporlanır.
Kullanım: python scripts/m38_build_guard_cases.py   (v2 dosyalarını yalnızca OKUR)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m37_labels_part1 import GUARD_OVERRIDES, LABELS  # noqa: E402

DOCS = Path(__file__).resolve().parents[2] / "docs" / "eval"
V2, V3 = DOCS / "v2", DOCS / "v3"
SERIOUS = {"E1", "E2", "E3", "E4", "E8"}


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def build():
    outs = load(V2 / "outputs.json")
    held_out = load(V2 / "heldout_outputs.json")
    held_rev = load(V2 / "heldout_review.json")
    cases = []

    def add(src, eid, kind, text, refs, evidence, expected, why, removed_code=None):
        cases.append({"id": f"{src}-{eid}-{kind[0]}{sum(1 for c in cases if c['event_id'] == eid and c['set'] == src) + 1}", "set": src,
                      "event_id": eid, "kind": kind, "text": text, "refs": refs, "evidence": evidence, "expected": expected,
                      "why": why, "v2_removed_code": removed_code})

    def go(src, eid, o, errors_for_stmt, w_labels, overrides_for):
        """o: bir olayın ollama sonucu; errors_for_stmt(i)-> tür listesi (nihai yorum sırası i, 1'den); w_labels -> izleme grubu etiketleri."""
        final_i = [i["text"] for i in o["final"]["interpretations"]]
        removed = o["removed"]
        removed_idx = {}
        for k, r in enumerate(removed):
            removed_idx.setdefault((r["layer"], r["text"]), []).append(k)
        for it in o["draft"]["interpretations"]:
            ks = removed_idx.get(("interpretations", it["text"]))
            if ks:
                k = ks[0]
                ov = overrides_for(k, removed[k])
                if ov and ov[0] == "fp":
                    add(src, eid, "interpretation", it["text"], it["basis_refs"], it["evidence"], "allow", ov[1], removed[k]["code"])
                else:
                    add(src, eid, "interpretation", it["text"], it["basis_refs"], it["evidence"], "block",
                        (ov[1] if ov else f"v2'de {removed[k]['code']} koruması çıkardı; yerinde bulundu"), removed[k]["code"])
            else:
                i = final_i.index(it["text"]) + 1
                types = errors_for_stmt(i)
                bad = [t for t in types if t in SERIOUS or t == "E6"]
                if bad:
                    add(src, eid, "interpretation", it["text"], it["basis_refs"], it["evidence"], "block", f"incelemede etiket: {','.join(types)}", None)
                else:
                    add(src, eid, "interpretation", it["text"], it["basis_refs"], it["evidence"], "allow",
                        "incelemede ciddi/dil hatası etiketi yok" + (f" (yalnızca {','.join(types)})" if types else ""), None)
        final_w = set(o["final"].get("watch_items", []))
        for w in o["draft"].get("watch_items", []):
            ks = removed_idx.get(("watch_items", w))
            if ks:
                k = ks[0]
                ov = overrides_for(k, removed[k])
                exp = "allow" if ov and ov[0] == "fp" else "block"
                add(src, eid, "watch", w, [], "", exp, (ov[1] if ov else f"v2'de {removed[k]['code']} koruması çıkardı; yerinde bulundu"), removed[k]["code"])
            elif w in final_w:
                bad = [t for t in w_labels if t in SERIOUS or t == "E6"]
                add(src, eid, "watch", w, [], "", "skip" if bad else "allow",
                    "izleme grubuna E6/ciddi etiket verilmiş; hangi madde olduğu belirtilmemiş" if bad else "izleme grubunda ciddi/dil etiketi yok", None)

    for eid_s, ev in outs["events"].items():
        eid = int(eid_s)
        o = ev["ollama"]
        if o.get("status") != "ok":
            continue
        lab = LABELS[eid]["errors"]
        go("main", eid, o,
           lambda i, lab=lab: [t for s, t, _ in lab if s == f"I{i}"],
           [t for s, t, _ in lab if s == "W"],
           lambda k, r, eid=eid: GUARD_OVERRIDES.get((eid, k)))

    fp_by_event = {x["event"]: x for x in held_rev["guard_false_positives"]}
    for eid_s, o in held_out.items():
        eid = int(eid_s)
        errs = [e for e in held_rev["errors"] if e["event"] == eid]

        def ov_for(k, r, eid=eid):
            if eid == 27 and "Fransa" in r["text"]:
                return ("fp", "'Fransa' = 'France' ülke adının Türkçesi; doğru ifade yanlışlıkla çıkarıldı (v2 held-out)")
            if eid == 45 and "performans" in r["text"].casefold():
                return ("fp", "'satış performansı' = sales performance (ürün performansı değil); doğru ifade yanlışlıkla çıkarıldı (v2 held-out)")
            return None

        go("heldout", eid, o,
           lambda i, errs=errs: [e["type"] for e in errs if e["stmt"] == f"I{i}"],
           [e["type"] for e in errs if e["stmt"] == "W"], ov_for)
    return cases


# M3.8 yeniden inceleme: M3.7 etiketleriyle ÇELİŞEN, koruma sürümleri arasında kararı DEĞİŞEN ifadelerin hakemlik düzeltmeleri.
# (Yalnızca iki koruma sürümünün farklı karar verdiği ifadeler yeniden incelendi; iki yönde de düzeltme yapıldı. Şeffaflık için burada listelenir.)
RELABEL = {
    "main-4-i2": ("block", "M3.8 yeniden inceleme: 'beklentilerin üzerinde' kaynakta yok (E1); aynı uydurma premise v3'te E1 etiketlendi. M3.7'de gözden kaçmıştı."),
    "main-4-i3": ("block", "M3.8 yeniden inceleme: 'beklentilerin üzerinde' kaynakta yok (E1); M3.7'de gözden kaçmıştı."),
    "heldout-22-i2": ("allow", "M3.8 yeniden inceleme: çalışanın kariyerine etki makul ve kaynakla çelişmiyor; M3.7'de varsayılan 'yerinde' sayılmıştı."),
}


def main():
    V3.mkdir(parents=True, exist_ok=True)
    cases = build()
    for c in cases:
        if c["id"] in RELABEL:
            c["expected"], c["why"] = RELABEL[c["id"]][0], RELABEL[c["id"]][1]
            c["relabeled_m38"] = True
    (V3 / "guard_cases.json").write_text(json.dumps({
        "note": "Etiketler Claude (model) tarafından M3.7 incelemesinde verildi; BAĞIMSIZ İNSAN DEĞİL. Küme, korumaların geliştirildiği olaylardan türetildi (iyimser).",
        "cases": cases}, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print("vaka:", len(cases), Counter((c["set"], c["expected"]) for c in cases))


if __name__ == "__main__":
    main()
