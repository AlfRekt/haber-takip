"""M3.8 etiketlerini birleştirir. v1/v2 etiket dosyalarına DOKUNMAZ.

Girdi : v3 çıktıları (outputs.json [+ heldout_outputs.json]) — ham `draft`, korumanın `removed`, nihai `final`.
Etiket: her MODEL ifadesi (korumanın çıkardığı da, geçirdiği de) için koruma kararından BAĞIMSIZ "doğruluk etiketi" (m38_labels_manual.py).
        (olay, metin) çifti v2'de aynen varsa v2 etiketi kullanılır; yoksa elle etiket zorunludur — etiketsiz ifade varsa betik HATA verir.
Çıktı : review_labels.json (nihai ifadeler için v1/v2 ile aynı biçim: E-metrikleri), guard_cases_v3.json (koruma ölçümü için ifade düzeyinde vakalar).

Kullanım: python scripts/m38_build_labels.py --outputs ../docs/eval/v3/outputs.json --heldout ../docs/eval/v3/heldout_outputs.json \
                                           --labels-out ../docs/eval/v3/review_labels.json --cases-out ../docs/eval/v3/guard_cases_v3.json
`--outputs` olarak yeniden-topraklanmış (regrounded) dosya da verilebilir: aynı doğruluk etiketleri yeni koruma kararlarına uygulanır."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m38_labels_manual as M  # noqa: E402
from m37_labels_part1 import GUARD_OVERRIDES, LABELS as V2_LABELS  # noqa: E402

DOCS = Path(__file__).resolve().parents[2] / "docs" / "eval"
V2 = DOCS / "v2"
SERIOUS = {"E1", "E2", "E3", "E4", "E8"}
BLOCK_TYPES = SERIOUS | {"E6", "G1"}  # koruma politikası: bunlar çıkarılmalı (E5 tek başına çıkarılmaz)


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def v2_known() -> dict:
    """(olay, metin) -> v2 nihai ifade etiketi (yalnızca v2'de kullanıcıya gösterilmiş ifadeler)."""
    known = {}
    outs = load(V2 / "outputs.json")
    for eid_s, ev in outs["events"].items():
        o = ev["ollama"]
        if o.get("status") != "ok":
            continue
        for i, it in enumerate(o["final"]["interpretations"], 1):
            known[(int(eid_s), it["text"])] = ([t for s, t, _ in V2_LABELS[int(eid_s)]["errors"] if s == f"I{i}"], "v2 etiketi (aynı ifade)")
    held, rev = load(V2 / "heldout_outputs.json"), load(V2 / "heldout_review.json")
    for eid_s, o in held.items():
        for i, it in enumerate(o["final"]["interpretations"], 1):
            known[(int(eid_s), it["text"])] = ([e["type"] for e in rev["errors"] if e["event"] == int(eid_s) and e["stmt"] == f"I{i}"], "v2 etiketi (aynı ifade)")
    return known


def resolve(eid, text, table, known, problems):
    if (eid, text) in known:
        return known[(eid, text)]
    hits = [e for e in table if e[0] == eid and e[1] in text]
    if len(hits) != 1:
        problems.append(f"#{eid} {'çoklu eşleşme' if hits else 'ETİKETSİZ'}: {text[:100]}")
        return None
    return hits[0][2], hits[0][3]


def process(outputs: dict, table, watch_groups, known, set_name, problems):
    events, cases = {}, []
    for eid_s, o in outputs.items():
        eid = int(eid_s)
        if o.get("status") != "ok":
            events[eid_s] = {"errors": [], "guard": []}
            continue
        d, fin, removed = o["draft"], o["final"], o["removed"]
        gone = {(r["layer"], r["text"]): r for r in removed}
        errs, guard = [], []
        fin_texts = [i["text"] for i in fin["interpretations"]]
        for it in d["interpretations"]:
            res = resolve(eid, it["text"], table, known, problems)
            if res is None:
                continue
            types, note = res
            r = gone.get(("interpretations", it["text"]))
            expected = "block" if (set(types) & BLOCK_TYPES or (r and r["code"] == "evidence")) else "allow"
            cases.append({"id": f"{set_name}-{eid}-i{len(cases) + 1}", "set": set_name, "event_id": eid, "kind": "interpretation", "text": it["text"],
                          "refs": it["basis_refs"], "evidence": it.get("evidence", ""), "expected": expected, "types": types, "why": note,
                          "removed_now": r["code"] if r else None})
            if r:
                guard.append(["tp" if expected == "block" else "fp", f"{r['code']}: {note}"])
            else:
                i = fin_texts.index(it["text"]) + 1
                errs += [{"stmt": f"I{i}", "type": t, "note": note} for t in types]
        wtypes = watch_groups.get(eid, [])
        for w in d.get("watch_items", []):
            r = gone.get(("watch_items", w))
            if r:
                res = resolve(eid, w, table, known, problems)
                if res is None:
                    continue
                types, note = res
                expected = "block" if (set(types) & BLOCK_TYPES) else "allow"
                cases.append({"id": f"{set_name}-{eid}-w{len(cases) + 1}", "set": set_name, "event_id": eid, "kind": "watch", "text": w, "refs": [],
                              "evidence": "", "expected": expected, "types": types, "why": note, "removed_now": r["code"]})
                guard.append(["tp" if expected == "block" else "fp", f"{r['code']}: {note}"])
            else:
                cases.append({"id": f"{set_name}-{eid}-w{len(cases) + 1}", "set": set_name, "event_id": eid, "kind": "watch", "text": w, "refs": [],
                              "evidence": "", "expected": "skip" if set(wtypes) & BLOCK_TYPES else "allow", "types": wtypes,
                              "why": "izleme grubu etiketi (madde düzeyinde değil)", "removed_now": None})
        if any(not gone.get(("watch_items", w)) for w in d.get("watch_items", [])):
            errs += [{"stmt": "W", "type": t, "note": "izleme grubu etiketi"} for t in wtypes]
        events[eid_s] = {"errors": errs, "guard": guard, "reviewer": "Claude (model) — bağımsız insan değil"}
    return events, cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", required=True)
    ap.add_argument("--heldout")
    ap.add_argument("--labels-out", required=True)
    ap.add_argument("--cases-out", required=True)
    a = ap.parse_args()
    known, problems = v2_known(), []
    main_out = {k: v["ollama"] for k, v in load(a.outputs)["events"].items()}
    events, cases = process(main_out, M.STATEMENTS, M.WATCH, known, "main", problems)
    held_events = {}
    if a.heldout:
        held_events, held_cases = process(load(a.heldout), M.HELDOUT_STATEMENTS, M.HELDOUT_WATCH, known, "heldout", problems)
        cases += held_cases
    if problems:
        print("\n".join(problems))
        raise SystemExit(f"{len(problems)} sorun: m38_labels_manual.py içine ekleyin / alt dizeyi benzersiz yapın")
    mock = load(V2 / "review_labels.json")["mock_rule_labels"]  # mock metni değişmedi; kural tabanlı etiketler v2 ile aynı
    Path(a.labels_out).write_text(json.dumps({
        "reviewer": "Claude (model). BAĞIMSIZ İNSAN İNCELEMESİ DEĞİL; kullanıcı örnek kontrol yapmalı.",
        "events": events, "heldout_events": held_events, "mock_rule_labels": mock}, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(a.cases_out).write_text(json.dumps({"note": "v3 model çıktılarından ifade düzeyinde doğruluk etiketli vakalar (Claude; bağımsız insan değil).",
                                            "cases": cases}, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print("vaka:", len(cases), dict(Counter((c["set"], c["expected"]) for c in cases)), "| ana küme model hata etiketi:",
          sum(len(v["errors"]) for v in events.values()))


if __name__ == "__main__":
    main()
