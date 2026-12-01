"""M10.2 — Ollama tahmin (prediction) kalitesini ölçer. VERİTABANINA YAZMAZ (oturum yalnız okunur, sonunda rollback).

Her olay için modeli BİR KEZ çağırır ve şunları kaydeder:
  produced   model en az 1 tahmin yazdı mı
  kept       tahmin korumalardan geçti mi (geçmediyse nedeni)
  hedged     gerekçede çekince var mı (kesin tahmin istendiği hâlde "-abilir/olası" kullanılmış)
  lang       terminoloji/dil sorunu (glossary.bad_term / İngilizce sızıntı)
  tone_match yön, kural tabanlı olay türü tonuyla uyumlu mu (nötr/sınıflandırılmamışta "n/a"). Uyumsuzluk hata DEĞİLDİR,
             yalnız insan incelemesi için işarettir.
Çıktı: JSON (+ isteğe bağlı Markdown) — insan okuması için gerekçe metinleri de yazılır.

Kullanım (backend/ içinden):
  python scripts/eval_prediction.py --events 214,8,183 --out ../docs/eval/m102/<ad>.json --md ../docs/eval/m102/<ad>.md --label "<ad>"
"""
import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.analysis import service  # noqa: E402
from app.analysis.glossary import bad_term, english_leak  # noqa: E402
from app.analysis.guards import HEDGE_RE  # noqa: E402
from app.analysis.mock import NEGATIVE_TYPES, POSITIVE_TYPES  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.routers.analysis import make_ollama  # noqa: E402

DEFAULT_EVENTS = [214, 8, 183, 265, 29, 44, 30, 327, 49, 244]


def tone_of(event_type: str | None) -> str | None:
    return "down" if event_type in NEGATIVE_TYPES else "up" if event_type in POSITIVE_TYPES else None


def run_one(db, provider, event_id: int, no_excerpt: bool = False) -> dict:
    e = service._load_event(db, event_id)
    data, *_ = service.prepare(e, provider.external)
    if no_excerpt:  # M10.3 A/B: aynı istem, yayıncı özeti çıkarılmış girdi
        data = dataclasses.replace(data, sources=tuple(s.model_copy(update={"excerpt": None}) for s in data.sources))
    rec = {"event_id": event_id, "title": data.title, "event_type": data.event_type, "companies": sorted(data.companies),
           "excerpts": [s.excerpt for s in data.sources if s.excerpt]}
    t0 = time.monotonic()
    try:
        draft = provider.analyze(data)
    except Exception as exc:  # noqa: BLE001 — ölçüm: hata da bir sonuçtur
        rec.update(error=f"{type(exc).__name__}: {exc}"[:300], seconds=round(time.monotonic() - t0, 1))
        return rec
    rec["seconds"] = round(time.monotonic() - t0, 1)
    raw_text = getattr(provider, "last_prediction_text", "") or provider.last_model_text  # M10.2: tahmin ayrı çağrıda
    try:
        raw = json.loads(raw_text).get("prediction") or {}
    except ValueError:
        raw = {}
    rec["prediction_unknown"] = draft.prediction.unknown if draft.prediction else ""
    rec["raw_items"] = raw.get("items", [])
    content, drops = service.ground_detailed(draft, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data))
    rec["kept_items"] = [i.model_dump() for i in content.prediction.items] if content.prediction else []
    rec["prediction_drops"] = [d["reason"] for d in drops if d.get("layer") == "prediction"]
    rec["other_drops"] = sum(1 for d in drops if d.get("layer") != "prediction")
    tone = tone_of(data.event_type)
    checks = []
    for it in rec["raw_items"]:
        text = f"{it.get('rationale', '')} {it.get('strongest_counter', '')}"
        checks.append({
            "entity": it.get("ticker_or_entity"), "direction": it.get("direction"),
            "hedged": bool(HEDGE_RE.search(it.get("rationale", ""))),
            "lang": bad_term(text) or ("İngilizce sızıntı" if english_leak(text) else None),
            "tone_match": "n/a" if tone is None else (it.get("direction") == tone),
        })
    rec["checks"] = checks
    return rec


def summarize(rows: list[dict]) -> dict:
    ok = [r for r in rows if "error" not in r]
    items = [c for r in ok for c in r["checks"]]
    toned = [c for c in items if c["tone_match"] != "n/a"]
    return {
        "events": len(rows), "errors": len(rows) - len(ok),
        "produced": sum(1 for r in ok if r["raw_items"]), "kept": sum(1 for r in ok if r["kept_items"]),
        "items": len(items), "hedged_items": sum(c["hedged"] for c in items), "lang_issues": sum(bool(c["lang"]) for c in items),
        "tone_match": f"{sum(c['tone_match'] is True for c in toned)}/{len(toned)}",
        "avg_seconds": round(sum(r["seconds"] for r in ok) / max(len(ok), 1), 1),
    }


def to_md(label: str, prompt_version: str, rows: list[dict], summ: dict) -> str:
    out = [f"# Tahmin kalitesi — {label}", "", f"İstem `{prompt_version}`; veritabanına yazılmadı. Özet: `{json.dumps(summ, ensure_ascii=False)}`", ""]
    for r in rows:
        out.append(f"## #{r['event_id']} — {r['title']}")
        out.append(f"tür `{r.get('event_type') or '—'}`, şirketler {', '.join(r.get('companies', [])) or '—'}, {r.get('seconds')} sn")
        for ex in r.get("excerpts", []):
            out.append(f"> Özet (modele verildi): {ex}")
        if "error" in r:
            out += [f"- HATA: {r['error']}", ""]
            continue
        for it, c in zip(r["raw_items"], r["checks"]):
            out.append(f"- **{it.get('ticker_or_entity')} {it.get('direction')} {it.get('horizon')}** {it.get('evidence_refs')}"
                       f" — çekince: {'VAR' if c['hedged'] else 'yok'}; dil: {c['lang'] or 'temiz'}; tür tonu: {c['tone_match']}")
            out.append(f"  - Gerekçe: {it.get('rationale')}")
            out.append(f"  - Karşı: {it.get('strongest_counter')}")
        if not r["raw_items"]:
            out.append("- Model tahmin yazmadı.")
        out.append(f"- Korumalardan geçen: {len(r['kept_items'])}" + (f"; elenme: {' | '.join(r['prediction_drops'])}" if r["prediction_drops"] else ""))
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", default=",".join(map(str, DEFAULT_EVENTS)))
    ap.add_argument("--out", required=True)
    ap.add_argument("--md")
    ap.add_argument("--label", default="run")
    ap.add_argument("--no-excerpt", action="store_true", help="M10.3 A/B: yayıncı özetini girdiden çıkar")
    a = ap.parse_args()
    provider = make_ollama()
    db = SessionLocal()
    rows = []
    try:
        for eid in [int(x) for x in a.events.split(",") if x.strip()]:
            rows.append(run_one(db, provider, eid, a.no_excerpt))
            print(f"#{eid} done", flush=True)
    finally:
        db.rollback()
        db.close()
    summ = summarize(rows)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"label": a.label, "prompt_version": provider.prompt_version, "summary": summ, "rows": rows},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_md(a.label, provider.prompt_version, rows, summ), encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == "__main__":
    main()
