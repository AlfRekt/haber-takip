"""M10.23: dil denetimine eklenen iki kalıp (M10.22 ollama-13 ölçümünde korumalardan geçen kötü yorumlar).

1. Cümle ORTASINDA çift çekince: "… olabilir bu durumdan … azalabilir".
2. Türkçe cümlede çevrilmemiş İngilizce parça: ülke/bölge adı ("Southeast Asian") veya İngilizce iyelik eki ("Nvidia's").
Ağsız; yalnız saf fonksiyonlar ve `ground_detailed`.
"""
import pytest

from app.analysis.glossary import english_fragment, language_problem

BAD = [
    "NVIDIA AI chips' ban olabilir Gigabyte'ın Çin pazarında satışlarını etkileyebilir.",  # gözlenen (#225)
    "Gigabyte'ın ABD'den ihracatı olabilir bu durumdan etkilenerek azalabilir.",  # gözlenen (#225)
    "NVIDIA'nın Southeast Asian pazarında faaliyetlerinde olası bir azalma olabilir.",  # gözlenen (#130)
    "Nvidia's satışları Çin'de azalabilir.",
    "Şirketin Japan pazarındaki payı değişebilir.",
]
GOOD = [
    "Satışlar azalabilir ve maliyetler artabilir.",
    "Bu karar sektörü etkileyebilir, yatırımcı güveni azalabilir.",
    "Kararın etkisi sınırlı olabilir; yine de fiyatlar değişebilir.",
    "Etkisi olabilir ve talep değişebilir.",
    "Eğer bu programlar etkili olursa, NVIDIA'nın ihracat süreçlerinde daha fazla güven sağlayabilir ve riskleri azaltabilir.",
    "NVIDIA'nın Güneydoğu Asya satışları azalabilir.",
    "«Nvidia's restricted AI servers» başlığına göre talep değişebilir.",  # alıntı içi serbest
    "FED'in bildirisi ABD ekonomisinde faiz oranları üzerinde etkisi olabilir.",
]


@pytest.mark.parametrize("text", BAD)
def test_bad_patterns_are_flagged(text):
    assert language_problem(text)


@pytest.mark.parametrize("text", GOOD)
def test_valid_turkish_is_not_flagged(text):
    assert language_problem(text) is None


def test_event_names_with_english_possessive_are_allowed():
    assert english_fragment("McDonald's satışları etkilenebilir.") is not None
    assert english_fragment("McDonald's satışları etkilenebilir.", ("McDonald's",)) is None


def test_ground_drops_interpretation_with_english_place_name():
    from app.analysis import service
    from app.analysis.guards import Corpus
    from app.analysis.schema import AnalysisContent, Interpretation
    title = "Nvidia halts server shipments to Southeast Asian nations"
    corpus = Corpus.build([title, "Nvidia"])
    import dataclasses
    corpus = dataclasses.replace(corpus, ref_texts={"S1": title.casefold()}, concept_text=title, names=("NVIDIA Corp.",))
    content = AnalysisContent(facts=[], source_claims=[], interpretations=[
        Interpretation(kind="affected", text="Nvidia'nın Southeast Asian satışları azalabilir.", basis_refs=["S1"], confidence="low",
                       evidence="halts server shipments"),
        Interpretation(kind="affected", text="Nvidia'nın sunucu sevkiyatları azalabilir.", basis_refs=["S1"], confidence="low",
                       evidence="halts server shipments"),
    ], counterarguments=[], unknowns=[], watch_items=[])
    out, removed = service.ground_detailed(content, {"S1"}, "limited", corpus)
    assert [r["code"] for r in removed if r["layer"] == "interpretations"] == ["language"]
    assert [i.text for i in out.interpretations] == ["Nvidia'nın sunucu sevkiyatları azalabilir."]
