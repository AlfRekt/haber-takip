"""M10.56: çıkarım/senaryo kalite korumaları (dar): senaryo yön çelişkisi, yönsüz "etkileyebilir", yoruma çok benzeyen çıkarım/senaryo.
Örnek metinler gerçek çıktılardan: analiz #41 (olay #1292) ve docs/review/m1056 ölçüm koşuları (#130, #682, #916)."""
from app.analysis import service
from app.analysis.provider import AnalysisInput
from app.analysis.schema import AnalysisContent, Interpretation, SourceRef
from app.analysis.strict import near_duplicate, scenario_polarity_problem, vague_effect_problem

TITLE = "Nvidia, CoreWeave Face New U.S. Restrictions on China AI Chip Access"
EV = "New U.S. Restrictions on China AI Chip Access"


def ground(interps):
    s = SourceRef(ref="S1", source_id=1, url="https://x.example/1", publisher="X", source_type="news_aggregated", title=TITLE,
                  published_at="2026-12-10T19:00:00")
    d = AnalysisInput(event_id=1, title=TITLE, event_type="regulation", topic_label="Teknoloji", companies=("NVIDIA",), sectors=(),
                      countries=("ABD", "Çin"), event_date="2026-12-10", verification_status="single_source", support_level="limited", sources=(s,))
    return service.ground_detailed(AnalysisContent(interpretations=interps), {"S1"}, "limited", service.build_corpus(d))


def it(kind, text):
    return Interpretation(kind=kind, text=text, basis_refs=["S1"], evidence=EV)


def test_polarity_guard_catches_analysis_41_and_measured_contradictions():
    # analiz #41: kısıtlama ARTARSA olumlu, AZALIRSA olumsuz etki (koşul ile yön çelişiyor)
    assert scenario_polarity_problem("scenario_positive", "Eğer ABD'nin Çin'e teknoloji ihracatına yönelik kısıtlamaları artarsa, "
                                     "NVIDIA'nın bu kararının pozitif bir etkisi olabilir.")
    assert scenario_polarity_problem("scenario_negative", "Eğer ABD'nin Çin'e teknoloji ihracatına yönelik kısıtlamaları azalırsa, "
                                     "NVIDIA'nın bu kararının negatif bir etkisi olabilir.")
    assert scenario_polarity_problem("scenario_negative", "Eğer ihracat kısıtlamaları artarsa, NVIDIA'nın maliyetleri azalabilir.")  # ölçüm #682
    assert scenario_polarity_problem("scenario_positive", "Kısıtlamalar kalkarsa, NVIDIA için olumsuz olabilir.")


def test_polarity_guard_keeps_consistent_scenarios_and_other_kinds():
    for kind, text in [("scenario_positive", "Eğer ihracat kısıtlamaları kaldırılırsa, NVIDIA'nın gelirleri artabilir."),
                       ("scenario_negative", "Eğer ihracat kısıtlamaları artırılırsa, NVIDIA'nın gelirleri azalabilir."),
                       ("scenario_positive", "Eğer borçlanma faizi düşerse, Amazon.com, Inc.'nin maliyetleri azalabilir."),
                       ("scenario_negative", "Eğer yeni yasalar uygulanırsa, NVIDIA'nın maliyetleri artabilir."),
                       ("why_it_matters", "Kısıtlamalar artarsa NVIDIA için olumlu olabilir.")]:
        assert scenario_polarity_problem(kind, text) is None, text


def test_vague_effect_guard_only_for_inference_and_scenarios():
    assert vague_effect_problem("inference", "ABD ekonomik büyüme hızını etkileyebilir.")  # ölçüm #916
    assert vague_effect_problem("inference", "Faiz artışı NVIDIA'nın satışlarını olumsuz etkileyebilir.") is None  # yön var
    assert vague_effect_problem("inference", "Kısıtlamalar NVIDIA'nın gelirlerini azaltabilir.") is None
    assert vague_effect_problem("why_it_matters", "Bu gelişme NVIDIA'yı etkileyebilir.") is None


def test_near_duplicate():
    a = "ABD ihracat kısıtlamaları NVIDIA'nın bu bölgelerdeki satış gelirlerini azaltabilir."
    assert near_duplicate("Eğer ABD ihracat kısıtlamaları artarsa, NVIDIA'nın bu bölgelerdeki gelirleri azalabilir.", [a])  # ölçüm #130
    assert near_duplicate("Eğer Kongre sorgusu sona ererse, NVIDIA'nın yatırımcı güveni artabilir.", [a]) is None


def test_grounding_drops_contradiction_and_similarity_but_not_mirrored_scenario_pair():
    content, removed = ground([
        it("why_it_matters", "Yeni kısıtlamalar NVIDIA'nın Çin'deki satışlarını azaltabilir."),
        it("inference", "Kısıtlamalar NVIDIA'nın Çin'deki satışlarını büyük ölçüde azaltabilir."),  # yoruma çok benzer
        it("scenario_positive", "Eğer kısıtlamalar kaldırılırsa, NVIDIA'nın gelirleri artabilir."),
        it("scenario_negative", "Eğer kısıtlamalar artarsa, NVIDIA'nın gelirleri azalabilir."),  # ayna çift: kalmalı
        it("scenario_negative", "Eğer kısıtlamalar artarsa, NVIDIA'nın maliyetleri azalabilir."),  # yön çelişkisi
    ])
    assert [i.kind for i in content.interpretations] == ["why_it_matters", "scenario_positive", "scenario_negative"]
    assert sorted(r["code"] for r in removed) == ["polarity", "similar"]
