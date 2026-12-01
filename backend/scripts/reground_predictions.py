"""M10.4 — eval_prediction.py çıktısındaki HAM tahminleri güncel korumalardan yeniden geçirir. Model ÇAĞRILMAZ, veritabanına YAZILMAZ
(oturum yalnız okunur, rollback). Koruma değişikliğinin etkisini aynı model çıktısı üzerinde ölçmek için.

Kullanım (backend/ içinden): python scripts/reground_predictions.py ../docs/eval/m104/<ad>.json [...]
"""
import json
import sys
from pathlib import Path

from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.analysis import service  # noqa: E402
from app.analysis.schema import AnalysisContent, Prediction, PredictionItem  # noqa: E402
from app.db import SessionLocal  # noqa: E402


def main(paths: list[str]) -> None:
    db = SessionLocal()
    try:
        for path in paths:
            rows = json.loads(Path(path).read_text(encoding="utf-8"))["rows"]
            kept = total = 0
            print(f"== {Path(path).name}")
            for r in rows:
                if "error" in r:
                    continue
                data, *_ = service.prepare(service._load_event(db, r["event_id"]), False)
                items = []
                for it in r["raw_items"]:
                    try:
                        items.append(PredictionItem(**{k: it.get(k) for k in PredictionItem.model_fields if k in it}))
                    except ValidationError:
                        pass  # ayrıştırıcı da atlar (ör. 3+ cümle)
                total += 1
                content, drops = service.ground_detailed(AnalysisContent(prediction=Prediction(items=items)), {s.ref for s in data.sources},
                                                         data.support_level, service.build_corpus(data))
                ok = bool(content.prediction.items)
                kept += ok
                why = next((d["reason"] for d in drops if d.get("layer") == "prediction"), "" if items else "ayrıştırmada atlandı")
                print(f"  #{r['event_id']}: {'GEÇTİ' if ok else 'elendi'} {why[:110]}")
            print(f"  korumadan geçen: {kept}/{total}")
    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main(sys.argv[1:])
