"""M10.53: 'aklama'/'saklama' sözcük başı düzeltmesi, Fed ↔ Federal Reserve eşdeğerliği ve koruma kaydının bölümü (layer).
Örnek metinler gerçek analizlerden (M10.52 raporu: #617, #476, #1021)."""
from app.analysis.concepts import fold, ungrounded_concepts
from app.analysis.guards import Corpus, ungrounded_terms
from app.analysis.schema import AnalysisContent, Prediction, PredictionItem
from app.analysis.service import _guard_layer, ground_detailed

SRC_617 = "US-Blacklisted Chinese AI Firm Used Computing Firm Reliant On Nvidia Chips For Model Training: Report"
SRC_476 = "AI Chip Loan Worth $3.1 Billion Stalls Despite Nvidia Backstop"
SRC_1021 = "Stocks, Nvidia fall after Fed raises interest rates"


def names(text, src):
    return [n for n, _ in ungrounded_concepts(text, fold(src))]


def test_yasaklama_is_not_money_laundering_or_custody():  # #617 yorum ve tahmin
    assert names("ABD'nin bu şirketleri yasaklaması, NVIDIA'nın pazar payına olumsuz etki yapabilir.", SRC_617) == []
    pred = ("ABD tarafından yasaklanan Çinli bir yapay zeka firmasının ... ABD'nin bu tür firmaları yasaklama politikasına "
            "uygun olmayan bir durum olarak değerlendirilir")
    assert "kara para" not in names(pred, SRC_617) and "saklama (custody)" not in names(pred, SRC_617)


def test_duraklama_is_not_money_laundering():  # #476 yorum
    assert names("AI çip üretimindeki bu duraklama, sektörün büyümesini yavaşlatabilir.", SRC_476) == []


def test_real_laundering_and_custody_still_caught():
    assert "kara para" in names("Şirket kara para aklama soruşturmasıyla karşı karşıya kalabilir.", SRC_476)
    assert "kara para" in names("Aklama iddiaları hisseyi etkileyebilir.", SRC_476)
    assert "saklama (custody)" in names("Saklama hizmetleri etkilenebilir.", SRC_476)


def test_yasaklama_in_source_does_not_ground_laundering():
    assert "kara para" in names("Kara para iddiası etkileyebilir.", "ihracat yasaklaması genişletildi")


def test_federal_reserve_grounded_by_fed():  # #1021 tahmin
    corpus = Corpus.build([SRC_1021, "NVIDIA Corp.", "ABD"])
    text = ("Federal Reserve, faizleri artırarak ekonomik büyüme hızını yavaşlatmaya karar verdi. Faizlerin artması, yatırımcıların "
            "hisse senedi alımını azaltır ve bu da NVIDIA'nın hisse değerini baskı altında bırakır.")
    assert ungrounded_terms(text, corpus) == []
    assert ungrounded_terms("Karar sonrası Federal Reserve'ün açıklaması izlenebilir.", corpus) == []


def test_fed_grounded_by_federal_reserve_and_not_otherwise():
    full = Corpus.build(["Federal Reserve holds rates steady"])
    assert ungrounded_terms("Bu karar sonrası Fed'in sözleri izlenebilir.", full) == []
    other = Corpus.build(["Stocks fall on weak jobs data"])
    assert ungrounded_terms("Bu karar sonrası Fed'in sözleri izlenebilir.", other) == ["Fed"]
    assert "Reserve" in ungrounded_terms("Bu karar sonrası Federal Reserve izlenebilir.", other)


def test_guard_records_carry_layer():
    corpus = Corpus.build([SRC_1021])
    content = AnalysisContent(facts=[], source_claims=[], interpretations=[], counterarguments=[], unknowns=[], watch_items=[],
                              prediction=Prediction(items=[PredictionItem(
                                  ticker_or_entity="Nvidia", direction="down", horizon="1 hafta", evidence_refs=["S9"],
                                  rationale="Fed kararı hisseyi baskılar.", strongest_counter="Etki kısa sürebilir.")], unknown=""))
    out, removed = ground_detailed(content, {"S1"}, "limited", corpus)
    guard = [u for u in out.unknowns if u.origin == "guard" and "«" in u.question]
    assert [u.layer for u in guard] == ["prediction"] and removed[0]["layer"] == "prediction"


def test_guard_layer_inferred_for_old_records():
    assert _guard_layer("Tahmin (NVIDIA Corp.): «Federal Reserve, faizleri»") == "prediction"
    assert _guard_layer("Kaynakta dayanağı olmayan kavram: «AI çip üretimindeki»") == "interpretations"
    assert _guard_layer("Dayanak bulunamadı (alıntı kaynakta yok): «x»") == "interpretations"
    assert _guard_layer("Çıkarıldı (izleme maddesi): «x»") == "watch_items"
    assert _guard_layer("Kaynakta olmayan olgu: «x»") == ""
    assert _guard_layer("Yapay zekâ yorumu var mı?") == ""
