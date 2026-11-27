"""Etiket bölümlerini birleştirir -> docs/eval/review_labels.json. Mock için KURAL TABANLI etiketleme (şablon bir kez incelendi):
  * olgu: üst veriden — doğru (hata yok); kaynak iddiası: 'Başlığa göre: «…»' — doğru, doğrulanmadı işaretli
  * yorum: why_it_matters / scenario_positive / scenario_negative şablon cümleleri HER olayda aynıdır → E5 (olaya özgü değil, şablon);
    mechanism: konu cümlesi genel → E5 (konu sınıflanamadıysa 'tanımlanamaz' diyen dürüst cümle → hata yok);
    affected: üst veriden şirket listesi → hata yok
  * karşı argüman: 'tek bir kaynak kümesine dayanıyor' — ≥2 bağımsız kaynaklı olaylarda (m36_labels_part3.MOCK_MULTI_SOURCE) YANLIŞ → E7
  * bilinmeyen: dürüst/şablon — hata yok
Not: bu değerlendirme Claude (model) tarafından yapıldı; bağımsız insan incelemesi DEĞİLDİR."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m36_labels_part1 as p1  # noqa: E402
import m36_labels_part2 as p2  # noqa: E402
import m36_labels_part3 as p3  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "docs" / "eval"
DEFAULT_MECH = "etki mekanizması bu şablonda tanımlanamaz"
outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))

events, merged = {}, {**p1.LABELS, **p2.LABELS, **p3.LABELS}
assert len(merged) == len(es["events"]) == 24, (len(merged), len(es["events"]))
for item in es["events"]:
    eid = item["event_id"]
    lab = merged[eid]
    events[str(eid)] = {
        "errors": [{"stmt": s, "type": t, "note": n} for s, t, n in lab["errors"]],
        "guard": [list(g) for g in lab["guard"]],
        "reviewer": "Claude (model) — bağımsız insan değil",
    }
    # etiket hangi ifadeye işaret ediyorsa o ifade gerçekten var mı? (yanlış kimlik yazımını yakalar)
    final = outs["events"][str(eid)]["ollama"]["final"]
    have = {f"{p}{i}" for p, key in (("F", "facts"), ("C", "source_claims"), ("I", "interpretations"), ("K", "counterarguments"), ("U", "unknowns"))
            for i in range(1, len(final[key]) + 1)}
    for s, t, n in lab["errors"]:
        assert s in have, f"#{eid}: {s} yok"

mock = {}
for item in es["events"]:
    eid = str(item["event_id"])
    m = outs["events"][eid]["mock"]["final"]
    errs = []
    for i, it in enumerate(m["interpretations"], 1):
        if it["kind"] in ("why_it_matters", "scenario_positive", "scenario_negative"):
            errs.append({"stmt": f"I{i}", "type": "E5", "note": "şablon cümle, olaya özgü değil"})
        elif it["kind"] == "mechanism" and DEFAULT_MECH not in it["text"]:
            errs.append({"stmt": f"I{i}", "type": "E5", "note": "konu şablonu, olaya özgü değil"})
    if item["event_id"] in p3.MOCK_MULTI_SOURCE:
        errs.append({"stmt": "K1", "type": "E7", "note": "'tek bir kaynak kümesine dayanıyor' ama ≥2 bağımsız kaynak var"})
    mock[eid] = errs

(OUT / "review_labels.json").write_text(json.dumps({
    "reviewer": "Claude (model). BAĞIMSIZ İNSAN İNCELEMESİ DEĞİL; kullanıcı örnek kontrol yapmalı.",
    "rubric": "docs/eval/M3.6_report.md §Ölçüm tanımı", "events": events, "mock_rule_labels": mock}, ensure_ascii=False, indent=1), encoding="utf-8")
print("yazıldı:", OUT / "review_labels.json", "| qwen hata:", sum(len(v["errors"]) for v in events.values()), "| mock hata:", sum(len(v) for v in mock.values()))
