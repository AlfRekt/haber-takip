"""M3.8 — Korumaları ETİKETLİ ifade kümesi üzerinde ölçer: her koruma için üç grup.

  TP  doğru engellenen: beklenen=block ve bu koruma çıkardı
  FN  hatalı olduğu hâlde geçen: beklenen=block ama hiçbir koruma çıkarmadı
  FP  doğru olduğu hâlde yanlışlıkla silinen: beklenen=allow ama bu koruma çıkardı
(Bir ifade birden çok korumadan geçmeyecekse ilk başarısız olan koruma sayılır; sıra service.ground_detailed içindeki sıradır.)

Kullanım (backend/ içinden):
  python scripts/eval_guards.py --db <KOPYA.db> [--cases ../docs/eval/v3/guard_cases.json] [--synthetic ../docs/eval/v3/synthetic_cases.json]
                                [--out ../docs/eval/v3/guard_<ad>.json] [--md ../docs/eval/v3/guard_<ad>.md] [--label "ad"]
Gerçek veritabanı reddedilir. Hiçbir model çağrılmaz (yalnızca koruma kodu çalışır).
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_quality as v1  # noqa: E402
from app.analysis import service  # noqa: E402
from app.analysis.provider import AnalysisInput  # noqa: E402
from app.analysis.schema import AnalysisContent, Interpretation, SourceRef  # noqa: E402
from app.models import Event  # noqa: E402


def synthetic_input(spec: dict) -> AnalysisInput:
    refs, notes, pubs = [], {}, {}
    for i, s in enumerate(spec["sources"], 1):
        r = f"S{i}"
        refs.append(SourceRef(ref=r, source_id=i, url=f"https://example.invalid/{r}", publisher=s["publisher"],
                              source_type=s.get("source_type", "news"), title=s.get("title"), published_at=s.get("published_at", "2026-09-01T10:00:00"),
                              contradicts=bool(s.get("contradicts", False))))
        if s.get("publisher_claim"):
            pubs[r] = s["publisher_claim"]
        if s.get("system_note"):
            notes[r] = s["system_note"]
    return AnalysisInput(
        event_id=0, title=spec.get("event_title") or spec["sources"][0].get("title") or "", event_type=spec.get("event_type", "other"),
        topic_label=spec.get("topic", "Sınıflandırılmamış"), companies=tuple(spec.get("companies", ())), sectors=tuple(spec.get("sectors", ())),
        countries=tuple(spec.get("countries", ())), event_date=spec.get("event_date", ""), verification_status="single_source",
        support_level=spec.get("support_level", "limited"), sources=tuple(refs), source_notes={**notes, **pubs}, publisher_claims=pubs)


def evaluate(cases: list[dict], db, label: str = "") -> dict:
    by_group = defaultdict(list)
    for c in cases:
        by_group[(c["set"], c["event_id"] if c["set"] != "synthetic" else c["group"])].append(c)
    results = []
    for (_, key), group in by_group.items():
        if group[0]["set"] == "synthetic":
            data = synthetic_input(group[0]["spec"])
        else:
            data = service.prepare(db.get(Event, key), False)[0]
        corpus = service.build_corpus(data)
        interps = [c for c in group if c["kind"] == "interpretation"]
        content = AnalysisContent(
            interpretations=[Interpretation(kind="why_it_matters", text=c["text"], basis_refs=c["refs"], evidence=c["evidence"]) for c in interps],
            watch_items=[c["text"] for c in group if c["kind"] == "watch"])
        _, removed = service.ground_detailed(content, {r.ref for r in data.sources}, data.support_level, corpus)
        gone = {(r["layer"], r["text"]): r for r in removed}
        for c in group:
            layer = "interpretations" if c["kind"] == "interpretation" else "watch_items"
            r = gone.get((layer, c["text"]))
            results.append({**{k: c[k] for k in ("id", "set", "event_id", "kind", "text", "expected", "why")}, "blocked": r is not None,
                            "code": r["code"] if r else None, "reason": r["reason"] if r else None, "group": c.get("group")})
    return {"label": label, "results": results}


def summarize(res: dict) -> dict:
    out = {}
    for scope in ("main", "heldout", "synthetic", "observed", "all"):
        rows = [r for r in res["results"] if r["expected"] != "skip" and (scope == "all" or r["set"] == scope or (scope == "observed" and r["set"] in ("main", "heldout")))]
        if not rows:
            continue
        blocks = [r for r in rows if r["expected"] == "block"]
        allows = [r for r in rows if r["expected"] == "allow"]
        tp = [r for r in blocks if r["blocked"]]
        fn = [r for r in blocks if not r["blocked"]]
        fp = [r for r in allows if r["blocked"]]
        per_code = defaultdict(lambda: {"tp": 0, "fp": 0})
        for r in tp:
            per_code[r["code"]]["tp"] += 1
        for r in fp:
            per_code[r["code"]]["fp"] += 1
        out[scope] = {"n": len(rows), "block_cases": len(blocks), "allow_cases": len(allows), "tp": len(tp), "fn": len(fn), "fp": len(fp),
                      "recall": round(len(tp) / len(blocks), 3) if blocks else None, "over_deletion": round(len(fp) / len(allows), 3) if allows else None,
                      "per_code": {k: v for k, v in sorted(per_code.items())},
                      "fn_ids": [r["id"] for r in fn], "fp_ids": [r["id"] for r in fp]}
    out["skipped"] = sum(1 for r in res["results"] if r["expected"] == "skip")
    return out


def rescore(res: dict, cases: list[dict]) -> dict:
    """Kayıtlı koruma sonuçlarını (blocked/code) DEĞİŞTİRMEDEN, güncel `expected` etiketleriyle yeniden puanlar (etiket düzeltmeleri için)."""
    exp = {c["id"]: c["expected"] for c in cases}
    return {**res, "results": [{**r, "expected": exp.get(r["id"], r["expected"])} for r in res["results"]]}


def to_md(res: dict, summ: dict) -> str:
    L = [f"# Koruma ölçümü — {res['label']}", "", "TP doğru engellenen · FN hatalı olduğu hâlde geçen · FP doğru olduğu hâlde yanlışlıkla silinen.", ""]
    L += ["| Kapsam | Vaka | Hatalı vaka | Doğru vaka | **TP** | **FN** | **FP** | Yakalama | Aşırı silme |", "|---|---|---|---|---|---|---|---|---|"]
    for k in ("main", "heldout", "observed", "synthetic", "all"):
        if k in summ:
            s = summ[k]
            L.append(f"| {k} | {s['n']} | {s['block_cases']} | {s['allow_cases']} | {s['tp']} | {s['fn']} | {s['fp']} | "
                     f"{s['recall']:.0%} | {s['over_deletion']:.0%} |" if s['recall'] is not None and s['over_deletion'] is not None else
                     f"| {k} | {s['n']} | {s['block_cases']} | {s['allow_cases']} | {s['tp']} | {s['fn']} | {s['fp']} | "
                     f"{'-' if s['recall'] is None else format(s['recall'], '.0%')} | {'-' if s['over_deletion'] is None else format(s['over_deletion'], '.0%')} |")
    L += ["", f"Ölçüme katılmayan (etiket ifade düzeyinde verilemedi): {summ['skipped']}", ""]
    for scope in ("observed", "synthetic"):
        if scope in summ:
            L += [f"## Koruma bazında ({scope})", "", "| Koruma kodu | TP (doğru engellenen) | FP (yanlışlıkla silinen) |", "|---|---|---|"]
            for code, v in summ[scope]["per_code"].items():
                L.append(f"| {code} | {v['tp']} | {v['fp']} |")
            L += ["", f"- Hatalı olduğu hâlde GEÇEN (FN): {', '.join(summ[scope]['fn_ids']) or 'yok'}",
                  f"- Doğru olduğu hâlde SİLİNEN (FP): {', '.join(summ[scope]['fp_ids']) or 'yok'}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--cases", default=str(v1.OUT / "v3" / "guard_cases.json"))
    ap.add_argument("--synthetic", default=None)
    ap.add_argument("--out")
    ap.add_argument("--md")
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    db = v1.open_ro(a.db)
    cases = json.loads(Path(a.cases).read_text(encoding="utf-8"))["cases"]
    if a.synthetic:
        cases += json.loads(Path(a.synthetic).read_text(encoding="utf-8"))["cases"]
    res = evaluate(cases, db, a.label)
    summ = summarize(res)
    res["summary"] = summ
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    md = to_md(res, summ)
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
