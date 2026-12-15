"""M10.54 ölçüm: eski (ollama-13) ve yeni (ollama-14) istemle yerel Ollama çıktısı üretir, korumalardan geçirir, KAYDETMEZ.
DB salt okunur (mode=ro). Kullanım (backend/ içinden): python m1054_eval.py <prompts_old.py> <out.json> <event_id>..."""
import json, sys, time, types
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
sys.path.insert(0, ".")
from app.analysis import service, prompts as new_p
from app.analysis.providers import ollama as prov_mod
from app.models import Event
from app.routers.analysis import make_ollama

old_src = Path(sys.argv[1]).read_text(encoding="utf-8-sig").replace("from .glossary", "from app.analysis.glossary").replace("from .provider", "from app.analysis.provider")
old_p = types.ModuleType("prompts_old"); exec(old_src, old_p.__dict__)
NAMES = ["SYSTEM", "PREDICTION_SYSTEM", "build_user_message", "build_prediction_message", "response_schema", "prediction_schema"]
out_path, ids = Path(sys.argv[2]), [int(x) for x in sys.argv[3:]]
results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else []
done = {(r["event_id"], r["prompt"], r["seed"]) for r in results}

provider = make_ollama()
ok, detail = provider.status(); assert ok, detail
real_post = provider._client.post
SEED = [0]
def post(url, json=None, **kw):
    json["options"]["seed"] = SEED[0]
    return real_post(url, json=json, **kw)
provider._client.post = post

engine = create_engine("sqlite:///file:haber_takip.db?mode=ro&uri=true")
with Session(engine) as db:
    for seed in (0, 1):
        for eid in ids:
            for name, mod in (("old", old_p), ("new", new_p)):
                if (eid, name, seed) in done:
                    continue
                for n in NAMES:
                    setattr(prov_mod, n, getattr(mod, n))
                SEED[0] = seed
                e = db.get(Event, eid)
                data = service.prepare(e, False)[0]
                rec = {"event_id": eid, "prompt": name, "seed": seed, "title": e.title}
                t0 = time.monotonic()
                try:
                    draft = provider.analyze(data)
                except Exception as exc:  # noqa: BLE001
                    rec.update(error=f"{type(exc).__name__}: {exc}"[:300], seconds=round(time.monotonic() - t0, 1))
                else:
                    rec["seconds"] = round(time.monotonic() - t0, 1)
                    content, removed = service.ground_detailed(draft, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data))
                    rec.update(
                        raw_interps=[i.text for i in draft.interpretations],
                        kept_interps=[i.text for i in content.interpretations],
                        raw_pred=[{"dir": i.direction, "rationale": i.rationale, "counter": i.strongest_counter} for i in (draft.prediction.items if draft.prediction else [])],
                        pred_unknown=draft.prediction.unknown if draft.prediction else "",
                        kept_pred=[i.rationale for i in (content.prediction.items if content.prediction else [])],
                        watch=list(content.watch_items),
                        removed=[{k: r[k] for k in ("layer", "code", "reason", "text")} for r in removed],
                    )
                results.append(rec)
                out_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
                print(eid, name, seed, rec.get("seconds"), "ERR" if "error" in rec else f"i {len(rec['kept_interps'])}/{len(rec['raw_interps'])} p {len(rec['kept_pred'])}/{len(rec['raw_pred'])}", flush=True)
