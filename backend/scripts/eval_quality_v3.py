"""M3.8 — Qwen3-8B kalite ÜÇÜNCÜ ölçüm (v3). AYNI 24 olaylık küme, AYNI hata tanımları (E1–E8); v1 ve v2 dosyalarının ÜZERİNE YAZMAZ.

  python scripts/eval_quality_v3.py run     --db <KOPYA.db> [--repeat-events 6 --repeat-times 2]   # docs/eval/v3/outputs.json
  python scripts/eval_quality_v3.py heldout --db <KOPYA.db>                                          # docs/eval/v3/heldout_outputs.json (v2'deki 8 görülmemiş olay)
  python scripts/eval_quality_v3.py report                                                           # v3/review_labels.json -> v3/metrics.md (v1 ↔ v2 ↔ v3)

Saklananlar ayrı ayrı: `model_raw_text` (HAM model metni), `draft` (ayrıştırılmış, korumadan ÖNCE), `removed` (korumaların çıkardıkları + neden kodu),
`final` (nihai analiz). Gerçek DB reddedilir. Yalnızca 127.0.0.1 Ollama; model indirilmez."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_quality_v2 as v2  # noqa: E402

v1 = v2.v1
V3 = Path(os.environ["EVAL_OUT_DIR"]) if os.environ.get("EVAL_OUT_DIR") else v2.OUT1 / "v3"  # M3.9: sürümlü klasöre yazmak için (mevcut v3 çıktıları korunur)
v2_dir = v2.OUT
v2.OUT = V3  # v2.cmd_run vb. çıktıyı v3 klasörüne yazsın (v2 klasörü KORUNUR)
SERIOUS = v2.SERIOUS
HELDOUT = [19, 22, 24, 27, 34, 36, 40, 45]  # v2'de seçilen görülmemiş gerçek olaylar (seçim sonuca bakılmadan yapılmıştı)


def cmd_heldout(args):
    from app.analysis.providers.ollama import OllamaProvider
    from app.config import settings
    from app.models import Event

    db = v1.open_ro(args.db)
    ollama = OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                            num_predict=settings.ollama_num_predict, timeout=settings.ollama_timeout_seconds)
    ok, why = ollama.status()
    if not ok:
        raise SystemExit(f"Yerel model kullanılamıyor: {why}")
    out = {}
    for eid in HELDOUT:
        e = db.get(Event, eid)
        r = v2.run_one(db, eid, ollama)
        out[str(eid)] = {"title": e.title, "source_types": sorted({s.source_type for s in e.sources}), **r}
        print(f"held-out #{eid:<3} {r['status']:<12} {r.get('seconds', '-')} sn  çıkarılan={len(r.get('removed', []))}", flush=True)
    V3.mkdir(parents=True, exist_ok=True)
    (V3 / "heldout_outputs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def cmd_report(_):
    es = json.loads((V3 / "eval_set.json").read_text(encoding="utf-8"))
    o3 = json.loads((V3 / "outputs.json").read_text(encoding="utf-8"))
    labels = json.loads((V3 / "review_labels.json").read_text(encoding="utf-8"))
    m1 = json.loads((v2.OUT1 / "metrics.json").read_text(encoding="utf-8"))["totals"]["ollama"] if (v2.OUT1 / "metrics.json").exists() else None
    m2j = json.loads((v2_dir / "metrics.json").read_text(encoding="utf-8"))
    q2 = m2j["totals"]["ollama"]
    q1 = m1 or json.loads((v2.OUT1 / "M3.6_metrics.json").read_text(encoding="utf-8"))["totals"]["ollama"]
    rev = labels["events"]
    types = list(v1.ERROR_TYPES)
    t = Counter()
    per_event, strat, ser_events = [], defaultdict(Counter), []
    guard_removed, removed_review = Counter(), Counter()
    for item in es["events"]:
        eid = str(item["event_id"])
        o = o3["events"][eid]["ollama"]
        all_errs = rev.get(eid, {}).get("errors", [])
        errs = [e for e in all_errs if e["type"] != "G1"]  # G1 = M3.8'e özgü ek etiket; v1/v2 E-metriklerine KATILMAZ (ayrı satır)
        t["g1_labels"] += len(all_errs) - len(errs)
        n = len(v1.statements(o["final"])) if o["status"] == "ok" else 0
        flagged = {e["stmt"] for e in errs}
        t["events"] += 1; t["ok"] += o["status"] == "ok"; t["statements"] += n; t["errors"] += len(errs); t["stmts_with_error"] += len(flagged)
        t["clean_events"] += (o["status"] == "ok" and not errs); t["seconds"] += o.get("seconds") or 0
        t["interpretations"] += len(o.get("final", {}).get("interpretations", []))
        t["events_without_interp"] += (o["status"] == "ok" and not o["final"]["interpretations"])
        sev = [e for e in errs if e["type"] in SERIOUS]
        t["serious_errors"] += len(sev)
        if sev:
            ser_events.append(eid)
        for e in errs:
            t["type_" + e["type"]] += 1
            strat[item["stratum"]][e["type"]] += 1
        strat[item["stratum"]]["_events"] += 1; strat[item["stratum"]]["_clean"] += (not errs)
        strat[item["stratum"]]["_serious_events"] += bool(sev); strat[item["stratum"]]["_stmts"] += n
        per_event.append({"id": eid, "stratum": item["stratum"], "title": item["title"][:60], "errors": len(errs), "serious": len(sev),
                          "types": dict(Counter(e["type"] for e in errs)), "removed": len(o.get("removed", [])), "seconds": o.get("seconds"), "statements": n})
        for r in o.get("removed", []):
            guard_removed[r["code"]] += 1
        for kind, _n in rev.get(eid, {}).get("guard", []):
            removed_review[kind] += 1

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "-"

    def sev(x):
        return sum(x.get("type_" + k, 0) for k in SERIOUS)
    L = ["# M3.8 — v3 metrikleri (review_labels.json'dan)", "", "## Toplam: v1 (M3.6) ↔ v2 (M3.7) ↔ v3 (M3.8), AYNI 24 olay, AYNI tanımlar", "",
         "| Ölçü | v1 | v2 | **v3** |", "|---|---|---|---|",
         f"| Analiz edilen olay | {q1['ok']}/{q1['events']} | {q2['ok']}/{q2['events']} | {t['ok']}/{t['events']} |",
         f"| Toplam ifade | {q1['statements']} | {q2['statements']} | {t['statements']} |",
         f"| Hata etiketi (tümü) | {q1['errors']} | {q2['errors']} | {t['errors']} |",
         f"| Hatasız ifade oranı (tüm ifadeler; kodla üretilenler dahil) | {pct(q1['statements'] - q1['stmts_with_error'], q1['statements'])} | {pct(q2['statements'] - q2['stmts_with_error'], q2['statements'])} | {pct(t['statements'] - t['stmts_with_error'], t['statements'])} |",
         f"| Hatasız olay | {q1['clean_events']}/{q1['events']} | {q2['clean_events']}/{q2['events']} | {t['clean_events']}/{t['events']} |",
         f"| **Ciddi hata (E1–E4, E8) sayısı** | {sev(q1)} | {sev(q2)} | **{t['serious_errors']}** |",
         f"| Ciddi hata içeren olay | 15/24 | {len(m2j['serious_events']['ollama'])}/24 | {len(ser_events)}/{t['events']} |",
         f"| Model yorum sayısı | 62 | 37 | {t['interpretations']} |",
         f"| Hiç model yorumu kalmayan olay | - | 8 | {t['events_without_interp']} |",
         f"| G1 (çekinceli ama kaynakta olmayan özgü iddia; E-metriğine dahil değil) | - | - | {t['g1_labels']} |",
         f"| Ortalama süre (sn) | {q1['seconds'] / max(q1['ok'], 1):.1f} | {q2['seconds'] / max(q2['ok'], 1):.1f} | {t['seconds'] / max(t['ok'], 1):.1f} |", ""]
    L += ["## Hata türüne göre", "", "| Tür | Açıklama | v1 | v2 | v3 |", "|---|---|---|---|---|"]
    for k, d in v1.ERROR_TYPES.items():
        L.append(f"| {k}{' (ciddi)' if k in SERIOUS else ''} | {d} | {q1.get('type_' + k, 0)} | {q2.get('type_' + k, 0)} | {t.get('type_' + k, 0)} |")
    L += ["", "## Katmana göre — v3", "", "| Katman | Olay | Hatasız | Ciddi hatalı olay | İfade | " + " | ".join(types) + " |", "|---|---|---|---|---|" + "---|" * len(types)]
    for s_name, c in strat.items():
        L.append(f"| {s_name} | {c['_events']} | {c['_clean']} | {c['_serious_events']} | {c['_stmts']} | " + " | ".join(str(c.get(k, 0)) for k in types) + " |")
    L += ["", "## Olay bazında (v3)", "", "| # | Katman | Başlık | hata | ciddi | tür | koruma çıkardı | sn |", "|---|---|---|---|---|---|---|---|"]
    for r in per_event:
        L.append(f"| {r['id']} | {r['stratum']} | {r['title']} | {r['errors']} | {r['serious']} | {', '.join(f'{k}×{v}' for k, v in sorted(r['types'].items())) or '-'} | {r['removed']} | {r['seconds']} |")
    L += ["", "## Korumaların çıkardığı ifadeler (v3)", "", f"- Çıkarılan toplam: {sum(guard_removed.values())}; nedene göre: {dict(guard_removed)}",
          f"- İnsan (Claude) incelemesi: yerinde {removed_review['tp']}, yerinde-gerekçe-yanlış {removed_review['tp_wrong_reason']}, **yersiz (yanlış pozitif) {removed_review['fp']}**", ""]
    hp = V3 / "heldout_outputs.json"
    if hp.exists() and labels.get("heldout_events"):
        ho = json.loads(hp.read_text(encoding="utf-8"))
        he = labels["heldout_events"]
        h_ser = [(k, e["stmt"], e["type"]) for k, v in he.items() for e in v["errors"] if e["type"] in SERIOUS]
        h_fp = sum(1 for v in he.values() for g in v["guard"] if g[0] == "fp")
        h_rm = sum(len(o.get("removed", [])) for o in ho.values())
        h_int = sum(len(o["final"]["interpretations"]) for o in ho.values())
        h_none = [k for k, o in ho.items() if not o["final"]["interpretations"]]
        L += ["## Görülmemiş (held-out) 8 gerçek olay — hedef hesaplamasına dahil DEĞİL, genelleme göstergesi", "",
              f"- Ciddi hata (E1–E4, E8): {len(h_ser)} {h_ser}", f"- Korumanın çıkardığı: {h_rm}; bunlardan yersiz (yanlış pozitif): {h_fp}",
              f"- Nihai model yorumu: {h_int}; hiç yorumu kalmayan olay: {len(h_none)} {h_none}", ""]
    det = o3.get("determinism", {})
    n_ev = len(det)
    runs = sum(len(v["raw_text_identical"]) for v in det.values())
    L += ["## Deterministiklik (temperature=0, seed=0; tek başına kanıt sayılmaz)", "",
          f"- {n_ev} olay × (1 + {runs // max(n_ev, 1)}) koşu: ham model metni tüm koşularda aynı: {sum(1 for v in det.values() if all(v['raw_text_identical']))}/{n_ev}; "
          f"nihai analiz tüm koşularda aynı: {sum(1 for v in det.values() if all(v['final_identical']))}/{n_ev}",
          f"- Ek koşuların ham metni ilk koşuyla aynı: {sum(sum(v['raw_text_identical']) for v in det.values())}/{runs}", ""]
    ctr = o3.get("controls", {})
    L += ["## Analiz dışı kontroller", "", f"- Reddedilen: {sum(1 for v in ctr.values() if str(v).startswith('reddedildi'))}/{len(ctr)}", ""]
    (V3 / "metrics.md").write_text("\n".join(L), encoding="utf-8")
    (V3 / "metrics.json").write_text(json.dumps({"totals": dict(t), "per_event": per_event, "serious_events": ser_events,
                                                 "guard_removed": dict(guard_removed), "removed_review": dict(removed_review),
                                                 "by_stratum": {s: dict(c) for s, c in strat.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--db", required=True)
    r.add_argument("--repeat-events", type=int, default=6)
    r.add_argument("--repeat-times", type=int, default=2)
    h = sub.add_parser("heldout")
    h.add_argument("--db", required=True)
    sub.add_parser("report")
    a = ap.parse_args()
    {"run": v2.cmd_run, "heldout": cmd_heldout, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
