"""v2 etiketlerini birleştirir -> docs/eval/v2/review_labels.json. v1 etiketlerine/dosyalarına DOKUNMAZ.
Qwen etiketleri: scripts/m37_labels_part*.py (insan incelemesi = Claude, BAĞIMSIZ İNSAN DEĞİL). Hata türleri ve tanımlar v1 ile AYNI (E1–E8).
Mock etiketleri: v1 ile AYNI kural tabanlı yöntem (m36_build_labels.py başlığına bakın) — mock metni v2'de değişmedi (yalnızca `generic` bayrağı eklendi).
Kodla üretilen katmanlar (olgu, kaynak iddiası, karşı argüman, bilinmeyen) için otomatik doğrulama `eval_quality_v2.py auto` ve
şablon incelemesi: her şablonun gerçek üst veriye karşı doğruluğu testlerle (test_m37_fixes.py) sınanır; olay bazında sapma bulunursa
buraya 'errors' olarak YAZILIR (aşağıdaki LABELS)."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m36_labels_part3 as v1p3  # noqa: E402  (MOCK_MULTI_SOURCE kümesi)

OUT = Path(__file__).resolve().parents[2] / "docs" / "eval" / "v2"
DEFAULT_MECH = "etki mekanizması bu şablonda tanımlanamaz"
outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))

merged = {}
for mod in ("m37_labels_part1", "m37_labels_part2", "m37_labels_part3"):
    try:
        merged.update(importlib.import_module(mod).LABELS)
    except ModuleNotFoundError:
        pass
assert len(merged) == len(es["events"]) == 24, f"Etiketli olay sayısı {len(merged)} (24 olmalı)"

events = {}
for item in es["events"]:
    eid = item["event_id"]
    lab = merged[eid]
    final = outs["events"][str(eid)]["ollama"].get("final", {})
    have = {f"{p}{i}" for p, key in (("F", "facts"), ("C", "source_claims"), ("I", "interpretations"), ("K", "counterarguments"), ("U", "unknowns"))
            for i in range(1, len(final.get(key, [])) + 1)} | {"W"}
    for s, t, n in lab["errors"]:
        assert s in have, f"#{eid}: {s} yok"
    removed = outs["events"][str(eid)]["ollama"].get("removed", [])
    overrides = {}
    for mod in ("m37_labels_part1", "m37_labels_part2", "m37_labels_part3"):
        try:
            overrides.update(importlib.import_module(mod).GUARD_OVERRIDES)
        except (ModuleNotFoundError, AttributeError):
            pass
    guard = [list(overrides.get((eid, k), ("tp", r["reason"][:90]))) for k, r in enumerate(removed)]
    events[str(eid)] = {"errors": [{"stmt": s, "type": t, "note": n} for s, t, n in lab["errors"]], "guard": guard,
                        "reviewer": "Claude (model) — bağımsız insan değil"}

mock = {}
for item in es["events"]:
    eid = str(item["event_id"])
    m = outs["events"][eid]["mock"]["final"]
    errs = []
    for i, it in enumerate(m["interpretations"], 1):
        if it["kind"] in ("why_it_matters", "scenario_positive", "scenario_negative"):
            errs.append({"stmt": f"I{i}", "type": "E5", "note": "şablon cümle, olaya özgü değil (artık generic=true ile etiketli)"})
        elif it["kind"] == "mechanism" and DEFAULT_MECH not in it["text"]:
            errs.append({"stmt": f"I{i}", "type": "E5", "note": "konu şablonu, olaya özgü değil (generic=true)"})
    if item["event_id"] in v1p3.MOCK_MULTI_SOURCE:
        errs.append({"stmt": "K1", "type": "E7", "note": "'tek bir kaynak kümesine dayanıyor' ama ≥2 bağımsız kaynak var (mock metni değişmedi)"})
    mock[eid] = errs

(OUT / "review_labels.json").write_text(json.dumps({
    "reviewer": "Claude (model). BAĞIMSIZ İNSAN İNCELEMESİ DEĞİL; kullanıcı örnek kontrol yapmalı.",
    "events": events, "mock_rule_labels": mock}, ensure_ascii=False, indent=1), encoding="utf-8")
print("yazıldı:", OUT / "review_labels.json", "| qwen hata:", sum(len(v["errors"]) for v in events.values()), "| mock hata:", sum(len(v) for v in mock.values()))
