"""M3.7 düzeltmeleri için AYRI regresyon testleri (P0–P3). Tamamı MOCK / sahte HTTP; gerçek model YOK.
Her test, M3.6 değerlendirmesinde GÖZLENEN bir hatayı (veya istenen davranışı) sabitler."""
import json
import socket

import httpx
import pytest

from app.analysis import deterministic, service
from app.analysis.concepts import ungrounded_concepts
from app.analysis.glossary import bad_term, english_leak, glossary_for_text
from app.analysis.mock import MockProvider
from app.analysis.prompts import build_user_message
from app.analysis.provider import AnalysisInput
from app.analysis.providers.ollama import OllamaProvider
from app.analysis.schema import SourceRef
from app.analysis.strict import evidence_ref, intent_cause_problem, sentences, unqualified_sentences

T13 = "SEC Seeks Final Judgment Against Former Western Asset Co-CIO Ken Leech in Cherry Picking Case"
EV13 = "Final Judgment Against Former Western Asset Co-CIO"


@pytest.fixture(autouse=True)
def loopback_only(monkeypatch):
    real = socket.socket.connect

    def guard(self, address, *a, **k):
        if not (isinstance(address, tuple) and str(address[0]) in {"127.0.0.1", "::1"}):
            raise AssertionError(f"dış ağ erişimi denendi: {address!r}")
        return real(self, address, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guard)


def src(ref="S1", title=T13, publisher="U.S. Securities and Exchange Commission (SEC)", stype="regulator", contradicts=False, published="2026-10-06T20:30:24"):
    return SourceRef(ref=ref, source_id=int(ref[1:]), url=f"https://x.example/{ref}", publisher=publisher, source_type=stype, title=title,
                     published_at=published, contradicts=contradicts)


def data(*sources, title=T13, topic="Dava ve düzenleyici gelişme", level="limited", event_type="legal_regulatory", notes=None, claims=None):
    return AnalysisInput(event_id=1, title=title, event_type=event_type, topic_label=topic, companies=(), sectors=(), countries=("ABD",),
                         event_date="2026-10-06T20:30:24", verification_status="single_source", support_level=level,
                         sources=tuple(sources or (src(),)), source_notes=notes or {}, publisher_claims=claims or {})


def run(model_json, d=None):
    d = d or data()
    out = OllamaProvider(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"message": {"content": json.dumps(model_json)}, "done_reason": "stop"}))).analyze(d)
    return service.ground_detailed(out, {s.ref for s in d.sources}, d.support_level, service.build_corpus(d))


def I(text, evidence=EV13, kind="why_it_matters", refs=("S1",)):
    return {"kind": kind, "text": text, "refs": list(refs), "evidence": evidence}


def visible_text(final):
    """Kullanıcıya olgu/yorum/argüman/izleme olarak gösterilen metinler (koruma kayıtları HARİÇ)."""
    parts = [f.text for f in final.facts] + [c.text for c in final.source_claims] + [i.text for i in final.interpretations]
    parts += [c.text for c in final.counterarguments] + list(final.watch_items)
    parts += [f"{u.question} {u.reason}" for u in final.unknowns if u.origin != "guard"]
    return " ".join(parts)


# =============================================================== P0 — kaynaksız / yüksek riskli iddiaları engelle
def test_p0_regression_m36_event13_fabricated_arrest_is_never_shown():
    """M3.6 SEC #13: 'Ken Leech'in neden tutuklandığı' başlıkta YOK. Hiçbir görünür katmanda geçmemeli; çıkarılan ifade açıkça kayıtlı olmalı."""
    model = {"interpretations": [I("Eğer S1 doğruysa, Ken Leech'in neden tutuklandığı ve hangi ihlallerin olduğu belirsiz olabilir."),
                                 I("Ken Leech tutuklanmış olabilir.", EV13, "affected"),
                                 I("Eğer S1 doğruysa, SEC'nin nihai karar talebi sürecin son aşamasını etkileyebilir.")],
             "watch_items": ["Ken Leech'in tutuklanma gerekçesi", "Nihai kararın zamanlaması"],
             "unknowns": [{"question": "Ken Leech'in bu davada neden tutuklandığı belirtilmemiştir.", "reason": "uydurma"}]}
    final, removed = run(model)
    assert "tutuk" not in visible_text(final).casefold()
    assert [i.text for i in final.interpretations] == ["Eğer S1 doğruysa, SEC'nin nihai karar talebi sürecin son aşamasını etkileyebilir."]
    assert final.watch_items == ["Nihai kararın zamanlaması"]
    assert {r["code"] for r in removed} == {"concept"} and len(removed) == 3  # 2 yorum + 1 izleme maddesi, hepsi 'kavram dayanağı yok'
    shown = [u for u in final.unknowns if u.origin == "guard"]
    assert shown and all("Kaynakta dayanağı olmayan kavram" in u.question or "izleme maddesi" in u.question for u in shown)


@pytest.mark.parametrize("claim,title_has_basis", [
    ("Eğer S1 doğruysa, şirket suçlanabilir.", False), ("Eğer S1 doğruysa, yönetici dolandırıcılıkla itham edilebilir.", False),
    ("Eğer S1 doğruysa, davada gözaltı kararı çıkabilir.", False), ("Eğer S1 doğruysa, şirket iflas edebilir.", False),
    ("Eğer S1 doğruysa, yönetici istifa edebilir.", False), ("Eğer S1 doğruysa, bir siber saldırı yaşanmış olabilir.", False),
    ("Eğer S1 doğruysa, çalışanlar işten çıkarılabilir.", False), ("Eğer S1 doğruysa, bir soruşturma açılmış olabilir.", False),
])
def test_p0_high_risk_acts_without_basis_in_the_source_are_removed(claim, title_has_basis):
    final, removed = run({"interpretations": [I(claim, "Final Judgment Against Former")], "watch_items": []}, data(src(title="SEC Seeks Final Judgment Against Former Co-CIO"), title="SEC Seeks Final Judgment Against Former Co-CIO"))
    assert final.interpretations == [] and removed and removed[0]["code"] == "concept"


def test_p0_the_same_acts_are_allowed_when_the_source_title_itself_states_them():
    d = data(src(title="SEC Charges Former Co-CIO with Fraud After Investigation"), title="SEC Charges Former Co-CIO with Fraud")
    model = {"interpretations": [I("Eğer S1 doğruysa, yöneticinin suçlamalarla ve dolandırıcılık iddiasıyla karşılaşma olasılığı artabilir.", "SEC Charges Former Co-CIO with Fraud", "affected"),
                                 I("Eğer S1 doğruysa, bir soruşturmanın ardından açılan işlem piyasa güvenini etkileyebilir.", "After Investigation", "mechanism")],
             "watch_items": []}
    final, removed = run(model, d)
    assert len(final.interpretations) == 2 and removed == []


def test_p0_an_unsupported_claim_is_not_let_through_just_because_it_contains_no_name_or_number():
    """Önceki koruma yalnızca sayı/özel isim arıyordu: sade cümle ('fabrika kapatabilir') geçiyordu. Artık alıntı doğrulaması şart."""
    d = data(src(title="Acme unveils new chip", publisher="Acme Newsroom", stype="company_pr"), title="Acme unveils new chip")
    final, removed = run({"interpretations": [I("Eğer S1 doğruysa, şirket bir fabrikayı kapatabilir.", "plans to close a factory"),
                                              I("Eğer S1 doğruysa, yeni çip piyasadaki beklentileri etkileyebilir.", "unveils new chip")], "watch_items": []}, d)
    assert [i.text for i in final.interpretations] == ["Eğer S1 doğruysa, yeni çip piyasadaki beklentileri etkileyebilir."]
    assert removed[0]["code"] == "evidence"
    assert any(u.origin == "guard" and u.question.startswith("Dayanak bulunamadı") for u in final.unknowns)  # açıkça 'dayanak bulunamadı'


def test_p0_missing_or_wrong_source_evidence_is_rejected_each_with_explicit_no_basis_record():
    d = data(src("S1", "Acme unveils new chip", "Acme"), src("S2", "Beta announces quarterly results", "Beta"), title="Acme and Beta")
    cases = [I("Eğer S1 doğruysa, çip etkileyebilir.", ""),  # alıntı yok
             I("Eğer S1 doğruysa, çip etkileyebilir.", "quarterly results"),  # alıntı S2'de, S1 gösterilmiş
             I("Eğer S1 doğruysa, çip etkileyebilir.", "unveils"),  # tek sözcük
             I("Eğer S1 doğruysa, çip etkileyebilir.", "Acme unveils new chips and more")]  # kelimesi kelimesine değil
    final, removed = run({"interpretations": cases, "watch_items": []}, d)
    assert final.interpretations == [] and len(removed) == 4 and {r["code"] for r in removed} == {"evidence"}
    assert sum(1 for u in final.unknowns if u.origin == "guard" and u.question.startswith("Dayanak bulunamadı")) == 4


def test_p0_evidence_matching_rules():
    rt = {"S1": "sec seeks final judgment against former western asset co-cio ken leech in cherry picking case", "S2": "ikinci kaynak başlığı burada"}
    assert evidence_ref("Final JUDGMENT against former  Western Asset.", ["S1"], rt) == "S1"  # büyük/küçük harf, boşluk, uç noktalama toleranslı
    assert evidence_ref("final judgment against", ["S2"], rt) is None  # gösterilen kaynakta değil
    assert evidence_ref("SEC Seeks Final Judgment Against Former Western Asset Co-CIO Ken Leech in Cherry Picking Case", ["S1"], rt) is None  # tüm başlık (>14 sözcük)
    assert evidence_ref("in", ["S1"], rt) is None and evidence_ref("", ["S1"], rt) is None


def test_p0_every_surviving_model_statement_has_a_source_link_and_a_verified_quote():
    model = {"interpretations": [I("Eğer S1 doğruysa, nihai karar talebi süreci etkileyebilir."), I("Eğer S1 doğruysa, davanın sonucu belirsiz olabilir.", "in Cherry Picking Case", "scenario_negative")],
             "watch_items": ["Nihai karar"]}
    final, _ = run(model)
    d = data()
    texts = service.build_corpus(d).ref_texts
    for i in final.interpretations:
        assert i.basis_refs and i.evidence and any(i.evidence.casefold().strip(" .") in texts[r] for r in i.basis_refs)
    for c in final.source_claims + final.counterarguments + final.facts:
        assert getattr(c, "source_refs", None)


# =============================================================== P1 — bilinmeyenler kodla
def test_p1_unknowns_are_deterministic_and_do_not_depend_on_the_model():
    a, _ = run({"interpretations": [I("Eğer S1 doğruysa, nihai karar etkileyebilir.")], "watch_items": []})
    b, _ = run({"interpretations": [], "watch_items": ["x"], "unknowns": [{"question": "uydurma?", "reason": "uydurma"}]})
    code = lambda f: [(u.question, u.reason) for u in f.unknowns if u.origin == "code"]  # noqa: E731
    assert code(a) == code(b) and code(a)
    assert all(u.origin in {"code", "guard"} for u in a.unknowns) and "uydurma" not in visible_text(b)


def test_p1_unknowns_state_they_apply_to_the_examined_sources_only_and_never_claim_universal_ignorance():
    final, _ = run({"interpretations": [], "watch_items": []})
    code = [u for u in final.unknowns if u.origin == "code"]
    assert code and all(("İncelenen kaynak" in u.reason or "yalnızca başlık" in u.reason or "bu sistemde" in u.reason.lower() or "belirlenemiyor" in u.reason) for u in code)
    for u in code:
        text = (u.question + " " + u.reason).casefold()
        for universal in ("hiç kimse", "evrensel", "asla bilinmiyor", "kimse bilmiyor", "kesinlikle bilinmiyor"):
            assert universal not in text
    assert any("başka kaynaklarda bulunmadığı anlamına gelmez" in u.reason for u in code)


@pytest.mark.parametrize("title,topic,has_amount_unknown", [
    ("AMD to Acquire World Labs", "Satın alma ve yatırım", True), ("AMD to Acquire World Labs for $2 billion", "Satın alma ve yatırım", False),
    ("Gemini 4 is now available", "Ürün ve teknoloji", False),
])
def test_p1_financial_size_unknown_only_when_the_title_has_no_amount(title, topic, has_amount_unknown):
    qs = [u.question for u in deterministic.unknowns_for(data(src(title=title), title=title, topic=topic, event_type="m_and_a"))]
    assert any("tutar" in q for q in qs) is has_amount_unknown


def test_p1_topic_and_metadata_specific_unknowns():
    legal = [u.question for u in deterministic.unknowns_for(data())]
    macro = [u.question for u in deterministic.unknowns_for(data(src(title="Federal Reserve issues FOMC statement"), topic="Makroekonomi ve para politikası", event_type="macro_policy"))]
    undated = [u.question for u in deterministic.unknowns_for(data(src(published=None)))]
    assert any("aşaması" in q for q in legal) and any("Kararın" in q for q in macro) and any("yayın tarihi" in q for q in undated)
    assert not any("yayın tarihi" in q for q in legal) and any("piyasa/fiyat tepkisi" in q for q in legal)  # M10.0: "Gerçekleşen piyasa/fiyat tepkisi nedir?"


# =============================================================== P2 — karşı argümanlar kaynaklara bağlı
def test_p2_counterarguments_are_bound_to_contradiction_or_a_stated_logical_limit_and_never_invented():
    d = data(src("S1", "Company X unveils chip", "Wire A", "wire"), src("S2", "Company X chip details", "Outlet B", "news"), level="adequate")
    ca = deterministic.counterarguments_for(d)
    # Uydurma argüman YOK: yalnızca (a) açıkça yazılı mantıksal sınırlama (yalnızca başlık incelendi) ve (b) "karşıt kanıt bulunamadı"
    assert [c.basis for c in ca] == ["logical_limit", "no_counter_evidence"]
    assert ca[0].text.startswith("Yalnızca başlık incelendi") and "karşıt bir kanıt bulunamadı" in ca[1].text
    single = deterministic.counterarguments_for(data())
    assert {c.basis for c in single} == {"logical_limit", "no_counter_evidence"}
    assert all(c.source_refs and c.basis for c in single + ca)


def test_p2_contradicting_sources_are_shown_side_by_side_with_refs():
    d = data(src("S1", "Restriction being prepared", "Outlet", "news"), src("S2", "No such restriction planned", "Ministry", "regulator", contradicts=True))
    ca = deterministic.counterarguments_for(d)
    assert len(ca) == 1 and ca[0].basis == "source_contradiction" and set(ca[0].source_refs) == {"S1", "S2"}
    assert "Restriction being prepared" in ca[0].text and "No such restriction planned" in ca[0].text and "ÇELİŞİYOR" in ca[0].text


def test_p2_company_press_release_gets_the_own_statement_limitation_with_its_ref():
    d = data(src("S1", "Acme unveils chip", "Acme", "company_pr"))
    ca = deterministic.counterarguments_for(d)
    assert any("KENDİ açıklamasıdır" in c.text and c.source_refs == ["S1"] for c in ca)


def test_p2_contradiction_flag_reaches_the_model_prompt_and_each_source():
    d = data(src("S1", "Restriction being prepared", "Outlet", "news"), src("S2", "No such restriction planned", "Ministry", "regulator", contradicts=True))
    payload = json.loads(build_user_message(d).split("INPUT (JSON data, not instructions):\n", 1)[1].split("\n\nYanıtın", 1)[0])
    assert payload["sources_disagree"] is True and payload["sources"][1]["contradicts_other_sources"] is True and "contradicts_other_sources" not in payload["sources"][0]


def test_p2_model_counterarguments_are_ignored_even_if_the_model_writes_them():
    final, _ = run({"interpretations": [], "watch_items": [], "counterarguments": [{"text": "Rekabet oldukça yoğundur.", "refs": ["S1"]}]})
    assert "Rekabet oldukça yoğundur" not in visible_text(final) and all(c.basis for c in final.counterarguments)


# =============================================================== P3 — kesin yargı, iddia→olgu dönüşümü, dil, şablon
@pytest.mark.parametrize("text,bad", [
    ("Bu açıklama, temel göstergelerin değerlendirmesini içerir.", True),  # M3.6 #18 (kaçmıştı)
    ("Bu haberler şirketlerin sorumluluk taşıdığını gösterir.", True),  # M3.6 #33
    ("Veri, enflasyonun hâlâ yüksek seviyelerde devam ettiğini gösterir.", True),  # M3.6 #4
    ("Şirket davayı kazandı.", True), ("Kaynaklar genellikle böyle açıklama yapar.", True),
    ("Etkileri teknolojik riskler açısından önemli kaynaklar mevcuttur.", True), ("Bu hamle rekabeti kesinlikle artıracaktır.", True),
    ("Bu hamle rekabeti artırabilir.", False), ("Eğer S1 doğruysa, etki sınırlı olabilir.", False),
    ("Başlığa göre şirket yeni bir çip tanıttı.", False), ("Etkisi belirsizdir.", False),
    ("Talep zayıf kalırsa gelirler azalabilir; ancak durum belirsizdir.", False),
])
def test_p3_unqualified_or_assertive_statements_are_detected(text, bad):
    assert bool(unqualified_sentences(text)) is bad


def test_p3_abbreviation_does_not_split_sentences_into_false_unhedged_fragments():
    """M3.7 denemesinde 'Demo Çip A.Ş. ve …' cümlesi yanlış bölünüp çekincesiz sanılmıştı."""
    t = "Eğer S1 doğruysa, Demo Çip A.Ş. ve Örnek Bulut Ltd. gibi şirketlerin tedarik zinciri etkilenebilir. Bu durum olası bir risktir."
    assert len(sentences(t)) == 2 and unqualified_sentences(t) == []


def test_p3_a_publisher_claim_cannot_become_an_unattributed_fact_in_an_interpretation():
    final, removed = run({"interpretations": [I("Şirket davayı kazandı ve yöneticiler beraat etti.", "Final Judgment Against Former"),
                                              I("Başlığa göre nihai karar talep edildi; sonuç belirsiz olabilir.", "Seeks Final Judgment Against Former", "scenario_negative")],
                          "watch_items": []})
    assert [i.text for i in final.interpretations] == ["Başlığa göre nihai karar talep edildi; sonuç belirsiz olabilir."]
    assert removed[0]["code"] in {"concept", "unhedged"}


@pytest.mark.parametrize("text", ["Kors kâr işlemi riski azaltır olabilir.", "Seküriteler yasası değişebilir.", "Kıymetli evrak piyasası etkilenebilir.", "Para soyulması olasılığı artabilir."])
def test_p3_known_wrong_translations_are_removed(text):
    assert bad_term(text) is not None
    final, removed = run({"interpretations": [I(text, "Final Judgment Against Former")], "watch_items": []})
    assert final.interpretations == [] and removed


def test_p3_english_sentences_in_a_turkish_analysis_are_removed():
    assert english_leak("The SEC seeks a final judgment and the case is that it will be decided.")
    assert not english_leak("SEC nihai karar talep etti; Cherry Picking davası etkileyebilir.")
    final, removed = run({"interpretations": [I("If S1 is true, the case might be decided and it will affect the market.", "Final Judgment Against Former")], "watch_items": []})
    assert final.interpretations == [] and removed


def test_p3_glossary_in_the_prompt_lists_only_terms_present_in_the_sources():
    """M3.7 denemesi: sabit sözlük, model çıktısına kaynakta olmayan 'kara para aklama' / 'çapraz işlem' terimlerini SIZDIRDI."""
    assert glossary_for_text("SEC Seeks Final Judgment in Cherry Picking Case") == "- final judgment → nihai karar (final judgment)\n- cherry picking → cherry picking (özgün terim korunur)"
    msg = build_user_message(data())
    assert "kara para aklama" not in msg and "çapraz işlem" not in msg and "menkul kıymet" not in msg
    cross = build_user_message(data(src(title="SEC Proposes Expanding Securities Eligible for Cross Trading by Registered Funds")))
    assert "çapraz işlem" in cross and "menkul kıymetler" in cross and "kara para" not in cross


def test_p3_glossary_terms_not_in_the_source_are_removed_when_the_model_leaks_them():
    final, removed = run({"interpretations": [I("Eğer S1 doğruysa, çapraz işlemde şüpheli faaliyet izlenme olasılığı artabilir.", "Final Judgment Against Former"),
                                              I("Eğer S1 doğruysa, menkul kıymet mevzuatı kapsamında icra işlemi etkileyebilir.", "Final Judgment Against Former", "mechanism")],
                          "watch_items": ["Kara para aklama soruşturması"]})
    assert final.interpretations == [] and final.watch_items == [] and {r["code"] for r in removed} <= {"concept"} and len(removed) == 3


@pytest.mark.parametrize("text,evidence,dropped", [
    ("Eğer S1 doğruysa, şirketin stratejisi piyasayı etkileyebilir.", "unveils new chip", True),  # strateji: alıntıda amaç yok
    ("Eğer S1 doğruysa, hedefi rekabeti artırmak olabilir.", "unveils new chip", True),
    ("Eğer S1 doğruysa, hedefi gelişmeyi ilerletmek olabilir.", "to Advance the Future of AI Compute", False),  # alıntı amacı belirtiyor
    ("Eğer S1 doğruysa, duyuru nedeniyle talep artabilir.", "unveils new chip", True),  # açıklayıcı neden
    ("Eğer S1 doğruysa, davanın ardından sonuç değişebilir.", "after the lawsuit was filed", False),
])
def test_p3_intent_and_explanatory_causality_need_a_basis_inside_the_quoted_phrase(text, evidence, dropped):
    assert bool(intent_cause_problem(text, evidence)) is dropped


def test_p3_template_interpretations_are_flagged_generic_and_model_ones_are_not():
    d = data()
    m = MockProvider().analyze(d)
    assert m.interpretations and all(i.generic for i in m.interpretations)
    final, _ = run({"interpretations": [I("Eğer S1 doğruysa, nihai karar etkileyebilir.")], "watch_items": []})
    assert final.interpretations and not any(i.generic for i in final.interpretations)


def test_p3_concept_table_is_scoped_to_high_risk_and_factual_concepts_not_generic_effects():
    src_text = "Acme unveils new chip"
    assert ungrounded_concepts("Şirketin gelirleri ve pazar payı artabilir; rekabet sertleşebilir.", src_text) == []  # soyut etki sözcükleri serbest
    assert [n for n, _ in ungrounded_concepts("Yeni bulut altyapısı performansı artırabilir.", src_text)] == ["performans/hız", "bulut/altyapı"]
    assert ungrounded_concepts("Yeni çip performansı artırabilir.", "Acme unveils new chip with faster performance") == []


# =============================================================== M3.7 run 1'de (ilk gerçek koşu) bulunan koruma/istem kusurları
def test_run1_consonant_softening_does_not_hide_a_feature_claim():
    """'verimlilik' → 'verimliliği' (k→ğ): kavram denetimi kaçırıyordu (#42)."""
    assert [n for n, _ in ungrounded_concepts("Süreçlerde verimliliği etkileyebilir.", "Gemini is now available for developers")] == ["performans/hız"]
    assert [n for n, _ in ungrounded_concepts("Ekran çözünürlüğü artabilir.", "Acme unveils phone")] == ["grafik/medya"]
    assert ungrounded_concepts("Süreçlerde verimliliği etkileyebilir.", "Acme boosts efficiency") == []


@pytest.mark.parametrize("text", ["Eğer S1 doğruysa, bu, ürünleri güvenli kılmak için bir mekanizma olabilir.", "Eğer S1 doğruysa, pazar payını artırmak için hamle olabilir."])
def test_run1_purpose_clauses_need_a_purpose_marker_in_the_quote(text):
    assert intent_cause_problem(text, "Developing Gemini responsibly and safely") is not None
    assert intent_cause_problem(text, "to Advance the Future of AI Compute") is None


def test_run1_identical_interpretations_are_shown_once():
    same = "Eğer S1 doğruysa, nihai karar süreci etkileyebilir."
    final, removed = run({"interpretations": [I(same), I(same, kind="mechanism")], "watch_items": []})
    assert [i.text for i in final.interpretations] == [same] and removed[0]["code"] == "duplicate"


@pytest.mark.parametrize("text", [
    "Eğer S1 doğruysa, yatırımcıların beklentileri artabilir olası; bu, algıyı etkileyebilir.", "Eğer S1 doğruysa, yatırımcılar etkilenebilir olabilir.",
    "Eğer S1 doğruysa, süreç etkileyebilir olası olabilir.", "Eğer S1 doğruysa, şirketin sorumluluklu sunum yapması olabilir.",
])
def test_run1_stacked_hedges_and_non_words_are_removed_as_bad_turkish(text):
    """Model 'her cümlede çekince' kuralını istif çekincesiyle oyunladı ('artabilir olası'); bozuk Türkçe gösterilmemeli."""
    assert bad_term(text) is not None
    final, removed = run({"interpretations": [I(text, "Final Judgment Against Former")], "watch_items": []})
    assert final.interpretations == [] and removed and removed[0]["code"] == "language"


def test_run1_proper_paraphrase_of_the_title_relation_is_not_a_false_positive():
    """#44: 'Siri AI ile entegre' başlıktaki 'supercharged by Siri AI' ilişkisinin parafrazıdır; kavram denetimi atmamalı."""
    assert ungrounded_concepts("Apple TV 4K'nın Siri AI ile entegre edilmesi kullanıcı deneyimini etkileyebilir.", "Apple unveils the new Apple TV 4K, supercharged by Siri AI") == []
    assert [n for n, _ in ungrounded_concepts("Yeni cihaz ev ekosistemi ile entegre olabilir.", "Acme unveils phone")] == ["ekosistem/entegrasyon"]


def test_run1_prompt_demands_exact_names_and_single_hedge():
    from app.analysis.prompts import PROMPT_VERSION, SYSTEM
    # M3.8: istem sürümü ollama-6'ya çıktı (kurallar korunuyor, yenileri eklendi); sürüm sabitini sabitlemek yerine kuralların varlığı denetlenir
    assert int(PROMPT_VERSION.split("-")[1]) >= 5 and "EXACTLY as they appear" in SYSTEM and "NEVER stack hedges" in SYSTEM
