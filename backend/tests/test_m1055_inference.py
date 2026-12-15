"""M10.55: işaretli çıkarım ('inference' türü) ve kaynakta olmayan faiz kararı koruması.
Örnek metinler gerçek analizlerden: A11/#18 ve #916 ("faiz ... sabit tutma kararı aldı", kaynak yalnız "issues FOMC statement"),
M10.54 #916 ("faizlerin sabit kalacağı belirtilir"), #1021 (kaynak "Fed raises interest rates": artırma DOĞRU)."""
import json

from app.analysis import prompts, service
from app.analysis.provider import AnalysisInput
from app.analysis.schema import AnalysisContent, Interpretation, Prediction, PredictionItem, SourceRef
from app.analysis.strict import fabricated_outcome, intent_cause_problem

FOMC = "Federal Reserve issues FOMC statement"
RAISE = "Stocks, Nvidia fall after Fed raises interest rates"
CHIP = "Acme launches new data center chip"


def data(title):
    s = SourceRef(ref="S1", source_id=1, url="https://x.example/1", publisher="X", source_type="news_aggregated", title=title,
                  published_at="2026-12-10T19:00:00")
    return AnalysisInput(event_id=1, title=title, event_type="macro", topic_label="Makro", companies=("Acme",), sectors=(), countries=("ABD",),
                         event_date="2026-12-10", verification_status="single_source", support_level="limited", sources=(s,))


def ground(title, interps=(), pred=None):
    d = data(title)
    content = AnalysisContent(interpretations=list(interps), prediction=pred)
    return service.ground_detailed(content, {"S1"}, "limited", service.build_corpus(d))


def interp(text, kind, evidence):
    return Interpretation(kind=kind, text=text, basis_refs=["S1"], evidence=evidence)


# ---- uydurma karar/sonuç ----

def test_real_fabricated_rate_decisions_are_caught():
    assert fabricated_outcome("Federal Reserve, FOMC bildirisiyle faiz oranlarını sabit tutma kararı aldı.", FOMC)
    assert fabricated_outcome("Bildiride faizlerin sabit kalacağı belirtilir, hisse baskı altında kalır.", FOMC)
    assert fabricated_outcome("Fed faizleri sabit tuttu.", RAISE)  # kaynağın TERSİ


def test_sourced_or_hedged_rate_statements_pass():
    assert fabricated_outcome("Federal Reserve, faizleri artırarak büyümeyi yavaşlatmaya karar verdi.", RAISE) is None  # #1021
    assert fabricated_outcome("Eğer Fed faizleri artırırsa hisseler düşebilir.", FOMC) is None
    assert fabricated_outcome("Fed faizleri indirebilir.", FOMC) is None
    assert fabricated_outcome("Fed'in faiz kararı piyasaları etkileyebilir.", FOMC) is None
    assert fabricated_outcome("Fed'in faiz politikasını değiştirmesi izlenmeli.", FOMC) is None  # 'değiştir-' kapsam dışı (gerçek örnek yok)


def test_fabricated_outcome_removed_from_prediction_and_interpretation():
    pred = Prediction(items=[PredictionItem(ticker_or_entity="Acme", direction="down", horizon="1 hafta", evidence_refs=["S1"],
                                            rationale="Bildiride faizlerin sabit kalacağı belirtilir, hisse baskı altında kalır.",
                                            strongest_counter="Bildiri piyasada zaten bekleniyordu.")])
    bad = interp("Federal Reserve faizleri sabit tuttu ve bu Acme hissesini etkileyebilir.", "mechanism", "issues FOMC statement")
    out, removed = ground(FOMC, [bad], pred)
    assert out.prediction.items == [] and out.interpretations == []
    assert {r["code"] for r in removed} == {"other", "outcome"}
    assert any("faiz kararı" in r["reason"] for r in removed if r["layer"] == "prediction")


# ---- işaretli çıkarım ----

def test_marked_hedged_inference_kept_and_unmarked_intent_still_dropped():
    text = "Acme bu çiple veri merkezi pazarındaki payını artırmak amacıyla hareket ediyor olabilir."
    out, removed = ground(CHIP, [interp(text, "inference", "launches new data center chip"),
                                 interp(text, "mechanism", "new data center chip")])
    assert [i.kind for i in out.interpretations] == ["inference"]
    assert [r["code"] for r in removed] == ["intent"]  # aynı niyet 'mechanism' türünde işaretsiz: çıkarılır


def test_inference_attributed_to_source_is_dropped():
    assert intent_cause_problem("Başlığa göre Acme pazar payını artırmak istiyor olabilir.", "new chip", "inference")
    assert intent_cause_problem("Kaynak, Acme'nin pazar payı hedeflediğini belirtiyor olabilir.", "new chip", "inference")
    assert intent_cause_problem("Acme pazar payını artırmak istiyor olabilir.", "new chip", "inference") is None
    assert intent_cause_problem("Bu, talep zayıflığının belirtisi olabilir.", "new chip", "inference") is None  # 'belirti' = işaret, atıf değil


def test_unhedged_inference_is_dropped():
    out, removed = ground(CHIP, [interp("Acme pazar payını artırmak istiyor.", "inference", "launches new data center chip")])
    assert out.interpretations == [] and removed[0]["code"] == "unhedged"


def test_amaciyla_counts_as_intent_outside_inference():  # önceden 'amaç' kalıbı 'amacıyla'yı (ç→c) kaçırıyordu
    assert intent_cause_problem("Acme payını artırmak amacıyla hareket edebilir.", "new chip", "mechanism")


def test_prompt_allows_marked_inference_and_scenarios():
    s = prompts.SYSTEM
    assert 'ONLY in "inferences"' in s and "inferences" in prompts.response_schema(["S1"])["required"]
    assert "scenario_positive and one scenario_negative" in s
    assert prompts.PROMPT_VERSION == "ollama-15"


def test_provider_maps_inferences_field_to_inference_kind():
    from app.analysis.providers.ollama import parse_content
    out = parse_content(json.dumps({"interpretations": [], "watch_items": [], "inferences": [
        {"text": "Acme payını korumak istiyor olabilir.", "refs": ["S1"], "evidence": "launches new data center chip"}]}))
    assert [(i.kind, i.basis_refs, i.evidence) for i in out.interpretations] == [("inference", ["S1"], "launches new data center chip")]
    assert parse_content(json.dumps({"interpretations": [], "watch_items": []})).interpretations == []  # eski çıktı biçimi geçerli
