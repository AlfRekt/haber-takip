"""M3.7 — Qwen3-8B kalite YENİDEN değerlendirmesi (v2). AYNI 24 olaylık küme, AYNI hata tanımları; v1 dosyalarının ÜZERİNE YAZMAZ.

  python scripts/eval_quality_v2.py run    --db <KOPYA.db> [--repeat-events 6 --repeat-times 2]   # docs/eval/v2/outputs.json
  python scripts/eval_quality_v2.py sheet                                                          # docs/eval/v2/review_sheet.md
  python scripts/eval_quality_v2.py auto                                                           # otomatik denetimler (insan incelemesi DEĞİL)
  python scripts/eval_quality_v2.py report                                                         # v2/review_labels.json -> v2/metrics.md (+ v1 karşılaştırma)

Saklananlar (ayrı ayrı): `model_raw_text` (modelin döndürdüğü HAM metin), `draft` (ayrıştırılmış + kodla üretilen katmanlar, korumadan ÖNCE),
`removed` (korumaların çıkardığı ifadeler + neden kodu), `final` (nihai analiz). Gerçek DB reddedilir; kopya salt okunur açılır.
"""
import argparse
import json
import re
import shutil
import sys
import time
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_quality as v1  # noqa: E402  (open_ro, statements, text_of, ERROR_TYPES)
from app.analysis import guards, service  # noqa: E402
from app.analysis.concepts import fold, ungrounded_concepts  # noqa: E402
from app.analysis.errors import ProviderError  # noqa: E402
from app.analysis.mock import MockProvider  # noqa: E402
from app.analysis.providers.ollama import OllamaProvider  # noqa: E402
from app.config import settings  # noqa: E402
from app.models import Event  # noqa: E402

OUT1 = v1.OUT
OUT = OUT1 / "v2"
SERIOUS = {"E1", "E2", "E3", "E4", "E8"}


def run_one(db, event_id: int, provider) -> dict:
    e = db.get(Event, event_id)
    res = {"provider": provider.name, "model": provider.model, "prompt_version": provider.prompt_version}
    data, eligible, excluded, reason = service.prepare(e, provider.external)
    res.update(support_level=data.support_level, support_reason=reason, sources=v1.src_view(e, data.sources))
    if data.support_level == "insufficient":
        return {**res, "status": "not_analyzable", "error": "AI girdisine alınabilecek kaynak yok"}
    t0 = time.monotonic()
    try:
        draft = provider.analyze(data)
    except ProviderError as exc:
        return {**res, "status": "provider_error", "error_type": type(exc).__name__, "error": str(exc)[:300],
                "seconds": round(time.monotonic() - t0, 2), "model_raw_text": getattr(provider, "last_model_text", "")}
    secs = round(time.monotonic() - t0, 2)
    corpus = service.build_corpus(data) if getattr(provider, "guards", True) else None
    final, removed = service.ground_detailed(draft, {r.ref for r in data.sources}, data.support_level, corpus)
    return {**res, "status": "ok", "seconds": secs, "model_raw_text": getattr(provider, "last_model_text", ""),
            "draft": draft.model_dump(), "removed": removed, "final": final.model_dump()}


def cmd_run(args):
    db = v1.open_ro(args.db)
    es = json.loads((OUT1 / "eval_set.json").read_text(encoding="utf-8"))  # AYNI küme
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT1 / "eval_set.json", OUT / "eval_set.json")
    ollama = OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                            num_predict=settings.ollama_num_predict, timeout=settings.ollama_timeout_seconds)
    ok, why = ollama.status()
    if not ok:
        raise SystemExit(f"Yerel model kullanılamıyor: {why}")
    mock = MockProvider()
    out = {"created": datetime.now(UTC).isoformat(timespec="seconds"),
           "ollama": {"model": ollama.model, "prompt_version": ollama.prompt_version, "num_ctx": ollama.num_ctx, "num_predict": ollama.num_predict,
                      "temperature": 0, "seed": 0},
           "events": {}, "controls": {}, "determinism": {}}
    for item in es["events"]:
        eid = item["event_id"]
        out["events"][str(eid)] = {"mock": run_one(db, eid, mock), "ollama": run_one(db, eid, ollama)}
        o = out["events"][str(eid)]["ollama"]
        print(f"#{eid:<3} ollama={o['status']:<12} {o.get('seconds', '-')} sn  çıkarılan={len(o.get('removed', []))}", flush=True)
    for c in es["reject_controls"]:
        try:
            service._load_event(db, c["event_id"])
            out["controls"][str(c["event_id"])] = "KABUL EDİLDİ (beklenmedik)"
        except service.NotAnalyzable as exc:
            out["controls"][str(c["event_id"])] = f"reddedildi: {exc}"
    for item in es["events"][: args.repeat_events]:  # deterministiklik: aynı girdi, K ek koşu
        eid = item["event_id"]
        first = out["events"][str(eid)]["ollama"]
        runs = [run_one(db, eid, ollama) for _ in range(args.repeat_times)]
        out["determinism"][str(eid)] = {
            "runs": 1 + len(runs),
            "raw_text_identical": [r.get("model_raw_text") == first.get("model_raw_text") for r in runs],
            "final_identical": [r.get("final") == first.get("final") for r in runs],
            "interp_count": [len(first.get("final", {}).get("interpretations", []))] + [len(r.get("final", {}).get("interpretations", [])) for r in runs],
        }
    (OUT / "outputs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yazıldı:", OUT / "outputs.json")


# ------------------------------------------------------------------ inceleme sayfası
def cmd_sheet(_):
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
    L = ["# M3.7 — İnsan inceleme sayfası (v2): kaynak başlıkları ↔ üretilen ifadeler", "",
         "Etiket: **[KOD]** kodla üretilen katman · **[MODEL]** modelin yazdığı ve korumalardan geçen ifade. Kimlikler: F olgu · C kaynak iddiası · "
         "I AI yorumu · K karşı argüman · U bilinmeyen. Korumadan geçen ifade doğru varsayılmaz.", ""]
    for item in es["events"]:
        eid = str(item["event_id"])
        o = outs["events"][eid]["ollama"]
        L += [f"## #{eid} [{item['stratum']}] {item['title'][:110]}"]
        for s in o.get("sources", []):
            L.append(f"- **{s['ref']}** {s['publisher']} [{s['source_type']}] «{s['title']}» · yayın: {s['published_at']}"
                     + (" · **ÇELİŞİYOR**" if s.get("contradicts") else "") + (f" · sistem notu/iddia: {(s.get('note') or '')[:90]}" if s.get("note") else ""))
        L += ["", f"### Qwen3-8B v2 — {o['status']} · {o.get('seconds', '-')} sn · destek: {o.get('support_level')}"]
        if o["status"] != "ok":
            L += [f"- HATA: {o.get('error')}", ""]
            continue
        for sid, layer, it in v1.statements(o["final"]):
            tag = "[MODEL]" if layer == "AI yorumu" else "[KOD]" if layer in ("olgu", "kaynak iddiası", "karşı argüman", "bilinmeyen") else ""
            extra = ""
            if layer == "AI yorumu":
                extra = f" [{it['kind']}] · dayanak alıntı: «{it.get('evidence', '')}»"
            if layer == "karşı argüman":
                extra = f" ({it.get('basis')})"
            if layer == "bilinmeyen" and it.get("origin") == "guard":
                tag = "[KORUMA]"
            L.append(f"- {sid} {tag} ({layer}){extra}: {v1.text_of(it)}")
        if o["final"].get("watch_items"):
            L.append("- W [MODEL] (izleme): " + " | ".join(o["final"]["watch_items"]))
        if o["removed"]:
            L.append(f"- **KORUMA ÇIKARDI ({len(o['removed'])}):**")
            L += [f"  - ✂ [{r['layer']}/{r['code']}] {r['text'][:200]}  ← {r['reason'][:140]}" for r in o["removed"]]
        L.append("")
    (OUT / "review_sheet.md").write_text("\n".join(L), encoding="utf-8")
    print("yazıldı:", OUT / "review_sheet.md")


# ------------------------------------------------------------------ otomatik denetimler
def cmd_auto(args):
    """İNSAN İNCELEMESİ DEĞİL. Nihai çıktıda: atıf doğruluğu, kaynakta olmayan sayı/ad/yüksek riskli kavram taraması, yapı kuralları."""
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
    res = {"events": {}, "totals": Counter()}
    db = v1.open_ro(args.db)
    for item in es["events"]:
        eid = str(item["event_id"])
        o = outs["events"][eid]["ollama"]
        ev = db.get(Event, item["event_id"])
        meta = [ev.title, *(ev.companies or []), *(ev.sectors or []), *(ev.countries or [])]  # modele verilen olay üst verisi de GİRDİDİR
        if o["status"] != "ok":
            res["events"][eid] = {"status": o["status"]}
            continue
        f = o["final"]
        srcs = {s["ref"]: s for s in o["sources"]}
        src_text = {r: fold(" ".join(x for x in (s["title"], s.get("note")) if x)) for r, s in srcs.items()}
        all_src = " ".join(meta + list(src_text.values()))
        corpus = guards.Corpus.build(meta + [s["title"] or "" for s in srcs.values()] + [s["publisher"] for s in srcs.values()]
                                     + [s["published_at"] or "" for s in srcs.values()] + [s.get("note") or "" for s in srcs.values()])
        bad = defaultdict(list)
        stmts = [(k, x) for k in ("facts", "source_claims", "interpretations", "counterarguments") for x in f[k]]
        for k, x in stmts:
            refs = x.get("source_refs") or x.get("basis_refs") or []
            for r in refs:
                bad["cit_unknown_ref"] += [] if r in srcs else [f"{k}:{r}"]
            if not refs:
                bad["cit_missing"].append(k)
            if k == "source_claims":
                pubs = {srcs[r]["publisher"] for r in refs if r in srcs}
                if x["attributed_to"] not in pubs:
                    bad["cit_wrong_publisher"].append(x["text"][:60])
                if x.get("verified"):
                    bad["claim_verified"].append(x["text"][:60])
            if k == "interpretations":
                ev = fold(x.get("evidence", "")).strip(" \"'«»“”.,;:!?-–—")
                if not ev or not any(ev in src_text.get(r, "") for r in refs):
                    bad["evidence_not_in_source"].append(x["text"][:60])
                if guards.unhedged_sentences(x["text"]) or any(w for w in []):
                    bad["unhedged_legacy"].append(x["text"][:60])
            text = x["text"]
            for n in guards.ungrounded_numbers(text, corpus):
                bad["number_not_in_source"].append(f"{n}: {text[:50]}")
            if k in ("facts", "source_claims") or k == "interpretations":
                for t in guards.ungrounded_terms(text, corpus):
                    bad["name_not_in_source"].append(f"{t}: {text[:50]}")
            if k == "interpretations":
                for name, w in ungrounded_concepts(text, all_src):
                    bad["concept_not_in_source"].append(f"{name}: {text[:50]}")
        for w in f.get("watch_items", []):
            for name, _w in ungrounded_concepts(w, all_src):
                bad["concept_not_in_source"].append(f"watch {name}: {w[:50]}")
        res["events"][eid] = {k: v for k, v in bad.items()}
        for k, v in bad.items():
            res["totals"][k] += len(v)
        res["totals"]["statements_checked"] += len(stmts)
    res["totals"] = dict(res["totals"])
    (OUT / "auto_checks.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["totals"], ensure_ascii=False, indent=1))
    for eid, v in res["events"].items():
        if any(k != "status" for k in v):
            print(f"#{eid}:", {k: x for k, x in v.items() if x})


# ------------------------------------------------------------------ rapor
def cmd_report(_):
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
    labels = json.loads((OUT / "review_labels.json").read_text(encoding="utf-8"))
    m1 = json.loads((OUT1 / "metrics.json").read_text(encoding="utf-8"))
    rev, mockl = labels["events"], labels["mock_rule_labels"]
    types = list(v1.ERROR_TYPES)
    tot = {"ollama": Counter(), "mock": Counter()}
    per_event, strat = [], defaultdict(lambda: defaultdict(Counter))
    guard_removed = Counter()
    removed_review = Counter()
    ser_events = {"ollama": [], "mock": []}
    for item in es["events"]:
        eid = str(item["event_id"])
        row = {"id": eid, "stratum": item["stratum"], "title": item["title"][:60]}
        for name in ("ollama", "mock"):
            o = outs["events"][eid][name]
            errs = rev.get(eid, {}).get("errors", []) if name == "ollama" else mockl.get(eid, [])
            n = len(v1.statements(o["final"])) if o["status"] == "ok" else 0
            flagged = {e["stmt"] for e in errs}
            t = tot[name]
            t["events"] += 1; t["ok"] += o["status"] == "ok"; t["statements"] += n; t["errors"] += len(errs); t["stmts_with_error"] += len(flagged)
            t["clean_events"] += (o["status"] == "ok" and not errs); t["seconds"] += o.get("seconds") or 0
            sev = [e for e in errs if e["type"] in SERIOUS]
            t["serious_errors"] += len(sev)
            if sev:
                ser_events[name].append(eid)
            for e in errs:
                t["type_" + e["type"]] += 1
                strat[name][item["stratum"]][e["type"]] += 1
            strat[name][item["stratum"]]["_events"] += 1; strat[name][item["stratum"]]["_clean"] += (not errs)
            strat[name][item["stratum"]]["_serious_events"] += bool(sev); strat[name][item["stratum"]]["_stmts"] += n
            row[name] = {"errors": len(errs), "serious": len(sev), "types": dict(Counter(e["type"] for e in errs)),
                         "removed": len(o.get("removed", [])), "seconds": o.get("seconds"), "statements": n}
        for r in outs["events"][eid]["ollama"].get("removed", []):
            guard_removed[r["code"]] += 1
        for kind, _n in rev.get(eid, {}).get("guard", []):
            removed_review[kind] += 1
        per_event.append(row)
    q, m = tot["ollama"], tot["mock"]
    q1, mk1 = m1["totals"]["ollama"], m1["totals"]["mock"]

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "-"

    L = ["# M3.7 — v2 metrikleri (review_labels.json'dan)", "", "## Toplam: v1 (M3.6) ↔ v2 (M3.7), AYNI 24 olay, AYNI tanımlar", "",
         "| Ölçü | v1 Qwen3-8B | **v2 Qwen3-8B** | Mock v1 | Mock v2 |", "|---|---|---|---|---|"]
    def sev1(t):
        return sum(t.get("type_" + k, 0) for k in SERIOUS)
    L += [f"| Analiz edilen olay | {q1['ok']}/{q1['events']} | {q['ok']}/{q['events']} | {mk1['ok']}/{mk1['events']} | {m['ok']}/{m['events']} |",
          f"| Toplam ifade | {q1['statements']} | {q['statements']} | {mk1['statements']} | {m['statements']} |",
          f"| Hata etiketi (tümü) | {q1['errors']} | {q['errors']} | {mk1['errors']} | {m['errors']} |",
          f"| Hatasız ifade oranı | {pct(q1['statements'] - q1['stmts_with_error'], q1['statements'])} | {pct(q['statements'] - q['stmts_with_error'], q['statements'])} | {pct(mk1['statements'] - mk1['stmts_with_error'], mk1['statements'])} | {pct(m['statements'] - m['stmts_with_error'], m['statements'])} |",
          f"| Hatasız olay | {q1['clean_events']}/{q1['events']} | {q['clean_events']}/{q['events']} | {mk1['clean_events']}/{mk1['events']} | {m['clean_events']}/{m['events']} |",
          f"| **Ciddi hata (E1–E4, E8) sayısı** | {sev1(q1)} | **{q['serious_errors']}** | {sev1(mk1)} | {m['serious_errors']} |",
          f"| Ciddi hata içeren olay | 15/24 | {len(ser_events['ollama'])}/{q['events']} | 0/24 | {len(ser_events['mock'])}/{m['events']} |",
          f"| Ortalama süre (sn) | {q1['seconds'] / max(q1['ok'], 1):.1f} | {q['seconds'] / max(q['ok'], 1):.1f} | <0.001 | <0.001 |", ""]
    L += ["## Hata türüne göre", "", "| Tür | Açıklama | v1 Qwen | v2 Qwen | Mock v2 |", "|---|---|---|---|---|"]
    for k, d in v1.ERROR_TYPES.items():
        L.append(f"| {k}{' (ciddi)' if k in SERIOUS else ''} | {d} | {q1.get('type_' + k, 0)} | {q.get('type_' + k, 0)} | {m.get('type_' + k, 0)} |")
    L += ["", "## Katmana göre — v2 Qwen3-8B", "", "| Katman | Olay | Hatasız | Ciddi hatalı olay | İfade | " + " | ".join(types) + " |", "|---|---|---|---|---|" + "---|" * len(types)]
    for s_name, c in strat["ollama"].items():
        L.append(f"| {s_name} | {c['_events']} | {c['_clean']} | {c['_serious_events']} | {c['_stmts']} | " + " | ".join(str(c.get(k, 0)) for k in types) + " |")
    L += ["", "## Olay bazında (v2)", "", "| # | Katman | Başlık | Qwen hata | ciddi | tür | koruma çıkardı | sn | Mock hata |", "|---|---|---|---|---|---|---|---|---|"]
    for r in per_event:
        o, mk = r["ollama"], r["mock"]
        L.append(f"| {r['id']} | {r['stratum']} | {r['title']} | {o['errors']} | {o['serious']} | {', '.join(f'{k}×{v}' for k, v in sorted(o['types'].items())) or '-'} | {o['removed']} | {o['seconds']} | {mk['errors']} |")
    L += ["", "## Korumaların çıkardığı ifadeler (v2)", "", f"- Çıkarılan toplam: {sum(guard_removed.values())}; nedene göre: {dict(guard_removed)}",
          f"- İnsan incelemesi: yerinde {removed_review['tp']}, yerinde-gerekçe-yanlış {removed_review['tp_wrong_reason']}, **yersiz (yanlış pozitif) {removed_review['fp']}**", ""]
    det = outs.get("determinism", {})
    n_ev = len(det)
    all_raw = sum(1 for v in det.values() if all(v["raw_text_identical"]))
    all_fin = sum(1 for v in det.values() if all(v["final_identical"]))
    runs = sum(len(v["raw_text_identical"]) for v in det.values())
    L += ["## Deterministiklik (temperature=0, seed=0; tek başına kanıt sayılmaz)", "",
          f"- {n_ev} olay × (1 + {runs // max(n_ev, 1)}) koşu: ham model metni tüm koşularda aynı: {all_raw}/{n_ev}; nihai analiz tüm koşularda aynı: {all_fin}/{n_ev}",
          f"- Ek koşuların ham metni ilk koşuyla aynı: {sum(sum(v['raw_text_identical']) for v in det.values())}/{runs}", ""]
    ctr = outs.get("controls", {})
    L += ["## Analiz dışı kontroller", "", f"- Reddedilen: {sum(1 for v in ctr.values() if str(v).startswith('reddedildi'))}/{len(ctr)}", ""]
    (OUT / "metrics.md").write_text("\n".join(L), encoding="utf-8")
    (OUT / "metrics.json").write_text(json.dumps({"totals": {k: dict(v) for k, v in tot.items()}, "per_event": per_event, "serious_events": ser_events,
                                                  "guard_removed": dict(guard_removed), "removed_review": dict(removed_review),
                                                  "by_stratum": {n: {s: dict(c) for s, c in d.items()} for n, d in strat.items()}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--db", required=True)
    r.add_argument("--repeat-events", type=int, default=6)
    r.add_argument("--repeat-times", type=int, default=2)
    for n in ("sheet", "report"):
        sub.add_parser(n)
    au = sub.add_parser("auto")
    au.add_argument("--db", required=True)
    a = ap.parse_args()
    {"run": cmd_run, "sheet": cmd_sheet, "auto": cmd_auto, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
