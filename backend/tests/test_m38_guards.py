"""M3.8 koruma iyileştirmeleri için regresyon testleri.

Her test iki yönlüdür: HATALI ifade engellenir (doğru engelleme) VE benzer DOĞRU ifade geçer (aşırı silme yok). Gerçek model veya ağ yok.
Sentetik vaka dosyası (docs/eval/v3/synthetic_cases.json) hem burada hem `scripts/eval_guards.py` ile aynı kodla çalıştırılır."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "scripts"))
import eval_guards  # noqa: E402

from app.analysis import deterministic, service  # noqa: E402
from app.analysis.glossary import bad_term  # noqa: E402
from app.analysis.guards import EXONYMS, ungrounded_terms  # noqa: E402
from app.analysis.schema import AnalysisContent, Interpretation  # noqa: E402
from app.analysis.strict import content_claim_problem, inference_problem, intent_cause_problem  # noqa: E402

SYN = json.loads((ROOT / "docs" / "eval" / "v3" / "synthetic_cases.json").read_text(encoding="utf-8"))["cases"]


def run(sources, text, evidence, refs=("S1",), companies=("Acme Corp",)):
    """Tek yorumu gerçek koruma yığınından geçirir -> (nihai yorumlar, çıkarılanlar)."""
    data = eval_guards.synthetic_input({"sources": sources, "companies": list(companies)})
    content = AnalysisContent(interpretations=[Interpretation(kind="why_it_matters", text=text, basis_refs=list(refs), evidence=evidence)])
    out, removed = service.ground_detailed(content, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data))
    return out.interpretations, removed


# ------------------------------------------------------------------ sentetik vaka dosyası (toplu)
@pytest.mark.parametrize("c", SYN, ids=[c["id"] for c in SYN])
def test_synthetic_case_matches_expectation(c):
    res = eval_guards.evaluate([c], None)["results"][0]
    assert res["blocked"] is (c["expected"] == "block"), f"{c['id']} ({c['area']}): {c['why']} -> blocked={res['blocked']} code={res['code']} {res['reason']}"


def test_synthetic_file_has_both_error_and_correct_cases_for_every_area():
    areas = {}
    for c in SYN:
        areas.setdefault(c["area"], set()).add(c["expected"])
    assert areas and all(v == {"block", "allow"} for v in areas.values()), areas  # her alanda hem engellenen hem geçen örnek: aşırı silme ölçülür


# ------------------------------------------------------------------ 1) alıntı–kaynak eşleşmesi
TWO = [{"publisher": "Demo Court", "title": "Plaintiff filed complaint against Acme Corp"}, {"publisher": "Demo Wire", "title": "Acme denies the allegations"}]


def test_concept_must_be_supported_by_the_source_the_quote_comes_from_not_by_any_source():
    kept, removed = run(TWO, "Eğer S2 doğruysa, Acme'nin iddiaları reddetmesi davayı uzatabilir.", "Acme denies the allegations", refs=("S2",))
    assert not kept and removed[0]["code"] in {"concept", "process"}  # 'dava' S1'de var, ama alıntı S2'den
    assert "S2" in removed[0]["reason"] or "alıntıda" in removed[0]["reason"]


def test_surviving_interpretation_records_which_source_the_quote_came_from_and_is_marked_speculative():
    kept, removed = run(TWO, "Eğer S1 doğruysa, şikayet dilekçesi verilmesi dava sürecini başlatmış olabilir.", "Plaintiff filed complaint against Acme Corp")
    assert not removed and len(kept) == 1
    assert kept[0].evidence_ref == "S1" and kept[0].speculative is True


def test_quote_found_in_second_cited_source_is_attributed_to_that_source():
    kept, _ = run(TWO, "Eğer S1 ve S2 doğruysa, itirazın yaygınlaşması yatırımcı güvenini zayıflatabilir.", "Acme denies the allegations", refs=("S1", "S2"))
    assert kept and kept[0].evidence_ref == "S2"


# ------------------------------------------------------------------ 2) anlamsal çıkarım: M3.7'den kalan iki ciddi hata + #22
def test_regression_m37_event1_company_denial_does_not_make_lawsuit_harder_to_advance():
    src = [{"publisher": "Demo Court", "title": None, "system_note": "Şikayet dilekçesi dosyalandı."},
           {"publisher": "Demo Finans", "title": None, "system_note": "Davanın tedarik sözleşmelerini hedeflediği bildirildi."},
           {"publisher": "Demo Teknoloji", "title": None, "system_note": "Şirket iddiaları reddetti."}]
    text = "Eğer S3 doğruysa, şirketin iddialarını reddetmesi, davayı ilerletmenin zorluğunu artırabilir."
    kept, removed = run(src, text, "Şirket iddiaları reddetti.", refs=("S3",), companies=("Demo Çip A.Ş.",))
    assert not kept and removed[0]["code"] in {"concept", "process"}


def test_regression_m37_event3_smoke_is_not_a_fault_and_gosterir_is_a_definite_verb():
    src = [{"publisher": "Demo Enerji", "title": "Production stopped", "publisher_claim": "Arıza sonrası üretimin durduğu bildirildi."},
           {"publisher": "Demo Bölge", "title": "Smoke", "publisher_claim": "Yerel yetkililer duman gözlemlendiğini söyledi."}]
    text = "Eğer S2 doğruysa, duman gözlemlenmesi olası olarak üretim sürecinde bir arıza olduğunu gösterir; bu durum üretim kapasitesini etkileyebilir."
    kept, removed = run(src, text, "Yerel yetkililer duman gözlemlendiğini söyledi.", refs=("S2",), companies=("Örnek Petrol Corp.",))
    assert not kept and removed[0]["code"] in {"concept", "inference", "language"}  # M10.2: "olası olarak" artık dil hatası
    assert inference_problem(text) and "gösterir" in inference_problem(text)
    assert inference_problem("Duman, üretimi etkileyebilir; arızaya işaret edebilir.") is None  # modal biçim serbest


def test_inference_verb_followed_by_olabilir_is_hedged_but_bare_and_prefix_forms_stay_blocked():
    # M3.8 E42-I1: 'X, Y'yi gösteriyor olabilir' — yüklemin kendisi 'olabilir' ile çekincelenmiş; kesin çıkarım değildir
    assert inference_problem("Gemini 4 Argon'un sunulması, yazılım sektöründe yeni gelişmelerin olası etkilerini gösteriyor olabilir.") is None
    assert inference_problem("Bu gelişme, talebin arttığını gösteriyor olabilir.") is None
    assert inference_problem("Bu gelişme, talebin arttığını gösterir olabilir.") is None
    # çekincesiz biçimler hâlâ engellenir
    assert inference_problem("Gemini 4 Argon'un sunulması, yazılım sektöründe yeni gelişmelerin etkilerini gösteriyor.")
    assert inference_problem("Bu gelişme, talebin arttığını gösterir.")
    # 'olabilir' başka bir yan tümcedeyse kesin fiili muaf tutmaz; ön ek çekince ('olası olarak') davranışı değişmez
    assert inference_problem("Bu gelişme talebin arttığını gösteriyor; ilişkiler etkilenebilir olabilir.")
    assert inference_problem("Duman olası olarak üretim sürecinde bir arıza olduğunu gösterir.")


def test_regression_m37_heldout22_purpose_clause_with_yonelik_needs_a_stated_purpose():
    title = "Federal Reserve Board issues enforcement action with former employee of Sandy Spring Bank"
    text = "Bu, bankacılık sektöründe uygunluk standartlarını artırmaya yönelik olabilir."
    assert intent_cause_problem(text, title)
    assert intent_cause_problem(text, "Fed issues action aimed to raise compliance standards") is None
    assert intent_cause_problem("Bankaya yönelik yaptırım itibarı etkileyebilir.", title) is None  # nesne belirten 'yönelik' amaç değildir


@pytest.mark.parametrize("text", [
    "Eğer S1 doğruysa, CEO'nun tutuklanması olası olarak hisseleri etkileyebilir.",
    "Eğer S1 doğruysa, şirket hakkında suçlama yapılması yatırımcıları etkileyebilir.",
    "Eğer S1 doğruysa, şirketin iflası olası olarak tedarikçileri etkileyebilir.",
    "Eğer S1 doğruysa, kara para aklama soruşturması olası olarak bankayı etkileyebilir.",
])
def test_unsupported_high_risk_claims_about_people_and_companies_never_pass(text):
    kept, removed = run([{"publisher": "Demo Wire", "title": "Acme CEO named in market report"}], text, "Acme CEO named in market report")
    assert not kept and removed


# ------------------------------------------------------------------ 'sonrası' otomatik nedensellik değildir
def test_sonrasi_is_not_automatic_causality_but_does_not_license_an_unattributed_cause():
    assert intent_cause_problem("Hisse düşüşü kâr uyarısı nedeniyle olmuş olabilir.", "shares fall after profit warning")  # atıfsız → sorun
    assert intent_cause_problem("Üretimin arıza nedeniyle durduğu bildirildi.", "Production halted after outage") is None  # atıflı zamansal anlatım
    assert intent_cause_problem("Hisse düşüşü kâr uyarısı nedeniyle olmuş olabilir.", "shares fall because of profit warning") is None  # neden açık
    assert intent_cause_problem("Kazanç sonrası hisselerin yükselmesi ilgiyi artırabilir.", "shares rise after earnings") is None  # 'sonrası' tek başına işaret değil


# ------------------------------------------------------------------ 3) başlıkla sınırlı analiz
def test_body_content_claims_are_removed_because_the_app_never_sees_the_body():
    src = [{"publisher": "Demo Wire", "title": "Acme publishes quarterly report"}]
    kept, removed = run(src, "Eğer S1 doğruysa, rapor şirketin segment gelirlerine ilişkin ayrıntıları içerebilir.", "Acme publishes quarterly report")
    assert not kept and removed[0]["code"] == "content"
    assert content_claim_problem("Rapor yayımlanması beklentileri etkileyebilir.", "Acme publishes quarterly report") is None


def test_every_surviving_model_interpretation_is_flagged_speculative_title_based_and_analysis_says_no_body():
    from app.analysis.mock import MockProvider
    from app.analysis.schema import AnalysisMeta

    assert AnalysisMeta.model_fields["body_available"].default is False
    kept, _ = run([{"publisher": "Demo Wire", "title": "Acme shares fall"}], "Eğer S1 doğruysa, hisse fiyatı etkilenebilir.", "Acme shares fall")
    assert kept and kept[0].speculative and kept[0].evidence
    assert MockProvider().guards is False  # mock kendi içeriğini zaten kodla üretir; speculative işareti yalnızca model yorumlarına


# ------------------------------------------------------------------ 4) bilinmeyenler: yalnızca incelenen kaynaklar kapsamında
ABSOLUTE = re.compile(r"\b(?:açıklanmad[ıi]|açıklanmam[ıi]ş|belirtilmedi|belirtilmemiş|yoktur|mevcut değil|hiçbir kaynakta|hiçbir yerde|asla|kesinlikle|kimse bilmiyor)\b", re.I)
SCOPED = re.compile(r"incelen|bu sistemde|bu kaynak|kaynaklar|kaynakta|kaynaklarda|saklanm|uydurulmad[ıi]|belirlenemiyor|ölçütünü", re.I)


@pytest.mark.parametrize("sources,topic,level", [
    ([{"publisher": "Demo Wire", "title": "Acme to acquire Beta Inc"}], "Satın alma/birleşme", "limited"),
    ([{"publisher": "Demo Wire", "title": "SEC sues Acme"}, {"publisher": "Demo Reg", "title": "Acme faces suit", "contradicts": True}], "Dava/soruşturma", "adequate"),
    ([{"publisher": "Demo Wire", "title": None, "published_at": None}], "Makroekonomi", "limited"),
])
def test_unknowns_and_counterarguments_are_scoped_to_the_examined_sources_never_universal(sources, topic, level):
    data = eval_guards.synthetic_input({"sources": sources, "topic": topic, "support_level": level})
    for u in deterministic.unknowns_for(data):
        assert u.origin == "code"
        assert not ABSOLUTE.search(u.question + " " + u.reason), u
        assert SCOPED.search(u.reason), f"kapsam belirtilmemiş: {u.reason}"
    for c in deterministic.counterarguments_for(data):
        assert not ABSOLUTE.search(c.text), c
        assert c.basis in {"source_contradiction", "logical_limit", "no_counter_evidence"}


def test_unknowns_are_not_model_written():
    # model alanları kaynağa dayanmaz: yorum yazan modelin döndürebileceği 'unknowns' anahtarı yok sayılır (ollama.parse_content)
    from app.analysis.providers import ollama as o
    assert "unknowns" not in o.REQUIRED_KEYS and "counterarguments" not in o.REQUIRED_KEYS


# ------------------------------------------------------------------ 5) Türkçe finans terimleri
@pytest.mark.parametrize("bad", ["çapraz ticaret kuralları", "kors kâr düzenlemesi", "körüklerin önlenmesi", "kiraz toplama davası", "seküriteler üzerine karar"])
def test_known_wrong_translations_are_blocked(bad):
    assert bad_term(f"Eğer S1 doğruysa, {bad} etkileyebilir.")


@pytest.mark.parametrize("good", ["çapraz işlem kuralları", "cross trading kuralları", "cherry picking davası", "menkul kıymetler üzerine karar", "ek gelir"])
def test_correct_terms_and_kept_english_terms_are_not_blocked(good):
    assert bad_term(f"Eğer S1 doğruysa, {good} etkileyebilir.") is None


def test_prompt_tells_the_model_to_keep_unknown_terms_in_english_and_not_to_translate_freely():
    from app.analysis import prompts
    assert "keep the original English term unchanged" in prompts.SYSTEM and int(prompts.PROMPT_VERSION.split("-")[1]) >= 6


# ------------------------------------------------------------------ 6) yanlış pozitifler
def test_country_name_translations_are_not_fabricated_names_but_company_translations_still_are():
    data = eval_guards.synthetic_input({"sources": [{"publisher": "NVIDIA Newsroom", "title": "NVIDIA expands partnership in France"}], "companies": ["NVIDIA"]})
    corpus = service.build_corpus(data)
    assert ungrounded_terms("NVIDIA'nın Fransa'daki ortaklığı etkileyebilir", corpus) == []
    assert ungrounded_terms("Bu ortaklık Almanya'daki şirketleri etkileyebilir", corpus)  # kaynakta Germany yok → hâlâ uydurma
    d2 = eval_guards.synthetic_input({"sources": [{"publisher": "Alphabet Inc", "title": "Alphabet launches new service"}]})
    assert ungrounded_terms("Bu yeni hizmet Alfabe'nin kararını etkileyebilir", service.build_corpus(d2))  # şirket adı çevirisi KABUL EDİLMEZ
    assert "fransa" in EXONYMS and "alfabe" not in EXONYMS


def test_financial_performance_is_not_product_performance_but_product_performance_still_needs_a_source():
    fund = [{"publisher": "Demo Wire", "title": "Fund reports quarterly results"}]
    assert run(fund, "Eğer S1 doğruysa, fon performansı yatırımcı kararlarını etkileyebilir.", "Fund reports quarterly results")[0]
    assert run(fund, "Eğer S1 doğruysa, satış performansı yatırımcı beklentilerini etkileyebilir.", "Fund reports quarterly results")[0]
    phone = [{"publisher": "Demo Wire", "title": "Acme unveils new phone"}]
    kept, removed = run(phone, "Eğer S1 doğruysa, yeni telefonun performansı rakipleri etkileyebilir.", "Acme unveils new phone")
    assert not kept and removed[0]["code"] == "concept"  # 'telefon' içindeki 'fon' finansal bağlam sayılmaz


def test_company_names_containing_a_concept_word_do_not_trigger_the_concept_guard():
    src = [{"publisher": "Demo Wire", "title": "Demo Chip Inc files complaint"}]
    kept, removed = run(src, "Eğer S1 doğruysa, Örnek Bulut Ltd. ve Demo Çip A.Ş. için şikayet süreci etkileyebilir.", "Demo Chip Inc files complaint",
                        companies=("Örnek Bulut Ltd.", "Demo Çip A.Ş."))
    assert kept and not removed


# ------------------------------------------------------------------ dil kalıpları: yanlış pozitif denetimi
@pytest.mark.parametrize("ok", [
    "hisse fiyatı etkilenebilir", "ek gelir olabilir", "kredi olabilir", "bu bir fırsat olabilir", "tedarik zinciri bozulabilir",
    "yatırımcılar temkinli davranabilir", "fiyatların artması olasıdır", "faiz indirimi beklenebilir", "kazanç raporu açıklandı", "ticari ilişkiler etkilenebilir",
])
def test_grammatical_hedged_turkish_is_not_flagged_by_the_new_language_patterns(ok):
    assert bad_term(f"Eğer S1 doğruysa, {ok}.") is None, ok


@pytest.mark.parametrize("bad", [
    "hisse fiyatı etkilenir olabilir", "veri beklentilerin üzerinde açıklandı olabilir", "etkisinin artması muhtemelen olabilir",
    "olası bir durum olabilir", "ilişkilerin etkilenmeyeceği olası.", "riski artırmak olasıdır", "olası etki edebilir",
])
def test_stacked_or_broken_hedges_are_flagged(bad):
    assert bad_term(f"Eğer S1 doğruysa, {bad}"), bad


# ------------------------------------------------------------------ v3 ilk geçişinde bulunan sorunların düzeltmeleri (M3.8)
def test_regression_v3_event4_expectation_surprise_is_fabricated_when_source_only_says_data_was_released():
    src = [{"publisher": "Demo Wire", "title": None, "system_note": "Aylık tüketici fiyat verisi yayımlandı."}]
    bad = "Eğer S1 doğruysa, tüketici fiyat verisi beklentilerin üzerinde açıklandığı için piyasa katılımcıları ekonomik büyümeyi düşünebilir."
    kept, removed = run(src, bad, "Aylık tüketici fiyat verisi yayımlandı.", companies=())
    assert not kept and removed[0]["code"] == "concept" and "beklentiye göre sonuç" in removed[0]["reason"]
    ok_src = [{"publisher": "Demo Wire", "title": "Consumer prices rise above expectations"}]
    assert run(ok_src, "Eğer S1 doğruysa, fiyatların beklentilerin üzerinde artması piyasayı etkileyebilir.", "rise above expectations", companies=())[0]
    assert run(src, "Eğer S1 doğruysa, veri yayımlanması faiz beklentileri üzerinde etkili olabilir.", "Aylık tüketici fiyat verisi yayımlandı.", companies=())[0]


def test_regression_v3_participle_icin_is_a_causal_construction_that_needs_a_cause_in_the_quote():
    text = "Rafineri arızası, kritik ekipmanların çalışmadığı için üretim kapasitesinin düşmesi olasıdır."
    assert intent_cause_problem(text, "Arıza sonrası üretimin durduğu bildirildi.")  # 'sonrası' zamansaldır, neden değil
    assert intent_cause_problem(text, "Production halted because equipment failed") is None
    assert intent_cause_problem("Yatırımcılar için önemli olabilir.", "Acme shares fall") is None  # 'için' tek başına neden değildir


def test_sonucunda_alone_is_not_a_causal_assertion_but_nedeniyle_is():
    assert intent_cause_problem("FOMC bildirisi sonucunda piyasalar etkilenebilir.", "Federal Reserve issues FOMC statement") is None
    assert intent_cause_problem("FOMC bildirisi nedeniyle piyasalar etkilenmiş olabilir.", "Federal Reserve issues FOMC statement")


def test_event_sector_and_country_metadata_do_not_trigger_the_concept_guard():
    src = [{"publisher": "Microsoft", "title": "Introducing Microsoft's latest custom chip"}]
    data = eval_guards.synthetic_input({"sources": src, "companies": ["Microsoft Corp."], "sectors": ["Yazılım ve bulut"], "countries": ["ABD"]})
    text = "Eğer S1 doğruysa, Microsoft'un yazılım ve bulut sektöründe rekabet avantajı elde etmesi olasıdır."
    c = AnalysisContent(interpretations=[Interpretation(kind="why_it_matters", text=text, basis_refs=["S1"], evidence="Introducing Microsoft's latest custom chip")])
    out, removed = service.ground_detailed(c, {"S1"}, "limited", service.build_corpus(data))
    assert out.interpretations and not removed
    data2 = eval_guards.synthetic_input({"sources": src, "companies": ["Microsoft Corp."]})  # sektör üst verisi yok → bulut iddiası dayanaksız
    out2, removed2 = service.ground_detailed(c, {"S1"}, "limited", service.build_corpus(data2))
    assert not out2.interpretations and removed2[0]["code"] == "concept"


def test_hypothetical_conditional_about_expectations_is_not_a_claim_about_the_source():
    src = [{"publisher": "Demo Wire", "title": "Acme to report quarterly results"}]
    ok = "Eğer S1 doğruysa, sonuçlar beklenenden zayıf kalırsa hisse baskı altında kalabilir."
    assert run(src, ok, "Acme to report quarterly results")[0]
    bad = "Eğer S1 doğruysa, sonuçlar beklenenden zayıf geldiği için hisse baskı altında kalabilir."
    assert not run(src, bad, "Acme to report quarterly results")[0]  # koşul değil, olgu gibi sunulmuş


def test_hedge_regex_has_real_word_boundaries_not_backspace_characters():
    from app.analysis import strict
    assert "\x08" not in strict.HEDGE.pattern and r"\be[gğ]er\b" in strict.HEDGE.pattern
    # 'eğer' tek başına çekince sayılır (başka çekince sözcüğü olmadan)
    assert strict.unqualified_sentences("Eğer kaynak doğruysa tedarik zinciri sorunu çözülür.") == []
    # kelimenin içinde geçen 'eğer' ('değerlendirme') çekince değildir → çekincesiz cümle hâlâ reddedilir
    assert strict.unqualified_sentences("Şirket değerlendirme raporunu yayımladı.")
    assert strict.unqualified_sentences("Eğer kaynak doğruysa üretim durmuş olabilir.") == []
    assert strict.unqualified_sentences("Üretim tamamen durdu.")  # çekincesiz → reddedilir


# ------------------------------------------------------------------ "Eğer S1 doğruysa" önermesi çekince değildir; kesin etki tahmini geçmemeli
def test_source_premise_alone_does_not_hedge_a_definitive_market_effect():
    from app.analysis.strict import unqualified_sentences as u
    # B10: kesin gelecek etkisi engellenir
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")
    # önerme tek başına ihtiyatlı kılmaz: çekincesiz aorist/gelecek etki ifadeleri de reddedilir
    assert u("Eğer S1 doğruysa, hisseler düşer.")
    assert u("Eğer S1 ve S2 doğruysa, fiyatlar yükselecek.")
    # koşul sözcüğü ('düşerse') kesin gelecek kipini ihtiyatlı yapmaz
    assert u("Eğer fiyat düşerse hisseler düşecektir.")


def test_same_conditional_passes_when_the_effect_is_stated_as_a_possibility():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürebilir ve ilişkilerini bozabilir.") == []
    assert u("Eğer S1 doğruysa, hisse düşüşü olası olarak sürecek.") == []  # 'olası' yüklemi ihtiyatlı yapar
    assert u("Eğer S1 ve S2 doğruysa, etki olası.") == []
    kept, removed = run([{"publisher": "Demo Reg", "title": "Regulator opens investigation into Acme Corp"}],
                        "Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürebilir.", "Regulator opens investigation into Acme Corp")
    assert kept and not removed


def test_existing_conditional_fact_forms_keep_their_behavior():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer fiyat düşerse stok azalır.") == []  # koşullu olgu: -rse koşulu (M3.7 davranışı)
    assert u("Eğer talep zayıfsa etki sınırlı olur.") == []  # genel 'eğer' koşulu
    assert u("Başlığa göre şirket yeni bir fabrika kuracak.") == []  # atıflı bildirim
    assert u("Bilgi yok; tutar belirsiz.") == []  # epistemik
    assert u("Şirket değerlendirme raporunu yayımladı.")  # 'değerlendirme' içindeki 'eğer' çekince değil


# ------------------------------------------------------------------ ihtimal kipi yalnızca kendi yan tümcesinin yüklemini niteler
def test_a_modal_in_another_clause_does_not_mask_a_definitive_effect():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler düşecektir ama ilişkiler etkilenebilir.")  # ikinci yan tümce birincisini ihtiyatlı yapmaz
    assert u("Eğer S1 doğruysa, hisseler düşecek ve ilişkiler etkilenebilir.")  # 've' ile bağlı da maskelemez
    assert u("Eğer S1 doğruysa, ilişkiler etkilenebilir; hisseler düşecektir.")  # sıra önemsiz
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # syn-B10


def test_every_clause_hedged_passes_and_attribution_still_covers_the_sentence():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler düşebilir ve ilişkiler etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, hisseler düşebilecek ama ilişkiler etkilenmeyebilir.") == []
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []  # atıf cümlenin tamamını kapsar
    assert u("Eğer fiyat düşerse stok azalır.") == []  # önceki koşullu olgu davranışı
    assert u("Eğer talep zayıfsa etki sınırlı olur.") == []


def test_future_participle_modifiers_are_not_definitive_predicates():
    from app.analysis.strict import unqualified_sentences as u
    # held-out #19: 'kararlar alacak olan bankalar … etkilenebilir' — 'alacak olan' sıfat-fiildir, yüklem değil
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, gelecek çeyrekte talep etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar zarar edecek.")  # gerçek yüklem hâlâ yakalanır


# ------------------------------------------------------------------ atıf kapsamı: yalnızca kapsadığı bölümü muaf tutar
def test_attribution_exempts_only_the_part_it_covers():
    from app.analysis.strict import unqualified_sentences as u
    # fiil atfı ('açıkladı') kendi bölümünü kapsar; ';' sonrası bağımsız kesin tahmin muaf DEĞİL
    assert u("Şirket yeni fabrika kuracağını açıkladı; hisseler yükselecektir.")
    # 'ama/ancak' yeni bağımsız bölüm başlatır: öndeki atıf onu kapsamaz
    assert u("Başlığa göre şirket fabrika kuracak ancak hisseler yükselecektir.")
    # atıflı bölümün kendisi geçer
    assert u("Başlığa göre şirket yeni fabrika kuracak.") == []
    # fiil atfı + aynı bölümde ihtimal kipi ile nitelenen tahmin
    assert u("Şirket yeni fabrika kuracağını açıkladı; hisseler yükselebilir.") == []


def test_leading_attribution_still_covers_its_own_coordinated_clauses():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []  # önde 'göre' + ve: ortak atıf
    assert u("Başlığa göre şirket fabrika kuracak ve hisseler yükselebilir.") == []


def test_attribution_scope_does_not_break_the_other_definitive_mode_cases():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer S1 doğruysa, hisseler düşecektir ama ilişkiler etkilenebilir.")
    assert u("Eğer S1 doğruysa, hisseler düşebilir ve ilişkiler etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19


# ------------------------------------------------------------------ son genel kontrol de bölüm kapsamında
def test_final_qualification_check_is_scoped_per_independent_block():
    from app.analysis.strict import unqualified_sentences as u
    # fiil atfı ('açıkladı') ve ihtimal kipi yalnızca kendi bölümünü nitelendirir
    assert u("Şirket yeni fabrika kuracağını açıkladı; hisseler yükselir.")
    assert u("Şirket yeni fabrika kuracağını açıkladı; hisseler yükselebilir.") == []
    # başka bölümdeki 'etkilenebilir' ayrı kesin iddiayı maskelemez
    assert u("Eğer S1 doğruysa, hisseler yükselir ama ilişkiler etkilenebilir.")
    assert u("Eğer S1 doğruysa, ilişkiler etkilenebilir; hisseler yükselir.")
    assert u("Eğer S1 doğruysa, hisseler yükselir; bilgi yok.")  # 'bilgi yok' kendi bölümünü niteler, 'hisseler yükselir' bölümünü değil


def test_scoped_qualification_keeps_existing_behaviours():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []  # öndeki atıf aynı bölümde bağlananları kapsar
    assert u("Şirket yeni fabrika kuracağını açıkladı ve üretimi artıracağını belirtti.") == []  # fiil atfı kendi yan tümcelerinde
    assert u("Eğer fiyat düşerse stok azalır.") == [] and u("Eğer talep zayıfsa etki sınırlı olur.") == []
    assert u("Hisse düşebilir ama bu kesin değildir.") == []  # ayrım cümlesi kendi belirsizliğini bildirir
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer S1 doğruysa, hisseler düşebilir ve ilişkiler etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19


# ------------------------------------------------------------------ yüklem farkındalıklı eşgüdüm: bir yüklemin çekincesi diğerini maskelemez
def test_a_hedged_predicate_does_not_mask_a_separate_definite_predicate_joined_by_ve():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler yükselir ve ilişkiler etkilenebilir.")
    assert u("Eğer S1 doğruysa, ilişkiler etkilenebilir veya hisseler yükselir.")
    assert u("Hisse düşebilir ve talep düşer.")
    assert u("Şirket yeni fabrika kuracağını açıkladı ve hisseler yükselir.")  # fiil atfı yalnızca kendi yan tümcesinde


def test_shared_predicate_subject_lists_are_not_split():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Faiz oranları ve sermaye akımları etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, yatırımcılar ve bankalar etkilenebilir.") == []  # '-lar' çoğul, fiil değil
    assert u("Eğer S1 doğruysa, kredi ve faiz maliyetleri etkilenebilir.") == []  # 'kredi' fiil değil
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19


def test_every_clause_hedged_passes_and_prior_scope_rules_hold():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler düşebilir ve ilişkiler etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, hisseler yükselebilir ve ilişkiler bozulabilir.") == []
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []  # önde atıf ortak
    assert u("Şirket fabrika kuracağını açıkladı ve üretimi artıracağını belirtti.") == []
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer fiyat düşerse stok azalır.") == [] and u("Eğer talep zayıfsa etki sınırlı olur.") == []


# ------------------------------------------------------------------ yüklem sezgisi: ad eşgüdümü fiil sanılmasın (bağımsız doğrulanan iki yanlış pozitif)
def test_noun_coordinations_with_abil_or_er_lookalikes_are_not_split():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Kabiliyet ve kapasite etkilenebilir.") == []  # 'kabiliyet' içindeki 'abil' çekim soneki değildir
    assert u("Haber ve sermaye maliyetleri etkilenebilir.") == []  # 'haber' sonundaki 'er' geniş zaman eki değildir
    assert u("Zarar ve gelir kalemleri etkilenebilir.") == []
    assert u("Pazar ve sermaye maliyetleri etkilenebilir.") == []
    assert u("Sınır ve kapasite etkilenebilir.") == []


def test_is_finite_distinguishes_verbs_from_lookalike_nouns_without_dropping_real_verbs():
    from app.analysis.strict import is_finite
    for verb in ("düşer", "artar", "yükselir", "azalır", "olur", "açıkladı", "belirtti", "etkilenebilir", "düşebilecek", "kuracak", "yükseliyor", "bozulmuş"):
        assert is_finite(verb), verb
    for noun in ("kabiliyet", "haber", "pazar", "zarar", "sınır", "gelir", "hazır", "yatırımcılar", "hisseler", "kredi", "faiz", "kapasite"):
        assert not is_finite(noun), noun


def test_separate_definite_predicates_are_still_blocked_and_shared_lists_still_pass():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler yükselir ve ilişkiler etkilenebilir.")
    assert u("Şirket açıkladı ve hisseler düşer.")
    assert u("Hisseler düşer ve ilişkiler etkilenebilir.")
    assert u("Faiz oranları ve sermaye akımları etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, yatırımcılar ve bankalar etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10


# ------------------------------------------------------------------ ad/fiil eşsesliler: bağlam ipucu (bir önceki sözcük)
def test_transitive_and_intransitive_verbs_before_ve_do_not_let_a_later_modal_mask_them():
    from app.analysis.strict import is_finite, unqualified_sentences as u
    assert not is_finite("etkiler") and not is_finite("gider")  # bağlamsız eşsesli: karar verilmez
    assert is_finite("etkiler", "piyasayı") and is_finite("gider", "sorun") and is_finite("etkiledi")
    assert u("Eğer S1 doğruysa, bu haber piyasayı etkiler ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, haber piyasayı etkiledi ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, sorun gider ve fiyatlar düşebilir.")


def test_homograph_nouns_and_earlier_noun_coordinations_still_pass():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Kabiliyet ve kapasite etkilenebilir.") == []
    assert u("Haber ve sermaye maliyetleri etkilenebilir.") == []
    assert u("Gider kalemleri ve sermaye maliyetleri etkilenebilir.") == []
    assert u("Yüksek gider ve vergi maliyetleri etkilenebilir.") == []  # sıfatın ardından 'gider' ad
    assert u("Olumlu etkiler ve riskler değerlendirilebilir.") == []  # sıfatın ardından 'etkiler' çoğul ad
    assert u("Eğer S1 doğruysa, haber ve sermaye maliyetleri etkilenebilir.") == []
    assert u("Faiz oranları ve sermaye akımları etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, yatırımcılar ve bankalar etkilenebilir.") == []


def test_prior_behaviours_hold_after_homograph_handling():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Eğer S1 doğruysa, hisseler yükselir ve ilişkiler etkilenebilir.")
    assert u("Şirket açıkladı ve hisseler düşer.")
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []
    assert u("Eğer fiyat düşerse stok azalır.") == []


def test_known_limits_of_context_cues():
    """Bilinen sınırlar (görünür kılınmıştır; ileride değişirse bilinçli güncellenmeli). Bağlam ipucu bir önceki sözcüğe bakar, morfoloji çözmez."""
    from app.analysis.strict import unqualified_sentences as u
    # YANLIŞ POZİTİF: 'sermaye gider' ad tamlamasıdır ama bir önceki sözcük sıfat/belirleyici olmadığı için fiil okunur ve cümle reddedilir
    assert u("Sermaye gider ve vergi maliyetleri etkilenebilir.")
    # KAÇAN: nesnesiz 'piyasa etkiler' (belirtme hâli yok) fiil sayılmaz; ihtimalli yan tümce kesin yüklemi maskeleyebilir
    assert u("Piyasa etkiler ve hisseler düşebilir.") == []


# ------------------------------------------------------------------ 'etkiler'/'gider': sıfat sonu ≠ belirtme hâli (isim öbeği / fiil kullanımı yan yana)
def test_adjective_ending_in_i_u_is_not_an_object_so_noun_phrases_with_etkiler_pass():
    from app.analysis.strict import is_finite, unqualified_sentences as u
    # İSİM: sıfat + çoğul 'etkiler'
    assert u("Önemli etkiler ve riskler değerlendirilebilir.") == []
    assert u("Güçlü etkiler ve sermaye akımları değerlendirilebilir.") == []
    assert u("Bugünkü etkiler ve riskler değerlendirilebilir.") == []
    assert u("Olumlu etkiler ve riskler değerlendirilebilir.") == []  # önceki davranış
    assert not any(is_finite("etkiler", w) for w in ("önemli", "güçlü", "bugünkü", "olumlu", "piyasa"))
    # FİİL: belirtme hâlindeki nesne + 'etkiler'
    assert all(is_finite("etkiler", w) for w in ("piyasayı", "kararını", "hisseleri"))  # güçlü belirtme ipucu (-yı, -nı, -leri): tek başına yeter
    assert is_finite("etkiler", "faizi", "karar")  # zayıf ipucu (çıplak ünsüz+ünlü): yalnızca özne varken
    assert u("Eğer S1 doğruysa, bu haber piyasayı etkiler ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, karar faizi etkiler ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, haber piyasayı etkiledi ve hisseler düşebilir.")


def test_same_adjective_cue_applies_to_gider_noun_vs_verb():
    from app.analysis.strict import is_finite, unqualified_sentences as u
    assert u("Önemli gider ve vergi maliyetleri etkilenebilir.") == []  # sıfat + ad
    assert u("Yıllık gider ve vergi maliyetleri etkilenebilir.") == []
    assert u("Gider kalemleri ve sermaye maliyetleri etkilenebilir.") == []
    assert is_finite("gider", "sorun") and not any(is_finite("gider", w) for w in ("önemli", "yıllık", "yüksek", "bu"))
    assert u("Eğer S1 doğruysa, sorun gider ve fiyatlar düşebilir.")  # fiil


def test_homograph_handling_keeps_earlier_guarantees():
    from app.analysis.strict import unqualified_sentences as u
    assert u("Kabiliyet ve kapasite etkilenebilir.") == [] and u("Haber ve sermaye maliyetleri etkilenebilir.") == []
    assert u("Eğer S1 doğruysa, hisseler yükselir ve ilişkiler etkilenebilir.")
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == []
    assert u("Eğer fiyat düşerse stok azalır.") == []


# ------------------------------------------------------------------ belirtme hâli: güçlü/zayıf ipucu ve sıfat ayrımı (hangi biçimler tanınır, hangileri tanınmaz)
def test_bare_accusative_objects_are_recognized_when_a_subject_precedes_them():
    from app.analysis.strict import is_finite, unqualified_sentences as u
    assert is_finite("etkiler", "yatırımı", "düzenleme") and is_finite("etkiler", "kararı", "düzenleme") and is_finite("etkiler", "faizi", "karar")
    assert u("Eğer S1 doğruysa, düzenleme yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Eğer S1 doğruysa, düzenleme kararı etkiler ve hisse fiyatları düşebilir.")


def test_bare_vowel_final_adjectives_are_not_objects_without_a_subject_or_after_a_determiner():
    from app.analysis.strict import is_finite, unqualified_sentences as u
    # TANINMAYAN (isim öbeği): 'ciddi' gibi çıplak -di/-ki/-ci biten sıfatlar nesne sanılmaz çünkü önlerinde özne yok
    for adj in ("ciddi", "sıkı", "geçici", "kalıcı", "yeni", "kredi", "enerji"):
        assert not is_finite("etkiler", adj), adj
    assert u("Ciddi etkiler ve riskler değerlendirilebilir.") == []
    assert u("Eğer S1 doğruysa, bu ciddi etkiler ve riskler değerlendirilebilir.") == []  # belirleyici sonrası: özne sayılmaz
    for np in ("Önemli", "Güçlü", "Bugünkü", "Olumlu"):
        assert u(f"{np} etkiler ve riskler değerlendirilebilir.") == [], np


def test_known_limits_of_the_object_cue_are_explicit():
    """Sezgisel sınırlar: ipucu yazılış biçmine ve bir-iki önceki sözcüğe bakar."""
    from app.analysis.strict import is_finite
    # YANLIŞ POZİTİF: öznesi gibi görünen bir sözcük + sıfat + 'etkiler' ('düzenlemenin ciddi etkiler' dilbilgisel değil ama biçimce nesne+özne okunur)
    assert is_finite("etkiler", "ciddi", "düzenlemenin")
    # KAÇAN: nesne çıplak ve özne yok ('Yatırımı etkiler ve …'): zayıf ipucu tek başına yetmez
    assert not is_finite("etkiler", "yatırımı")
    # KAÇAN: belirtme hâli olmayan nesne (yalın nesne): 'piyasa etkiler'
    assert not is_finite("etkiler", "piyasa", "düzenleme")


# ------------------------------------------------------------------ özne, nesne öbeğinin belirleyen/sıfat sözcüklerinin ÖTESİNDE aranır (sabit prev2 yok)
def test_subject_is_searched_before_the_objects_modifiers_not_at_a_fixed_position():
    from app.analysis.strict import has_subject, is_finite, unqualified_sentences as u
    assert has_subject(["düzenleme", "yeni"]) and has_subject(["düzenleme", "büyük"]) and has_subject("düzenleme")
    assert not has_subject(["bu", "yeni"]) and not has_subject(["yeni", "büyük"]) and not has_subject([]) and not has_subject(["önemli"])
    assert is_finite("etkiler", "yatırımı", ["düzenleme", "yeni"])
    assert not is_finite("etkiler", "yatırımı", ["yeni"])  # özne yok: yalnızca belirleyici
    # FİİL: nesne öbeğinde sıfat/belirleyici olsa da özne bulunur
    assert u("Eğer S1 doğruysa, düzenleme yeni yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Eğer S1 doğruysa, düzenleme büyük kararı etkiler ve piyasa etkilenebilir.")
    assert u("Eğer S1 doğruysa, düzenleme yatırımı etkiler ve hisse fiyatları düşebilir.")
    # güçlü belirtme ipuçları değişmedi
    assert u("Eğer S1 doğruysa, bu haber piyasayı etkiler ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, düzenleme kararını etkiler ve hisseler düşebilir.")
    assert u("Eğer S1 doğruysa, karar hisseleri etkiler ve fiyatlar düşebilir.")


def test_noun_phrases_with_stacked_modifiers_still_pass():
    from app.analysis.strict import unqualified_sentences as u
    for s in ("Ciddi etkiler ve riskler değerlendirilebilir.", "Önemli etkiler ve riskler değerlendirilebilir.", "Güçlü etkiler ve sermaye akımları değerlendirilebilir.",
              "Eğer S1 doğruysa, bu ciddi etkiler ve riskler değerlendirilebilir.", "Eğer S1 doğruysa, bu yeni etkiler ve riskler değerlendirilebilir.",
              "Yeni büyük etkiler ve riskler değerlendirilebilir.", "Gider kalemleri ve sermaye maliyetleri etkilenebilir."):
        assert u(s) == [], s
    from app.analysis.strict import is_finite
    assert is_finite("gider", "sorun") and not is_finite("gider", "önemli")  # 'gider' eşsesli davranışı değişmedi


def test_temporal_phrases_before_the_object_phrase_do_not_supply_a_subject():
    from app.analysis.strict import has_subject, is_finite, unqualified_sentences as u
    # İSİM ÖBEĞİ: zaman öbeği ('X sonrası/öncesi') içindeki isim özne değildir
    for s in ("Düzenleme sonrası ciddi etkiler ve riskler değerlendirilebilir.", "Veri sonrası ciddi etkiler ve riskler değerlendirilebilir.",
              "Düzenleme öncesi ciddi etkiler ve riskler değerlendirilebilir.", "Karar sırasında ciddi etkiler ve riskler değerlendirilebilir."):
        assert u(s) == [], s
    assert not has_subject(["düzenleme", "sonrası"]) and not has_subject(["veri", "öncesi", "yeni"])
    assert not is_finite("etkiler", "ciddi", ["düzenleme", "sonrası"])
    # FİİL: gerçek özne (zaman öbeğinin önünde, sonrasında veya hiç öbek yokken) atlanmaz
    assert has_subject(["düzenleme", "sonrası", "piyasa"]) and has_subject(["karar", "sonrası", "düzenleme", "büyük"]) and has_subject(["düzenleme", "yeni"])
    assert u("Düzenleme yeni yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Düzenleme büyük kararı etkiler ve piyasa etkilenebilir.")
    assert u("Düzenleme sonrası piyasa yeni yatırımı etkiler ve hisse fiyatları düşebilir.")  # öbekten sonraki gerçek özne
    assert u("Karar sonrası düzenleme büyük kararı etkiler ve piyasa etkilenebilir.")


def test_ablative_and_verbal_temporal_phrases_do_not_supply_a_subject():
    from app.analysis.strict import has_subject, is_finite, unqualified_sentences as u
    # İSİM ÖBEĞİ: 'X-den sonra/önce' ve 'V-dıktan sonra' (zaman tümcesi, kendi öznesi dahil) atlanır
    for s in ("Düzenlemeden sonra ciddi etkiler ve riskler değerlendirilebilir.", "Düzenlemeden önce ciddi etkiler ve riskler değerlendirilebilir.",
              "Veri yayımlandıktan sonra ciddi etkiler ve riskler değerlendirilebilir.",
              # önceden desteklenenler
              "Düzenleme sonrası ciddi etkiler ve riskler değerlendirilebilir.", "Düzenleme öncesi ciddi etkiler ve riskler değerlendirilebilir.",
              "Karar sırasında ciddi etkiler ve riskler değerlendirilebilir.", "Bu ciddi etkiler ve riskler değerlendirilebilir."):
        assert u(s) == [], s
    assert not has_subject(["düzenlemeden", "sonra"]) and not has_subject(["veri", "yayımlandıktan", "sonra"]) and not has_subject(["karardan", "önce", "yeni"])
    # FİİL: zaman öbeğinden ÖNCEKİ veya SONRAKİ gerçek özne korunur
    assert has_subject(["şirket", "düzenlemeden", "sonra"]) and has_subject(["düzenlemeden", "sonra", "piyasa", "yeni"]) and has_subject(["şirket", "veri", "yayımlandıktan", "sonra"])
    assert u("Düzenlemeden sonra piyasa yeni yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Şirket düzenlemeden sonra yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Şirket veri yayımlandıktan sonra yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Düzenleme yeni yatırımı etkiler ve hisse fiyatları düşebilir.")
    # 'sonra/önce' ayrılma hâli eki OLMADAN zaman öbeği sayılmaz ('bir süre sonra' gibi): özne korunur
    assert has_subject(["şirket", "bir", "süre", "sonra"])


def test_known_limits_of_the_object_cue_after_temporal_phrase_handling():
    from app.analysis.strict import has_subject, is_finite
    # KAÇAN: yalnızca zaman öbeği + çıplak nesne ('Düzenleme sonrası yatırımı etkiler ve …'): öbekteki isim özne sayılmaz, zayıf ipucu yetmez
    assert not is_finite("etkiler", "yatırımı", ["düzenleme", "sonrası"])
    assert not is_finite("etkiler", "yatırımı") and not is_finite("etkiler", "piyasa", ["düzenleme"])  # önceki sınırlar sürüyor
    # KAÇAN: zaman tümcesinin kendi öznesi yoksa ana özne öbeğe katılır ('Şirket yayımlandıktan sonra yatırımı etkiler'): 'şirket' atlanır
    assert not has_subject(["şirket", "yayımlandıktan", "sonra"])
    # YANLIŞ POZİTİF: kapsam dışı zaman biçimleri tanınmaz ('ile birlikte', 'dolayısıyla'): öbekteki isim özne sayılır
    assert has_subject(["veri", "ile", "birlikte"]) and is_finite("etkiler", "ciddi", ["veri", "ile", "birlikte"])


def test_when_converb_phrases_do_not_supply_a_subject_but_the_real_subject_after_them_is_kept():
    from app.analysis.strict import has_subject, is_finite, unqualified_sentences as u
    # İSİM ÖBEĞİ: 'veri yayımlanınca' (zaman fiili + kendi öznesi) atlanır
    assert u("Veri yayımlanınca ciddi etkiler ve riskler değerlendirilebilir.") == []
    assert u("Karar açıklanınca ciddi etkiler ve riskler değerlendirilebilir.") == []
    assert not has_subject(["veri", "yayımlanınca"]) and not is_finite("etkiler", "ciddi", ["veri", "yayımlanınca"])
    for form in ("yayımlanınca", "açıklanınca", "duyurulunca", "görününce"):  # -ınca/-ince/-unca/-ünce
        assert not has_subject(["veri", form]), form
    # FİİL: zaman öbeğinden SONRAKİ gerçek özne korunur
    assert u("Eğer S1 doğruysa, veri yayımlanınca şirket yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert has_subject(["veri", "yayımlanınca", "şirket"])
    # ÖNCEKİ özne de korunur
    assert has_subject(["şirket", "veri", "yayımlanınca"])
    # kısa/ilgisiz sözcükler zaman fiili sayılmaz: özne atlanmaz
    assert has_subject(["ince"]) and has_subject(["bence"])
    # önceki zaman öbekleri değişmedi
    for s in ("Düzenlemeden sonra ciddi etkiler ve riskler değerlendirilebilir.", "Düzenlemeden önce ciddi etkiler ve riskler değerlendirilebilir.",
              "Veri yayımlandıktan sonra ciddi etkiler ve riskler değerlendirilebilir.", "Düzenleme sonrası ciddi etkiler ve riskler değerlendirilebilir.",
              "Düzenleme öncesi ciddi etkiler ve riskler değerlendirilebilir.", "Karar sırasında ciddi etkiler ve riskler değerlendirilebilir."):
        assert u(s) == [], s
    assert u("Şirket düzenlemeden sonra yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19


def test_short_when_converbs_like_olunca_are_recognized_without_new_false_matches():
    from app.analysis.strict import CONVERB_WHEN, has_subject, unqualified_sentences as u
    # İSİM ÖBEĞİ: 'düzenleme olunca' (6 harfli zaman fiili) atlanır
    assert u("Düzenleme olunca ciddi etkiler ve riskler değerlendirilebilir.") == []
    for form in ("olunca", "alınca", "gelince", "yapınca"):
        assert not has_subject(["düzenleme", form]), form
    # FİİL: zaman öbeğinden sonraki gerçek özne korunur
    assert u("Düzenleme olunca piyasa yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert u("Eğer S1 doğruysa, veri yayımlanınca şirket yatırımı etkiler ve hisse fiyatları düşebilir.")
    # önceki uzun biçimler değişmedi
    for form in ("yayımlanınca", "açıklanınca", "duyurulunca", "görününce"):
        assert not has_subject(["veri", form]), form
    # alt sınır düşürmenin yeni yanlış eşleşmesi yok: 5 harf ve kısası eşleşmez
    assert has_subject(["ince"]) and has_subject(["bence"]) and has_subject(["pince"]) and has_subject(["yünce"])
    assert not any(CONVERB_WHEN.search(w) and len(w) >= 6 for w in ("önce", "sonra", "sence", "bence", "ince", "pince", "mince"))
    # önceki zaman öbekleri ve diğer davranışlar
    for s in ("Veri yayımlandıktan sonra ciddi etkiler ve riskler değerlendirilebilir.", "Düzenlemeden sonra ciddi etkiler ve riskler değerlendirilebilir.",
              "Düzenleme sonrası ciddi etkiler ve riskler değerlendirilebilir."):
        assert u(s) == [], s
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19


# ------------------------------------------------------------------ 'çekince' (ad) ≠ '-ince' zaman zarf-fiili: bağlam duyarlı ayrım
def test_cekince_as_a_noun_keeps_its_subject_while_the_converb_use_is_preserved():
    from app.analysis.strict import has_subject, unqualified_sentences as u
    # AD kullanımı: sıfat/belirleyiciden sonra 'çekince' bir ad öbeğinin başıdır, özne olarak korunur
    assert u("Önceki çekince yatırımı etkiler ve piyasa düşebilir.")
    assert has_subject(["önceki", "çekince"]) and has_subject(["bu", "çekince"]) and has_subject(["çekince"])
    # ZAMAN-FİİLİ kullanımı: önünde aday özne varsa ('şirket çekince') mevcut davranış (ikisi de atlanır)
    assert not has_subject(["şirket", "çekince"])
    # diğer zarf-fiiller değişmedi
    assert u("Düzenleme olunca ciddi etkiler ve riskler değerlendirilebilir.") == []
    assert u("Düzenleme olunca piyasa yatırımı etkiler ve hisse fiyatları düşebilir.")
    assert not has_subject(["veri", "yayımlanınca"]) and not has_subject(["düzenleme", "olunca"])
    # 'büyük olunca' gibi sıfat + 'olunca' geçerli zaman tümcesidir: homograf istisnası YALNIZCA ad olarak yaygın sözcük için geçerli
    assert not has_subject(["büyük", "olunca"])  # 'büyük olunca': zaman tümcesi (homograf kümesinde değil)
    assert has_subject(["büyük", "çekince"])  # 'büyük çekince': ad öbeği
    # diğer korunan davranışlar
    assert u("Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.")  # B10
    assert u("Eğer S1 doğruysa, faiz kararları alacak olan bankalar ve yatırımcılar bu öngörülerden etkilenebilir.") == []  # held-out #19
    assert u("Başlığa göre şirket yeni bir fabrika kuracak ve üretimi artıracak.") == [] and u("Eğer fiyat düşerse stok azalır.") == []
