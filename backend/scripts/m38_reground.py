"""M3.8 — Kayıtlı HAM taslakları (draft) GÜNCEL koruma koduyla yeniden denetler; model ÇAĞRILMAZ.

Amaç: aynı model çıktılarına iki farklı koruma sürümü uygulayıp farkı ölçmek. `outputs_as_run.json` = koşu sırasındaki korumalar;
bu betiğin çıktısı = bugünkü koruma kodu. Yalnızca `final` ve `removed` yeniden hesaplanır; `draft` ve `model_raw_text` AYNEN kalır.
Kullanım: python scripts/m38_reground.py --db <KOPYA.db> --src ../docs/eval/v3/outputs_as_run.json --heldout-src ../docs/eval/v3/heldout_outputs_as_run.json \
                                         --out ../docs/eval/v3/outputs.json --heldout-out ../docs/eval/v3/heldout_outputs.json"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_quality as v1  # noqa: E402
from app.analysis import service  # noqa: E402
from app.analysis.schema import AnalysisContent  # noqa: E402
from app.models import Event  # noqa: E402


def reground(db, eid: int, o: dict) -> dict:
    if o.get("status") != "ok":
        return o
    data, *_ = service.prepare(db.get(Event, eid), False)
    draft = AnalysisContent(**o["draft"])
    final, removed = service.ground_detailed(draft, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data))
    return {**o, "final": final.model_dump(), "removed": removed, "regrounded": True}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--heldout-src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--heldout-out")
    a = ap.parse_args()
    db = v1.open_ro(a.db)
    src = json.loads(Path(a.src).read_text(encoding="utf-8"))
    for eid, ev in src["events"].items():
        ev["ollama"] = reground(db, int(eid), ev["ollama"])
    Path(a.out).write_text(json.dumps(src, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.heldout_src:
        h = json.loads(Path(a.heldout_src).read_text(encoding="utf-8"))
        h = {eid: reground(db, int(eid), o) for eid, o in h.items()}
        Path(a.heldout_out).write_text(json.dumps(h, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yeniden denetlendi:", a.out)


if __name__ == "__main__":
    main()
