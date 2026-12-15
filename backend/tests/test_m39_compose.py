"""M3.9 — kapalı kalıplı etki cümlesi (compose.py) için hedefli testler. Gerçek model/ağ YOK: kayıtlı E6 olaylarının başlık/alıntıları
SABİT VERİ (fixture) olarak kullanılır; `effect_target`/`effect_direction` değerleri bu testlerde elle verilmiş varsayımsal model alanlarıdır
(kayıtlı ollama-6 çıktılarında bu alanlar yoktur)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "scripts"))
import eval_guards  # noqa: E402

from app.analysis import prompts, service  # noqa: E402
from app.analysis.compose import compose_effect, display_target  # noqa: E402
from app.analysis.providers.ollama import parse_content  # noqa: E402
from app.analysis.schema import SCHEMA_VERSION, AnalysisContent, Interpretation  # noqa: E402
from app.analysis.strict import inference_problem, intent_cause_problem, unqualified_sentences  # noqa: E402

NV_TITLE = "All Systems Go: Global PC App Ecosystem Ready for NVIDIA RTX Spark"
NV_EV = "Global PC App Ecosystem Ready for NVIDIA RTX Spark"
NV_BAD = "NVIDIA RTX Spark'ın global PC uygulama ekosistemiyle uyumlu olması, kullanıcı deneyimini artabilir."  # kayıtlı E6 (main-25-i49)
NV_SRC = [{"publisher": "NVIDIA Newsroom", "title": NV_TITLE}]

DEMO_CLAIM = "Şirketin çalışanların bir kısmını işten çıkaracağı bildirildi."
DEMO_BAD = "Örnek Bulut Ltd.'nin çalışanları işten çıkarma planına olası etkilenebilirler."  # kayıtlı E6 (main-2-i121)
DEMO_SRC = [{"publisher": "Demo Haber", "title": None, "publisher_claim": DEMO_CLAIM}]


def run(sources, text, evidence, *, kind="affected", target="", direction="", companies=("NVIDIA Corp.",), sectors=(), countries=(), compose=True):
    data = eval_guards.synthetic_input({"sources": sources, "companies": list(companies), "sectors": list(sectors), "countries": list(countries)})
    content = AnalysisContent(interpretations=[Interpretation(kind=kind, text=text, basis_refs=["S1"], evidence=evidence,
                                                              effect_target=target, effect_direction=direction)])
    out, removed = service.ground_detailed(content, {r.ref for r in data.sources}, data.support_level, service.build_corpus(data), compose)
    return out.interpretations, removed


# ---------------------------------------------------------------- 1) desteklenen hedef/yönle doğal Türkçe
def test_change_direction_with_target_in_quote_builds_natural_turkish_and_replaces_the_broken_model_text():
    kept, removed = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction="change")
    assert not removed and len(kept) == 1 and kept[0].composed is True
    assert kept[0].text == f"Kaynaktaki «{NV_EV}» ifadesi dikkate alındığında, PC App Ecosystem etkilenebilir; etkinin yönü belirsiz."
    assert "artabilir" not in kept[0].text  # E6 kaynağı (geçişsiz fiil + belirtme hâli) artık gösterilmez
    assert kept[0].basis_refs == ["S1"] and kept[0].evidence_ref == "S1" and kept[0].speculative and kept[0].evidence == NV_EV


def test_turkish_quote_and_inflected_target_prefix_matches_the_quoted_word():
    kept, removed = run(DEMO_SRC, DEMO_BAD, "Şirketin çalışanların bir kısmını işten çıkaracağı bildirildi", target="çalışanlar", direction="change",
                        companies=("Örnek Bulut Ltd.",))
    assert not removed and kept and kept[0].composed is True
    assert kept[0].text.endswith("çalışanlar etkilenebilir; etkinin yönü belirsiz.")


def test_directional_value_is_not_composed_and_model_text_is_kept_as_is():
    src = [{"publisher": "Demo IR", "title": "Acme announces quarterly dividend"}]
    text = "Eğer S1 doğruysa, temettü açıklaması yatırımcı beklentilerini etkileyebilir."
    kept, removed = run(src, text, "Acme announces quarterly dividend", target="quarterly dividend", direction="increase", companies=("Acme Corp",))
    assert not removed and kept[0].composed is False and kept[0].text == text  # yön tahmin edilmedi; model metni mevcut korumalardan geçti


# ---------------------------------------------------------------- 2) hedef doğrulanamıyor / belirsiz yön / tanınmayan alan → mevcut güvenli davranış
@pytest.mark.parametrize("target", ["kullanıcı deneyimi", "faiz oranları", "", "NVIDIA RTX Spark'ın pazar payı"])
def test_target_not_in_quote_or_allowed_metadata_is_not_composed(target):
    kept, _ = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target=target, direction="change")
    assert kept and kept[0].composed is False and kept[0].text == NV_BAD  # eksik bilgi tahmin edilmedi, model metni aynen


@pytest.mark.parametrize("direction", ["unclear", "", "sideways", "INCREASE"])
def test_unclear_missing_or_unknown_direction_is_not_composed(direction):
    assert compose_effect(kind="affected", target="PC App Ecosystem", direction=direction, evidence=NV_EV) is None
    stored = direction if direction in {"unclear", ""} else ""  # şema yalnızca kontrollü değerleri taşır; tanınmayan değer ayrıştırmada '' olur
    kept, _ = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction=stored)
    assert kept and kept[0].composed is False and kept[0].text == NV_BAD


def test_kinds_outside_the_group_are_never_composed():
    for kind in ("mechanism", "scenario_positive", "scenario_negative"):
        assert compose_effect(kind=kind, target="PC App Ecosystem", direction="change", evidence=NV_EV) is None


def test_target_must_be_inside_the_quote_metadata_names_alone_never_build_a_sentence():
    assert compose_effect(kind="affected", target="NVIDIA RTX Spark", direction="change", evidence=NV_EV).startswith("Kaynaktaki")  # alıntının içinde
    assert compose_effect(kind="affected", target="Başka Şirket", direction="change", evidence=NV_EV) is None
    assert compose_effect(kind="affected", target="ABD", direction="change", evidence="Minutes of the Federal Open Market Committee, September 15-16, 2026") is None


@pytest.mark.parametrize("target", ["x" * 61, "PC App 2026", "PC «App»", "PC"])
def test_malformed_targets_are_rejected(target):
    assert compose_effect(kind="affected", target=target, direction="change", evidence=NV_EV) is None


# ---------------------------------------------------------------- 3) kaynak dayanağı olmayan neden-sonuç / kesinlik eklenmez
CAUSAL_OR_CERTAIN = re.compile(r"nedeniyle|yüzünden|çünkü|dolayı|sayesinde|kesinlikle|mutlaka|garanti|kanıtl|gösterir|gösteriyor|yol aç|neden ol", re.I)


@pytest.mark.parametrize("direction, ev, target", [("change", NV_EV, "PC App Ecosystem"), ("change", "Acme cuts costs and announces quarterly dividend", "quarterly dividend")])
def test_composed_sentence_adds_no_cause_effect_certainty_or_intent_and_stays_hedged(direction, ev, target):
    t = compose_effect(kind="affected", target=target, direction=direction, evidence=ev)
    assert t and not CAUSAL_OR_CERTAIN.search(t)
    assert inference_problem(t) is None and intent_cause_problem(t, ev) is None and unqualified_sentences(t) == []
    assert "olabilir" in t or "etkilenebilir" in t  # tek çekince kalıbı


def test_model_text_with_unsupported_cause_is_still_dropped_by_existing_guards_even_when_fields_are_valid():
    bad = "Eğer S1 doğruysa, NVIDIA bu hamleyi pazar payını artırmak için yaptığından ekosistem etkilenebilir."
    kept, removed = run(NV_SRC, bad, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction="change")
    assert not kept and removed  # kod, güvensiz model metnini kurtarmaz: önce mevcut korumalar çalışır


def test_duplicate_composed_sentences_are_not_shown_twice():
    data = eval_guards.synthetic_input({"sources": NV_SRC, "companies": ["NVIDIA Corp."]})

    def mk(t):
        return Interpretation(kind="affected", text=t, basis_refs=["S1"], evidence=NV_EV, effect_target="PC App Ecosystem", effect_direction="change")

    content = AnalysisContent(interpretations=[mk("Eğer S1 doğruysa, uygulama ekosistemi etkilenebilir."), mk("Eğer S1 doğruysa, PC uygulama ekosistemi etkilenebilir.")])
    out, removed = service.ground_detailed(content, {"S1"}, data.support_level, service.build_corpus(data), True)
    assert len(out.interpretations) == 1 and removed and removed[0]["code"] == "duplicate"


# ---------------------------------------------------------------- 4) eski kayıtlar / eski model çıktısı geriye dönük uyumlu
def test_old_records_without_the_new_fields_still_load_with_safe_defaults():
    old = {"kind": "affected", "text": "Eğer S1 doğruysa, X etkilenebilir.", "basis_refs": ["S1"], "confidence": "low", "evidence": "abc def ghi"}
    i = Interpretation.model_validate(old)
    assert (i.effect_target, i.effect_direction, i.composed) == ("", "", False)
    assert AnalysisContent.model_validate({"interpretations": [old]}).interpretations[0].composed is False


def test_old_model_json_without_the_new_fields_parses_and_is_not_composed():
    raw = json.dumps({"interpretations": [{"kind": "affected", "text": NV_BAD, "refs": ["S1"], "evidence": NV_EV}], "watch_items": []})
    c = parse_content(raw)
    assert (c.interpretations[0].effect_target, c.interpretations[0].effect_direction) == ("", "")
    kept, _ = run(NV_SRC, c.interpretations[0].text, NV_EV, kind="why_it_matters")
    assert kept and kept[0].composed is False and kept[0].text == NV_BAD  # eski çıktı: mevcut yol aynen


def test_new_model_json_fields_are_parsed_and_unknown_direction_becomes_empty():
    ok = json.dumps({"interpretations": [{"kind": "affected", "text": "t", "refs": ["S1"], "evidence": NV_EV, "effect_target": " PC App Ecosystem ",
                                          "effect_direction": "change"}], "watch_items": []})
    i = parse_content(ok).interpretations[0]
    assert i.effect_target == "PC App Ecosystem" and i.effect_direction == "change"
    weird = ok.replace('"change"', '"sideways"')
    assert parse_content(weird).interpretations[0].effect_direction == ""


def test_versions_and_response_schema_carry_the_new_controlled_fields():
    assert SCHEMA_VERSION == "4" and prompts.PROMPT_VERSION == "ollama-15"  # M10.55 (ollama-14: M10.54)
    props = prompts.response_schema(["S1"])["properties"]["interpretations"]["items"]["properties"]
    assert props["effect_direction"]["enum"] == ["increase", "decrease", "change", "unclear"] and "effect_target" in props
    assert "effect_target" in prompts.SYSTEM and "Never guess a direction" in prompts.SYSTEM


# ---------------------------------------------------------------- yön–hedef bağı (M3.9 daraltma)
def test_regression_direction_verb_belonging_to_another_object_is_not_attributed_to_the_target():
    ev = "Acme cuts costs and announces quarterly dividend"  # 'cuts' maliyetlere ait; temettüde azalış YOK
    assert compose_effect(kind="affected", target="quarterly dividend", direction="decrease", evidence=ev) is None
    src = [{"publisher": "Demo IR", "title": ev}]
    text = "Eğer S1 doğruysa, temettü duyurusu yatırımcı beklentilerini etkileyebilir."
    kept, removed = run(src, text, ev, target="quarterly dividend", direction="decrease", companies=("Acme Corp",))
    assert not removed and kept[0].composed is False and kept[0].text == text and "azalış" not in kept[0].text  # model metni aynen kalır


@pytest.mark.parametrize("direction", ["increase", "decrease"])
def test_directional_values_never_compose_because_verb_target_link_cannot_be_verified(direction):
    for ev, tgt in (("Acme raises quarterly dividend", "quarterly dividend"), ("Acme cuts quarterly dividend", "quarterly dividend"),
                    ("Acme raises dividend", "Acme")):
        assert compose_effect(kind="affected", target=tgt, direction=direction, evidence=ev) is None


# ---------------------------------------------------------------- M3.9 düzeltmeleri: hedef gösterimi ve yalnızca-alıntı hedefi
@pytest.mark.parametrize("target, quote", [("Microsoft Corp.", "Microsoft Corp. unveils new custom chip"),
                                           ("NVIDIA Corp.", "NVIDIA Corp.: 8-K — Diğer olaylar"),
                                           ("Demo Çip A.Ş.", "Demo Çip A.Ş. yeni tesis yatırımını duyurdu")])
def test_meaningful_trailing_dot_of_company_suffix_is_kept_in_the_displayed_target(target, quote):
    t = compose_effect(kind="why_it_matters", target=target, direction="change", evidence=quote)
    assert t and f", {target} etkilenebilir;" in t


def test_stray_trailing_period_on_a_normal_target_is_still_dropped_and_target_is_matched_without_it():
    t = compose_effect(kind="affected", target="World Labs.", direction="change", evidence="AMD to Acquire World Labs to Advance the Future of AI Compute")
    assert t and ", World Labs etkilenebilir;" in t and "Labs." not in t
    assert display_target("  PC App Ecosystem ,") == "PC App Ecosystem" and display_target("Acme Inc.") == "Acme Inc." and display_target("Acme.") == "Acme"


def test_country_sector_or_company_present_only_in_metadata_does_not_build_a_sentence_and_model_text_is_kept():
    # kayıtlı ollama-7 örnekleri: hedef yalnızca olay üst verisinde ('ABD' ülke, 'yarı iletken' sektör, şirket adı), alıntıda geçmiyor
    cases = [("Federal Reserve issues FOMC statement", "Federal Reserve'ın FOMC bildirisi, ABD ekonomisindeki faiz oranlarını etkileyebilir.", "ABD", {"countries": ("ABD",)}),
             ("NVIDIA Corp.: 8-K — Finansal sonuçlar", "NVIDIA Corp. finansal sonuçları, yarı iletken sektöründe etkileyebilir.", "yarı iletken", {"sectors": ("yarı iletken",)}),
             ("Introducing Microsoft’s latest custom chip: Maia 300", "Microsoft, Maia 300 ile yazılım ve bulut sektöründe rekabet avantajı elde edebilir.",
              "Microsoft Corp.", {"companies": ("Microsoft Corp.",)})]
    for title, text, target, meta in cases:
        kw = {"companies": ("NVIDIA Corp.",), **meta}
        kept, removed = run([{"publisher": "Demo", "title": title}], text, title, kind="why_it_matters", target=target, direction="change", **kw)
        for i in kept:
            assert i.composed is False and i.text == text, (title, i.text)
        assert compose_effect(kind="why_it_matters", target=target, direction="change", evidence=title) is None


def test_change_sentence_is_still_built_when_the_target_is_inside_the_quote_after_the_narrowing():
    ev = "AMD to Acquire World Labs to Advance the Future of AI Compute"
    kept, removed = run([{"publisher": "AMD Newsroom", "title": ev}], "World Labs'ın teknolojik kapasitesi, AMD'nin yapay zeka hesaplama alanını etkileyebilir.", ev,
                        target="World Labs", direction="change", companies=("AMD",))
    assert not removed and kept[0].composed is True and ", World Labs etkilenebilir; etkinin yönü belirsiz." in kept[0].text


# ---------------------------------------------------------------- M3.9: feature flag (varsayılan KAPALI)
def test_default_setting_is_off_and_model_text_is_kept_verbatim_with_composed_false():
    from app.config import Settings
    assert Settings(_env_file=None).analysis_compose_enabled is False  # varsayılan kapalı
    # compose=None → ayardan okunur (varsayılan kapalı): doğrulanmış hedef/yön olsa bile model metni aynen kalır
    kept, removed = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction="change", compose=None)
    assert not removed and len(kept) == 1
    assert kept[0].text == NV_BAD and kept[0].composed is False
    assert (kept[0].effect_target, kept[0].effect_direction) == ("PC App Ecosystem", "change")  # alanlar yalnızca kayıt olarak saklanır


def test_explicit_false_keeps_model_text_even_if_the_setting_is_on(monkeypatch):
    monkeypatch.setattr(service.settings, "analysis_compose_enabled", True)
    kept, _ = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction="change", compose=False)
    assert kept[0].text == NV_BAD and kept[0].composed is False


def test_setting_on_enables_the_composer_for_a_target_inside_the_verified_quote(monkeypatch):
    monkeypatch.setattr(service.settings, "analysis_compose_enabled", True)
    kept, removed = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="PC App Ecosystem", direction="change", compose=None)
    assert not removed and kept[0].composed is True
    assert kept[0].text == f"Kaynaktaki «{NV_EV}» ifadesi dikkate alındığında, PC App Ecosystem etkilenebilir; etkinin yönü belirsiz."


def test_flag_on_still_falls_back_to_model_text_when_the_target_is_not_in_the_quote():
    kept, _ = run(NV_SRC, NV_BAD, NV_EV, kind="why_it_matters", target="faiz oranları", direction="change", compose=True)
    assert kept[0].composed is False and kept[0].text == NV_BAD


def test_cache_key_is_unchanged_when_off_and_separate_when_on(monkeypatch):
    data = eval_guards.synthetic_input({"sources": NV_SRC, "companies": ["NVIDIA Corp."]})

    class P:
        name, model, prompt_version = "ollama", "qwen3:8b", "ollama-7/ctx4096"

    off = service.input_hash(data, P())
    monkeypatch.setattr(service.settings, "analysis_compose_enabled", True)
    assert service.input_hash(data, P()) != off
    monkeypatch.setattr(service.settings, "analysis_compose_enabled", False)
    assert service.input_hash(data, P()) == off
