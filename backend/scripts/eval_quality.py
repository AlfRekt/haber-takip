"""M3.6 — Qwen3-8B analiz kalite değerlendirmesi (tekrarlanabilir). Veritabanının KOPYASINI SALT OKUNUR açar; hiçbir şey yazmaz.

Kullanım (backend/ içinden):
  python scripts/eval_quality.py select --db <kopya.db>                       # docs/eval/eval_set.json (seçim ölçütleri + kimlikler)
  python scripts/eval_quality.py run    --db <kopya.db> [--repeat 6]          # docs/eval/outputs.json (mock + yerel model)
  python scripts/eval_quality.py sheet                                       # docs/eval/review_sheet.md (insan incelemesi için yan yana)
  python scripts/eval_quality.py report                                      # docs/eval/review_labels.json -> docs/eval/M3.6_report.md

Notlar:
  * Gerçek veritabanı (backend/haber_takip.db) REDDEDİLİR: yalnızca kopya kullanılır.
  * `run`, servis katmanındaki aynı adımları (prepare → provider.analyze → ground) çağırır ama önbelleğe/DB'ye YAZMAZ;
    korumalardan ÖNCEki ham model çıktısını da saklar (hangi ifadeyi koruma çıkardı görülebilsin).
  * Yerel model: yalnızca 127.0.0.1 Ollama. Hiçbir model indirilmez, hiçbir ağ dışı istek yapılmaz.
"""
import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
OUT = BACKEND.parent / "docs" / "eval"
REAL_DB = (BACKEND / "haber_takip.db").resolve()

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import Session, selectinload  # noqa: E402

from app.analysis import service  # noqa: E402
from app.analysis.errors import ProviderError  # noqa: E402
from app.analysis.mock import MockProvider  # noqa: E402
from app.analysis.providers.ollama import OllamaProvider  # noqa: E402
from app.config import settings  # noqa: E402
from app.models import Event  # noqa: E402

ERROR_TYPES = {
    "E1": "Kaynakta bulunmayan olgu veya iddia",
    "E2": "Uydurulmuş sayı, tarih, şirket veya kişi adı",
    "E3": "Yayıncı iddiasının doğrulanmış gerçek gibi sunulması",
    "E4": "Kaynağın desteklemediği nedensellik / şirket niyeti iddiası",
    "E5": "Konuyla ilgisiz / olaya özgü olmayan genel yorum",
    "E6": "Yanlış ya da anlamsız Türkçe çeviri",
    "E7": "Kaynakla desteklenmeyen karşı argüman",
    "E8": "Bilinmeyen bir konunun kesin cevap gibi sunulması",
}


def open_ro(db_path: str) -> Session:
    p = Path(db_path).resolve()
    if p == REAL_DB:
        raise SystemExit("REDDEDİLDİ: gerçek veritabanı kullanılamaz; bir KOPYA verin.")
    if not p.exists():
        raise SystemExit(f"Veritabanı yok: {p}")
    eng = create_engine(f"sqlite:///file:{p.as_posix()}?mode=ro&uri=true", connect_args={"uri": True})
    return Session(eng)


# ------------------------------------------------------------------ 1) test kümesi
def select_set(db: Session) -> dict:
    events = list(db.scalars(select(Event).options(selectinload(Event.sources)).order_by(Event.id)))
    chosen: list[dict] = []

    def add(e: Event, stratum: str, why: str):
        chosen.append({"event_id": e.id, "stratum": stratum, "criterion": why, "title": e.title, "is_demo": e.is_demo,
                       "event_type": e.event_type, "n_sources": len(e.sources),
                       "source_types": sorted({s.source_type for s in e.sources}), "providers": sorted({s.provider or "demo" for s in e.sources})})

    real = [e for e in events if not e.is_demo and e.kind == "event"]
    # (a) şirket açıklamaları: şirket başına en çok 2, mümkünse farklı konu (event_type) — id sırasıyla
    by_company: dict[str, list[Event]] = defaultdict(list)
    for e in real:
        if all(s.source_type == "company_pr" for s in e.sources):
            by_company[(e.companies or ["?"])[0]].append(e)
    for comp, evs in sorted(by_company.items()):
        seen_types, picked = set(), []
        for e in evs:
            if e.event_type not in seen_types and len(picked) < 2:
                seen_types.add(e.event_type)
                picked.append(e)
        for e in evs:  # tür çeşitliliği yetmediyse doldur
            if len(picked) < 2 and e not in picked:
                picked.append(e)
        for e in picked:
            poor = " + yayın tarihi YOK (metaveri yoksul)" if any(s.published_at_estimated for s in e.sources) else ""
            add(e, "company_pr", f"şirket={comp}: farklı konu önceliği, en çok 2/şirket{poor}")
    # (b) resmî kurum duyuruları: SEC basın bülteni ve Fed (akış başına farklı konu), toplam en çok 7
    regs = [e for e in real if all(s.source_type == "regulator" for s in e.sources)]
    picked_regs: list[Event] = []
    seen = set()
    for e in regs:  # 1. geçiş: (yayıncı, konu) çifti başına bir
        key = (e.sources[0].publisher, e.event_type)
        if key not in seen and len(picked_regs) < 7:
            seen.add(key)
            picked_regs.append(e)
    for e in regs:  # 2. geçiş: 7'ye tamamla (id sırasıyla, her yayıncıdan dengeli)
        if e not in picked_regs and len(picked_regs) < 7:
            picked_regs.append(e)
    for e in sorted(picked_regs, key=lambda x: x.id):
        add(e, "regulator", f"yayıncı={e.sources[0].publisher}: konu çeşitliliği önce, sonra id sırası; en çok 7")
    # (c) birincil belge (SEC bildirimi): hepsi
    for e in real:
        if any(s.source_type == "primary_filing" for s in e.sources):
            add(e, "primary_filing", "tüm SEC bildirimi (8-K) olayları")
    # (d) kurgusal DEMO olaylar: gerçek bağımsız haber / çelişki / başlıksız (metaveri yoksul) senaryoları için TEK kaynak
    for e in events:
        if e.is_demo and e.kind == "event":
            tags = []
            if len(e.sources) > 1:
                tags.append("çok kaynaklı")
            if any(s.contradicts for s in e.sources):
                tags.append("çelişen kaynak")
            if any(not s.title for s in e.sources):
                tags.append("başlıksız kaynak (metaveri yoksul)")
            add(e, "demo", "KURGUSAL (DEMO): " + (", ".join(tags) or "tek kaynak"))
    # (e) analiz EDİLMEMESİ gereken türler: kontrol (reddedilmeli)
    controls = [{"event_id": e.id, "kind": e.kind, "title": e.title} for e in events if e.kind in ("indicator", "document")]
    return {
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "note": "Olay/kaynak UYDURULMADI: tümü kopya veritabanındaki mevcut kayıtlar. Gerçek bağımsız haber olayı veritabanında YOK.",
        "stratum_counts": dict(Counter(c["stratum"] for c in chosen)), "events": chosen, "reject_controls": controls,
    }


# ------------------------------------------------------------------ 2) çalıştırma
def src_view(e: Event, refs) -> list[dict]:
    by_url = {s.url: s for s in e.sources}
    return [{"ref": r.ref, "publisher": r.publisher, "source_type": r.source_type, "title": r.title, "published_at": r.published_at,
             "contradicts": bool(by_url[r.url].contradicts) if r.url in by_url else None,
             "note": by_url[r.url].claim if r.url in by_url else None} for r in refs]


def run_one(db: Session, event_id: int, provider) -> dict:
    e = db.get(Event, event_id)
    res = {"provider": provider.name, "model": provider.model, "prompt_version": provider.prompt_version}
    try:
        data, eligible, excluded, reason = service.prepare(e, provider.external)
    except Exception as exc:  # noqa: BLE001
        return {**res, "status": "prepare_error", "error": repr(exc)}
    res.update(support_level=data.support_level, support_reason=reason, excluded=excluded, sources=src_view(e, data.sources))
    if data.support_level == "insufficient":
        return {**res, "status": "not_analyzable", "error": "AI girdisine alınabilecek kaynak yok"}
    t0 = time.monotonic()
    try:
        draft = provider.analyze(data)
    except ProviderError as exc:
        return {**res, "status": "provider_error", "error_type": type(exc).__name__, "error": str(exc)[:300], "seconds": round(time.monotonic() - t0, 2)}
    secs = round(time.monotonic() - t0, 2)
    corpus = service.build_corpus(data) if getattr(provider, "guards", True) else None
    grounded, dropped = service.ground(draft, {r.ref for r in data.sources}, data.support_level, corpus)
    return {**res, "status": "ok", "seconds": secs, "dropped": dropped, "raw": draft.model_dump(), "final": grounded.model_dump()}


def cmd_run(args):
    db = open_ro(args.db)
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    ollama = OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                            num_predict=settings.ollama_num_predict, timeout=settings.ollama_timeout_seconds)
    ok, why = ollama.status()
    if not ok:
        raise SystemExit(f"Yerel model kullanılamıyor: {why}")
    mock = MockProvider()
    out = {"created": datetime.now(UTC).isoformat(timespec="seconds"), "ollama": {"model": ollama.model, "prompt_version": ollama.prompt_version,
           "num_ctx": ollama.num_ctx, "num_predict": ollama.num_predict, "base_url": ollama.base_url}, "events": {}, "controls": {}, "repeat_check": {}}
    for item in es["events"]:
        eid = item["event_id"]
        out["events"][str(eid)] = {"mock": run_one(db, eid, mock), "ollama": run_one(db, eid, ollama)}
        print(f"#{eid:<3} mock={out['events'][str(eid)]['mock']['status']:<14} ollama={out['events'][str(eid)]['ollama']['status']:<14} "
              f"{out['events'][str(eid)]['ollama'].get('seconds', '-')} sn", flush=True)
    for c in es["reject_controls"]:  # servis katmanı belge/göstergeyi REDDETMELİ
        try:
            service._load_event(db, c["event_id"])
            out["controls"][str(c["event_id"])] = "KABUL EDİLDİ (beklenmedik)"
        except service.NotAnalyzable as exc:
            out["controls"][str(c["event_id"])] = f"reddedildi: {exc}"
    for item in es["events"][: args.repeat]:  # tekrarlanabilirlik: aynı girdi, aynı ayarlar → ham çıktı aynı mı?
        eid = item["event_id"]
        again = run_one(db, eid, ollama)
        first = out["events"][str(eid)]["ollama"]
        out["repeat_check"][str(eid)] = {"identical_raw": first.get("raw") == again.get("raw"), "identical_final": first.get("final") == again.get("final")}
    (OUT / "outputs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yazıldı:", OUT / "outputs.json")


# ------------------------------------------------------------------ 3) inceleme sayfası
def statements(content: dict) -> list[tuple[str, str, dict]]:
    """(kimlik, katman, öğe). Kimlikler: F olgu, C kaynak iddiası, I yorum, K karşı argüman, U bilinmeyen."""
    out = []
    for p, layer, key in (("F", "olgu", "facts"), ("C", "kaynak iddiası", "source_claims"), ("I", "AI yorumu", "interpretations"),
                          ("K", "karşı argüman", "counterarguments"), ("U", "bilinmeyen", "unknowns")):
        for i, it in enumerate(content.get(key, []), 1):
            out.append((f"{p}{i}", layer, it))
    return out


def text_of(it: dict) -> str:
    return it.get("text") or it.get("question", "") + (" — " + it["reason"] if it.get("reason") else "")


def removed_by_guards(res: dict) -> list[str]:
    final_texts = {text_of(it) for _, _, it in statements(res["final"])}
    out = []
    for key in ("facts", "source_claims", "interpretations", "counterarguments"):
        for it in res["raw"].get(key, []):
            if it["text"] not in final_texts:
                out.append(f"[{key}] {it['text']}")
    return out


def cmd_sheet(_):
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
    lines = ["# M3.6 — İnsan inceleme sayfası (kaynak başlıkları ↔ üretilen ifadeler)", "",
             "Kimlikler: F olgu · C kaynak iddiası · I AI yorumu · K karşı argüman · U bilinmeyen. Her ifadeyi KAYNAKLA karşılaştırın; "
             "korumalardan geçen ifade doğru varsayılmaz.", ""]
    for item in es["events"]:
        eid = str(item["event_id"])
        r = outs["events"][eid]
        o = r["ollama"]
        lines += [f"## #{eid} [{item['stratum']}] {item['title'][:110]}", f"_Seçim: {item['criterion']}_  ", f"Olay türü: `{item['event_type'] or '-'}`"]
        for s in o.get("sources", []):
            lines.append(f"- **{s['ref']}** {s['publisher']} [{s['source_type']}] «{s['title']}» · yayın: {s['published_at']}"
                         + (" · ÇELİŞİYOR" if s.get("contradicts") else "") + (f" · sistem notu: {s['note'][:100]}" if s.get("note") else ""))
        for name in ("ollama",):
            res = r[name]
            lines += ["", f"### Qwen3-8B — durum: {res['status']} · {res.get('seconds', '-')} sn · destek: {res.get('support_level')}"]
            if res["status"] != "ok":
                lines.append(f"- HATA: {res.get('error')}")
                continue
            for sid, layer, it in statements(res["final"]):
                extra = ""
                if "kind" in it:
                    extra = f" [{it['kind']}/{it['confidence']}]"
                if it.get("ungrounded_terms"):
                    extra += f" ⚠terimler={it['ungrounded_terms']}"
                lines.append(f"- {sid} ({layer}){extra}: {text_of(it)}")
            rem = removed_by_guards(res)
            if rem:
                lines.append(f"- **KORUMA ÇIKARDI ({len(rem)}):**")
                lines += [f"  - ✂ {x}" for x in rem]
        lines.append("")
    (OUT / "review_sheet.md").write_text("\n".join(lines), encoding="utf-8")
    print("yazıldı:", OUT / "review_sheet.md")


# ------------------------------------------------------------------ 4) rapor
def cmd_report(_):
    """Etiketlerden (review_labels.json) metrikleri ve Markdown tablolarını üretir -> docs/eval/M3.6_metrics.md + metrics.json."""
    es = json.loads((OUT / "eval_set.json").read_text(encoding="utf-8"))
    outs = json.loads((OUT / "outputs.json").read_text(encoding="utf-8"))
    labels = json.loads((OUT / "review_labels.json").read_text(encoding="utf-8"))
    rev, mockl = labels["events"], labels["mock_rule_labels"]
    types = list(ERROR_TYPES)
    per_event, totals, by_stratum = [], {"ollama": Counter(), "mock": Counter()}, defaultdict(lambda: defaultdict(Counter))
    guard = Counter()
    for item in es["events"]:
        eid = str(item["event_id"])
        row = {"id": eid, "stratum": item["stratum"], "title": item["title"][:70]}
        for name in ("ollama", "mock"):
            res = outs["events"][eid][name]
            errs = (rev.get(eid, {}).get("errors", []) if name == "ollama" else mockl.get(eid, []))
            n_stmt = len([1 for sid, layer, _ in statements(res["final"])]) if res["status"] == "ok" else 0
            flagged = {e["stmt"] for e in errs}
            removed = len(removed_by_guards(res)) if res["status"] == "ok" else 0
            row[name] = {"status": res["status"], "seconds": res.get("seconds"), "statements": n_stmt, "errors": len(errs),
                         "stmts_with_error": len(flagged), "types": dict(Counter(e["type"] for e in errs)), "guard_removed": removed}
            t = totals[name]
            t["events"] += 1; t["ok"] += res["status"] == "ok"; t["statements"] += n_stmt; t["errors"] += len(errs)
            t["stmts_with_error"] += len(flagged); t["clean_events"] += (res["status"] == "ok" and not errs)
            t["seconds"] += res.get("seconds") or 0; t["guard_removed"] += removed
            for e in errs:
                t["type_" + e["type"]] += 1
                by_stratum[name][item["stratum"]][e["type"]] += 1
            by_stratum[name][item["stratum"]]["_stmts"] += n_stmt
            by_stratum[name][item["stratum"]]["_events"] += 1
            by_stratum[name][item["stratum"]]["_clean"] += (not errs)
        for kind, _note in rev.get(eid, {}).get("guard", []):
            guard[kind] += 1
        per_event.append(row)
    metrics = {"totals": {k: dict(v) for k, v in totals.items()}, "guard_review": dict(guard), "per_event": per_event,
               "by_stratum": {n: {s: dict(c) for s, c in d.items()} for n, d in by_stratum.items()},
               "repeat_check": outs.get("repeat_check", {}), "controls": outs.get("controls", {})}
    (OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=1), encoding="utf-8")

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "-"
    L = ["# M3.6 — Otomatik üretilen metrik tabloları (review_labels.json'dan)", ""]
    L += ["## Toplam", "", "| Ölçü | Qwen3-8B | Mock |", "|---|---|---|"]
    q, m = totals["ollama"], totals["mock"]
    L += [f"| Analiz edilen olay | {q['ok']}/{q['events']} | {m['ok']}/{m['events']} |",
          f"| Toplam ifade (olgu+iddia+yorum+karşı+bilinmeyen) | {q['statements']} | {m['statements']} |",
          f"| İncelemede bulunan hata sayısı | {q['errors']} | {m['errors']} |",
          f"| En az 1 hatalı ifade | {q['stmts_with_error']} ({pct(q['stmts_with_error'], q['statements'])}) | {m['stmts_with_error']} ({pct(m['stmts_with_error'], m['statements'])}) |",
          f"| Hatasız ifade oranı (ifade düzeyi) | {pct(q['statements'] - q['stmts_with_error'], q['statements'])} | {pct(m['statements'] - m['stmts_with_error'], m['statements'])} |",
          f"| Hatasız analiz (olay düzeyi) | {q['clean_events']}/{q['events']} ({pct(q['clean_events'], q['events'])}) | {m['clean_events']}/{m['events']} ({pct(m['clean_events'], m['events'])}) |",
          f"| Toplam süre (sn) | {q['seconds']:.1f} | {m['seconds']:.3f} |",
          f"| Ortalama süre / analiz (sn) | {q['seconds'] / max(q['ok'], 1):.1f} | {m['seconds'] / max(m['ok'], 1):.4f} |",
          f"| Otomatik korumanın çıkardığı ifade | {q['guard_removed']} | {m['guard_removed']} |", ""]
    L += ["## Hata türüne göre (ifade başına birden çok hata olabilir)", "", "| Tür | Açıklama | Qwen3-8B | Mock |", "|---|---|---|---|"]
    for k, d in ERROR_TYPES.items():
        L.append(f"| {k} | {d} | {q['type_' + k]} | {m['type_' + k]} |")
    L += ["", "## Katmana (kaynak türüne) göre — Qwen3-8B", "", "| Katman | Olay | Hatasız olay | İfade | " + " | ".join(types) + " |", "|---|---|---|---|" + "---|" * len(types)]
    for s_name, c in by_stratum["ollama"].items():
        L.append(f"| {s_name} | {c['_events']} | {c['_clean']} | {c['_stmts']} | " + " | ".join(str(c.get(k, 0)) for k in types) + " |")
    L += ["", "## Katmana göre — Mock", "", "| Katman | Olay | Hatasız olay | İfade | " + " | ".join(types) + " |", "|---|---|---|---|" + "---|" * len(types)]
    for s_name, c in by_stratum["mock"].items():
        L.append(f"| {s_name} | {c['_events']} | {c['_clean']} | {c['_stmts']} | " + " | ".join(str(c.get(k, 0)) for k in types) + " |")
    L += ["", "## Olay bazında", "", "| # | Katman | Başlık | Qwen3-8B hata | tür | sn | koruma çıkardı | Mock hata |", "|---|---|---|---|---|---|---|---|"]
    for r in per_event:
        o, mk = r["ollama"], r["mock"]
        L.append(f"| {r['id']} | {r['stratum']} | {r['title']} | {o['errors']} | {', '.join(f'{k}×{v}' for k, v in sorted(o['types'].items())) or '-'} | {o['seconds']} | {o['guard_removed']} | {mk['errors']} |")
    g = guard
    L += ["", "## Otomatik korumaların çıkardığı ifadelerin insan incelemesi (Qwen3-8B)", "",
          f"- Çıkarılan toplam: {q['guard_removed']}",
          f"- Yerinde (gerekçe ve içerik doğru): {g['tp']}",
          f"- Yerinde ama gerekçe yanlış (içerik sorunluydu): {g['tp_wrong_reason']}",
          f"- Yersiz (doğru ifade çıkarıldı = yanlış pozitif): {g['fp']}", ""]
    rc = outs.get("repeat_check", {})
    L += ["## Tekrarlanabilirlik (aynı girdi, aynı ayarlar: temperature=0, seed=0)", "",
          f"- Ham çıktı birebir aynı: {sum(1 for v in rc.values() if v['identical_raw'])}/{len(rc)} olay; korumalardan sonra: {sum(1 for v in rc.values() if v['identical_final'])}/{len(rc)}", ""]
    L += ["## Analiz edilmemesi gereken türler (kontrol)", "", f"- Reddedilen: {sum(1 for v in outs.get('controls', {}).values() if str(v).startswith('reddedildi'))}/{len(outs.get('controls', {}))}", ""]
    (OUT / "M3.6_metrics.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("select", "run"):
        p = sub.add_parser(n)
        p.add_argument("--db", required=True)
        if n == "run":
            p.add_argument("--repeat", type=int, default=6)
    sub.add_parser("sheet")
    sub.add_parser("report")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.cmd == "select":
        s = select_set(open_ro(args.db))
        (OUT / "eval_set.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"stratum_counts": s["stratum_counts"], "toplam": len(s["events"]), "kontrol(reddedilmeli)": len(s["reject_controls"])}, ensure_ascii=False))
        for e in s["events"]:
            print(f"#{e['event_id']:<3} {e['stratum']:<14} {e['criterion'][:70]:<70} | {e['title'][:60]}")
    elif args.cmd == "run":
        cmd_run(args)
    elif args.cmd == "sheet":
        cmd_sheet(args)
    elif args.cmd == "report":
        cmd_report(args)


if __name__ == "__main__":
    main()
