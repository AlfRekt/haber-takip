"""M10.4: tahmin kalite denetimi (çelişki, İngilizce yer adı, mekanizma listesi). Ağsız; örnekler M10.2/M10.3 ölçümlerinden
kısaltılmış model çıktıları ve kurgusal metinlerdir."""
import pytest

from app.analysis import prompts, service
from app.analysis.predcheck import contradiction, english_place_names, mechanism_list, prediction_problem
from app.analysis.schema import AnalysisContent, Prediction, PredictionItem

from .test_ollama_provider import inp


@pytest.mark.parametrize("text,direction", [
    ("Microsoft 'Code Red' başlattı. Hukuki risk azalır, hisse baskı altında kalır.", "down"),  # M10.3 #336
    ("Program genişletildi. Şirket değer kazanır ama hisse baskı altında kalır.", "down"),
    ("Yeni ürün tanıtıldı. Hukuki risk artar ve hisse değer kazanır.", "up"),
    ("Yeni ürün tanıtıldı. Talep artar; hisse baskı altında kalır.", "up"),
])
def test_contradicting_rationale_is_caught(text, direction):
    assert contradiction(text, direction)


@pytest.mark.parametrize("text,direction", [
    ("Kısıtlama getirildi. Satılabilecek pazar daralır; hisse baskı altında kalır.", "down"),
    ("Uyum programı genişletildi. Hukuki risk azalır ve hisse değer kazanır.", "up"),
    ("Rakiplerin geliri artar. Bu nedenle hisse baskı altında kalır.", "down"),  # başka şirketin geliri yön işareti sayılmaz
    ("S&P kredi notu uyarısı verdi. Hukuki risk artarsa hisse baskı altında kalır.", "down"),
])
def test_consistent_rationale_passes(text, direction):
    assert contradiction(text, direction) is None


def test_english_place_names_in_turkish_rationale():
    assert english_place_names("Kısıtlamalar bazı Southeast Asian ve Brezilya ülkelerini etkiler.") == ["Southeast", "Asian"]
    assert english_place_names("Kısıtlamalar Güneydoğu Asya ve Brezilya'yı etkiler.") == []
    assert english_place_names("China pazarı daralır.") == ["China"]
    assert english_place_names("ABD kuralları sıkılaşır.") == []


def test_mechanism_list_is_only_the_formulaic_enumeration():
    assert mechanism_list("Gelir, talep ve maliyet mekanizmaları etkileniyor; hisse baskı altında kalır.") == ["gelir", "talep", "maliyet"]
    assert mechanism_list("Gelir, talep ve rekabet konumunu güçlendirir; hisse değer kazanır.") == ["gelir", "talep", "rekabet"]
    assert mechanism_list("Rekabet artar ve gelir azalır; hisse baskı altında kalır.") == []
    # tek neden-sonuç zinciri (M10.4 ölçümü #325, #265): liste değildir
    assert mechanism_list("Rekabetin artması, Microsoft'un gelir ve talep kaybına neden olur; hisse baskı altında kalır.") == []
    assert mechanism_list("Hukuki risk artarsa, şirketin gelirleri ve rekabet konumu olumsuz etkilenir.") == []


def test_prediction_problem_order_and_clean_pass():
    assert "çelişiyor" in prediction_problem("Hukuki risk azalır, hisse baskı altında kalır.", "down")
    assert "İngilizce" in prediction_problem("Southeast Asian satışları düşer; hisse baskı altında kalır.", "down")
    assert "liste" in prediction_problem("Gelir, talep ve rekabet konumu güçlenir; hisse değer kazanır.", "up")
    assert prediction_problem("Yeni ürün tanıtıldı. Talep artar ve hisse değer kazanır.", "up") is None


def _ground(rationale, direction="down", title="Acme Faces New Export Controls in Brazil and Southeast Asia"):
    data = inp(title=title, companies=("Acme Corp.",), countries=())
    item = PredictionItem(ticker_or_entity="Acme Corp.", direction=direction, horizon="1 hafta", rationale=rationale,
                          evidence_refs=["S1"], strongest_counter="Etkinin boyutu başlıkta yok.")
    content, removed = service.ground_detailed(AnalysisContent(prediction=Prediction(items=[item])), {"S1"}, "limited",
                                               service.build_corpus(data))
    return content.prediction, removed


def test_grounding_drops_flawed_prediction_and_explains():
    pred, removed = _ground("Acme Brezilya'da kısıtlamayla karşılaştı. Hukuki risk azalır, hisse baskı altında kalır.")
    assert pred.items == [] and pred.unknown
    assert removed[-1]["layer"] == "prediction" and removed[-1]["code"] == "quality" and "çelişiyor" in removed[-1]["reason"]


def test_grounding_keeps_clean_prediction_with_turkish_region_names():
    pred, removed = _ground("Acme Brezilya ve Güneydoğu Asya'da kısıtlamayla karşılaştı. Satış daralır; hisse baskı altında kalır.")
    assert [i.direction for i in pred.items] == ["down"] and not [r for r in removed if r["layer"] == "prediction"]


def test_company_names_are_not_mistaken_for_english_place_names():
    data = inp(title="Korean Air orders new jets", companies=("Korean Air",), countries=())
    item = PredictionItem(ticker_or_entity="Korean Air", direction="up", horizon="1 ay", rationale="Korean Air yeni uçak sipariş etti. Kapasite büyür; hisse değer kazanır.",
                          evidence_refs=["S1"], strongest_counter="Siparişin maliyeti başlıkta yok.")
    content, _ = service.ground_detailed(AnalysisContent(prediction=Prediction(items=[item])), {"S1"}, "limited", service.build_corpus(data))
    assert len(content.prediction.items) == 1


def test_mock_template_predictions_are_not_quality_checked():
    """Mock (DEMO) şablonu korpus olmadan topraklanır; kalite denetimi yalnız gerçek model çıktısına uygulanır."""
    item = PredictionItem(ticker_or_entity="Acme Corp.", direction="down", horizon="1 ay", rationale="[ŞABLON] Hukuki risk azalır, hisse baskı altında kalır.",
                          evidence_refs=["S1"], strongest_counter="[ŞABLON] karşı.", generic=True)
    content, _ = service.ground_detailed(AnalysisContent(prediction=Prediction(items=[item])), {"S1"}, "limited", None)
    assert len(content.prediction.items) == 1


def test_prompt_asks_for_turkish_region_names_and_direction_consistency():
    assert "Güneydoğu Asya" in prompts.PREDICTION_SYSTEM and "never in English" in prompts.PREDICTION_SYSTEM
    assert 'for "down" never "risk azalır"' in prompts.PREDICTION_SYSTEM


def test_inflected_turkish_region_names_are_grounded():
    from app.analysis.guards import ungrounded_terms
    corpus = service.build_corpus(inp(title="Acme halts shipments to Southeast Asian states", countries=()))
    assert ungrounded_terms("Acme sevkiyatı Güneydoğu Asya'daki ülkelere durdurdu.", corpus) == []
