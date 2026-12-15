"""M10.55 ölçüm: çalışma ağacındaki istemle yerel Ollama çıktısı üretir, korumalardan geçirir, KAYDETMEZ (DB mode=ro).
Ham model çıktısı (draft) tam saklanır; böylece aynı ham çıktı sonradan başka koruma sürümüyle yeniden denetlenebilir.

Kullanım (backend/ içinden):
  python m1055_eval.py gen <out.json> <label> <event_id>...     # model çağırır
  python m1055_eval.py reground <in.json> <out.json> <label>     # model çağırmaz; kayıtlı ham çıktıyı bugünkü korumalarla denetler
"""
import json, sys, time
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
sys.path.insert(0, ".")
from app.analysis import prompts, service
from app.analysis.schema import AnalysisContent
from app.models import Event
from app.routers.analysis import make_ollama


def grounded(rec: dict, data, draft: AnalysisContent) -> dict:
    content, removed = service.ground_detailed(draft, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data))
    rec.update(
        kept_interps=[i.model_dump(include={"kind", "text", "evidence", "evidence_ref", "basis_refs"}) for i in content.interpretations],
        kept_pred=[i.model_dump(include={"direction", "rationale", "strongest_counter"}) for i in (content.prediction.items if content.prediction else [])],
        watch=list(content.watch_items),
        removed=[{k: r[k] for k in ("layer", "code", "reason", "text")} for r in removed],
    )
    return rec


mode = sys.argv[1]
engine = create_engine("sqlite:///file:haber_takip.db?mode=ro&uri=true")
with Session(engine) as db:
    if mode == "gen":
        out_path, label, ids = Path(sys.argv[2]), sys.argv[3], [int(x) for x in sys.argv[4:]]
        results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else []
        done = {r["event_id"] for r in results}
        provider = make_ollama()
        ok, detail = provider.status(); assert ok, detail
        for eid in ids:
            if eid in done:
                continue
            e = db.get(Event, eid)
            data = service.prepare(e, False)[0]
            rec = {"event_id": eid, "label": label, "prompt_version": prompts.PROMPT_VERSION, "title": e.title}
            t0 = time.monotonic()
            try:
                draft = provider.analyze(data)
            except Exception as exc:  # noqa: BLE001
                rec.update(error=f"{type(exc).__name__}: {exc}"[:300], seconds=round(time.monotonic() - t0, 1))
            else:
                rec["seconds"] = round(time.monotonic() - t0, 1)
                rec["draft"] = draft.model_dump(mode="json")
                grounded(rec, data, draft)
            results.append(rec)
            out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            print(eid, rec.get("seconds"), "ERR" if "error" in rec else f"i {len(rec['kept_interps'])}/{len(rec['draft']['interpretations'])} p {len(rec['kept_pred'])}", flush=True)
    else:
        src, out_path, label = Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
        out = []
        for r in json.loads(src.read_text(encoding="utf-8")):
            rec = {k: r[k] for k in ("event_id", "prompt_version", "title", "seconds") if k in r} | {"label": label}
            if "draft" in r:
                rec["draft"] = r["draft"]
                grounded(rec, service.prepare(db.get(Event, r["event_id"]), False)[0], AnalysisContent(**r["draft"]))
            else:
                rec["error"] = r.get("error")
            out.append(rec)
        out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print("regrounded", len(out))
