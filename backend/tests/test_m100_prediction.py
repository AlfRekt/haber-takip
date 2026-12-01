"""M10.0a: analiz şemasında kesin yön tahmini (prediction). Ağsız."""
import json
import re
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "scripts"))
import eval_guards  # noqa: E402

from app.analysis import mock, prompts, service  # noqa: E402
from app.analysis.mock import MockProvider  # noqa: E402
from app.analysis.providers.ollama import parse_content  # noqa: E402
from app.analysis.schema import (NO_PREDICTION, AnalysisContent, EventAnalysis, Fact, Interpretation, Prediction,  # noqa: E402
                                 PredictionItem)
from app.models import EventAnalysisRow  # noqa: E402

from .test_analysis import mk  # noqa: E402

SRC = [{"publisher": "Reuters", "title": "NVIDIA shares fall after export curbs on AI chips"}]


def item(**kw):
    base = dict(ticker_or_entity="NVIDIA", direction="down", horizon="1 ay", evidence_refs=["S1"],
                rationale="NVIDIA hisseleri ihracat kısıtları nedeniyle düşecek.", strongest_counter="Kısıtlar zaten fiyatlanmış olabilir.")
    return PredictionItem(**{**base, **kw})


def ground(pred, interps=(), facts=(), sources=SRC, companies=("NVIDIA",)):
    data = eval_guards.synthetic_input({"sources": sources, "companies": list(companies)})
    content = AnalysisContent(prediction=pred, interpretations=list(interps), facts=list(facts))
    return service.ground_detailed(content, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data), False)


# ---------------------------------------------------------------- şema
@pytest.mark.parametrize("direction", ["flat", "unclear", "", None, "UP"])
def test_direction_is_only_up_or_down(direction):
    with pytest.raises(ValidationError):
        item(direction=direction)


def test_horizon_is_controlled_and_no_probability_field_exists():
    with pytest.raises(ValidationError):
        item(horizon="2 yıl")
    assert not {"probability", "confidence"} & set(PredictionItem.model_fields)


def test_item_without_citation_is_rejected_by_schema():
    with pytest.raises(ValidationError):
        item(evidence_refs=[])


def test_rationale_max_three_sentences_counter_one_sentence():
    item(rationale="Bir. İki. Üç.")
    with pytest.raises(ValidationError):
        item(rationale="Bir. İki. Üç. Dört.")
    with pytest.raises(ValidationError):
        item(strongest_counter="Bir. İki.")
    item(strongest_counter="NVIDIA Corp. ile ilgili tek cümle.")  # kısaltma cümle sonu sayılmaz


# ---------------------------------------------------------------- denetim (ground)
def test_valid_definite_prediction_is_kept_without_hedging():
    out, removed = ground(Prediction(items=[item()]))
    assert [i.direction for i in out.prediction.items] == ["down"] and out.prediction.unknown == "" and not removed


@pytest.mark.parametrize("refs", [["S9"], ["S1", "S9"]])
def test_prediction_with_invalid_citation_is_not_saved_and_unknown_is_written(refs):
    out, removed = ground(Prediction(items=[item(evidence_refs=refs)]))
    assert out.prediction.items == [] and out.prediction.unknown == NO_PREDICTION
    assert removed[0]["layer"] == "prediction" and any(u.question.startswith("Tahmin (NVIDIA)") for u in out.unknowns)


def test_second_prediction_for_same_entity_is_not_shown():
    out, removed = ground(Prediction(items=[item(), item(ticker_or_entity="nvidia", direction="up")]))
    assert [i.direction for i in out.prediction.items] == ["down"] and removed[0]["code"] == "duplicate"


def test_missing_prediction_from_provider_becomes_no_prediction_unknown():
    out, _ = ground(None)
    assert out.prediction == Prediction(items=[], unknown=NO_PREDICTION)


def test_certainty_is_relaxed_only_in_prediction_not_in_interpretations():
    certain = "NVIDIA kesinlikle düşecek."
    with pytest.raises(ValidationError):
        Interpretation(kind="affected", text=certain, basis_refs=["S1"])
    unhedged = Interpretation(kind="affected", text="NVIDIA hisseleri düşecektir.", basis_refs=["S1"], evidence="shares fall after export curbs")
    out, removed = ground(Prediction(items=[item(rationale=certain)]), interps=[unhedged])
    assert out.prediction.items and not out.interpretations
    assert [r["code"] for r in removed] == ["unhedged"] and removed[0]["layer"] == "interpretations"


@pytest.mark.parametrize("kw", [
    {"rationale": "NVIDIA gelirleri 40 milyar dolar düşecek."},  # kaynakta olmayan sayı
    {"rationale": "Ayrıca Huawei pazar payı kazanacak."},  # kaynakta olmayan özel isim
    {"strongest_counter": "Ancak AMD daha çok etkilenecek."},  # karşı argümanda da uydurma isim yok
    {"ticker_or_entity": "NVDA"},  # kaynakta olmayan sembol
    {"rationale": "Haberin ayrıntılarına göre NVIDIA düşecek."},  # gövde iddiası (yalnızca başlık görüldü)
    {"rationale": "NVIDIA'ya açılan dava nedeniyle hisse düşecek."},  # atıf yapılan kaynakta olmayan kavram (dava)
])
def test_fabrication_guards_still_apply_to_prediction(kw):
    out, removed = ground(Prediction(items=[item(**kw)]))
    assert out.prediction.items == [] and out.prediction.unknown == NO_PREDICTION and removed[0]["layer"] == "prediction"


def test_fact_guards_unchanged():
    out, removed = ground(Prediction(items=[item()]), facts=[Fact(text="Uydurma olgu", source_refs=["S7"])])
    assert not out.facts and removed[0]["layer"] == "facts" and out.prediction.items


# ---------------------------------------------------------------- mock (DEMO) yön eşlemesi
def _mock(event_type, companies=("NVIDIA Corp.",)):
    data = eval_guards.synthetic_input({"sources": SRC, "companies": list(companies), "event_type": event_type, "topic": "X"})
    return MockProvider().analyze(data).prediction


@pytest.mark.parametrize("event_type,direction", [("legal_regulatory", "down"), ("export_control", "down"), ("bankruptcy", "down"),
                                                  ("m_and_a", "up"), ("product_tech", "up"), ("dividend", "up")])
def test_mock_maps_event_type_tone_to_direction(event_type, direction):
    p = _mock(event_type)
    assert [(i.ticker_or_entity, i.direction, i.generic) for i in p.items] == [("NVIDIA Corp.", direction, True)]
    assert p.items[0].rationale.startswith("[ŞABLON]") and p.items[0].strongest_counter.startswith("[ŞABLON]")


@pytest.mark.parametrize("event_type", ["earnings", "macro_policy", "management_change", "other", ""])
def test_mock_neutral_or_unclassified_type_has_no_direction(event_type):
    assert _mock(event_type) == Prediction(items=[], unknown="[ŞABLON] tür belirsiz, yön üretilmedi.")


def test_mock_tone_lists_match_frontend_labels_ts():
    ts = (ROOT / "frontend" / "src" / "labels.ts").read_text(encoding="utf-8")
    block = re.search(r"EVENT_TYPE_TONES[^{]*\{(.*?)\}", ts, re.S).group(1)
    pairs = dict(re.findall(r"(\w+):\s*'(negative|positive)'", block))
    assert {k for k, v in pairs.items() if v == "negative"} == mock.NEGATIVE_TYPES
    assert {k for k, v in pairs.items() if v == "positive"} == mock.POSITIVE_TYPES


def test_mock_end_to_end_saves_prediction_and_new_disclaimer(session_factory):
    with session_factory() as db:
        a = service.generate(db, mk(db), MockProvider())  # product_tech → up
    assert a.meta.is_demo and [i.direction for i in a.content.prediction.items] == ["up"]
    assert "Tahmin yapay zekâ çıktısıdır ve gerekçeleri aşağıdadır; yatırım tavsiyesi değildir." in a.disclaimer
    assert "kesin piyasa tahmini içermez" not in a.disclaimer
    assert not any("kesin etki tahmini" in u.reason for u in a.content.unknowns)


# ---------------------------------------------------------------- eski önbellek
def test_old_cache_record_without_prediction_is_readable_and_stale(session_factory):
    with session_factory() as db:
        eid = mk(db)
        service.generate(db, eid, MockProvider())
        row = db.query(EventAnalysisRow).one()
        payload = json.loads(json.dumps(row.payload))
        payload["content"].pop("prediction")
        row.payload, row.schema_version, row.input_hash = payload, "3", "old-hash"
        db.commit()
        a = service.latest(db, eid, MockProvider())
    assert a.content.prediction is None and a.meta.stale and a.meta.schema_version == "3"
    EventAnalysis.model_validate(a.model_dump())  # API yanıtı olarak serileşir


# ---------------------------------------------------------------- Ollama ayrıştırma
def _model_json(pred):
    return json.dumps({"interpretations": [], "watch_items": [], **({"prediction": pred} if pred is not None else {})})


def test_ollama_parses_prediction_and_skips_invalid_items_only():
    good = {"ticker_or_entity": "NVIDIA", "direction": "down", "horizon": "1 hafta", "rationale": "Düşecek.",
            "evidence_refs": ["S1"], "strongest_counter": "Fiyatlanmış olabilir."}
    bad = [{**good, "direction": "flat"}, {**good, "evidence_refs": []}, {**good, "horizon": "5 yıl"}, "x", {**good, "rationale": ""}]
    p = parse_content(_model_json({"items": [good, *bad]})).prediction
    assert [(i.ticker_or_entity, i.direction, i.horizon) for i in p.items] == [("NVIDIA", "down", "1 hafta")]
    assert parse_content(_model_json(None)).prediction == Prediction()
    assert parse_content(_model_json("garbage")).prediction == Prediction()


def test_response_schema_and_prompt_carry_prediction():
    p = prompts.response_schema(["S1", "S2"])
    assert "prediction" in p["required"]
    props = p["properties"]["prediction"]["properties"]["items"]["items"]["properties"]
    assert props["direction"]["enum"] == ["up", "down"] and props["horizon"]["enum"] == ["1 hafta", "1 ay", "3 ay"]
    assert props["evidence_refs"]["items"]["enum"] == ["S1", "S2"] and props["evidence_refs"]["minItems"] == 1
    assert '"prediction"' in prompts.SYSTEM and "NO probability" in prompts.SYSTEM


def test_m101_prompt_and_schema_require_at_least_one_prediction():
    """M10.1: canlı denemede (olay #327) model boş liste döndürdü; kurul kararı her analizde yön ister."""
    sch = prompts.response_schema(["S1"])["properties"]["prediction"]["properties"]["items"]
    assert sch["minItems"] == 1 and sch["maxItems"] == 2
    assert "ALWAYS write 1-2 items" in prompts.SYSTEM
    assert 'return an empty "items" list' not in prompts.SYSTEM and "Write 0-2 items" not in prompts.SYSTEM
