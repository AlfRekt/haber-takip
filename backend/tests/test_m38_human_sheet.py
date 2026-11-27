"""İnsan inceleme formu (M3.7/M3.8 BOŞ şablonları): Aşama 2 sorusu olgusal doğruluğu değil, korumanın mevcut proje kurallarına göre doğru karar verip vermediğini sorar.
Yalnızca iki boş şablonu ve üretici sabitlerini okur; doldurulmuş kopyalara ve AI taslaklarına dokunmaz/okumaz."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "scripts"))
import m38_human_sheet as sheet  # noqa: E402

TEMPLATES = {"M3.7": ROOT / "docs" / "eval" / "v2" / "human_review_M3.7", "M3.8": ROOT / "docs" / "eval" / "v3" / "human_review_M3.8"}
QUESTION = "Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu?"
OPTIONS = ("Evet, kurallara göre çıkarılması doğruydu", "Hayır, kurallara göre çıkarılmamalıydı", "Karar veremedim")


def test_generator_constants_define_the_rule_based_question_and_three_options():
    assert sheet.GUARD_Q == QUESTION
    assert all(f"[ ] {o}" in sheet.GUARD_BOX for o in OPTIONS) and sheet.GUARD_BOX.count("[ ]") == 3
    assert "Yanlışlıkla" not in sheet.GUARD_BOX and "aslında doğruydu" not in sheet.GUARD_BOX  # olgusal doğruluk ile karışan eski seçenek kalmadı
    assert "Kaynaktan destekleniyor mu?" not in sheet.GUARD_Q  # Aşama 1 sorusuyla karışmaz


@pytest.mark.parametrize("name", list(TEMPLATES))
def test_blank_template_stage2_field_has_the_new_question_and_exactly_three_empty_options(name):
    base = TEMPLATES[name]
    t = Path(str(base) + ".md").read_text(encoding="utf-8")
    idx = json.loads(Path(str(base) + ".index.json").read_text(encoding="utf-8"))
    removed = sum(1 for v in idx.values() if v["guard_removed"])
    fields = re.findall(r"^\*\*Koruma kararı \((E\d+-[IW]\d+)\):\*\* (.*)$", t, re.M)
    assert len(fields) == removed > 0  # her çıkarılan ifade için tek Aşama-2 alanı, başka ifade için yok
    for rid, body in fields:
        assert idx[rid]["guard_removed"] is True
        assert body.startswith(QUESTION)
        assert body.count("[ ]") == 3 and "[x]" not in body.lower()
        assert all(o in body for o in OPTIONS)
    assert "Yanlışlıkla çıkarıldı" not in t and "ifade aslında doğruydu" not in t


@pytest.mark.parametrize("name", list(TEMPLATES))
def test_template_instructions_separate_stage1_factual_support_from_stage2_guard_rule_decision(name):
    t = Path(str(TEMPLATES[name]) + ".md").read_text(encoding="utf-8")
    assert "Kaynak desteği ve olgusal doğruluk kararı yalnızca Aşama 1'de verilir; koruma kararı yalnızca Aşama 2'de verilir." in t
    assert "«ifade doğru muydu?» DEĞİL" in t and "mevcut proje kurallarına göre" in t
    assert "Mevcut proje kuralları" in t  # kural listesi inceleyene gösterilir
    assert "Haber gövdesi: YOK" in t  # gövde yok uyarısı korundu
    assert "BOŞ ŞABLONDUR" in t and "**İnceleyen adı:** ______________________" in t


@pytest.mark.parametrize("name", list(TEMPLATES))
def test_template_stays_blind_blank_and_stage1_fields_are_unchanged(name):
    t = Path(str(TEMPLATES[name]) + ".md").read_text(encoding="utf-8")
    assert not re.search(r"\[[xX]\]", t)  # hiçbir karar önceden işaretlenmemiş
    assert t.count(f"**Kaynaktan destekleniyor mu?** {sheet.BOX}") > 0 and t.count(f"**Uygun ve kaynakla çelişmiyor mu?** {sheet.WATCH_BOX}") > 0
    assert sheet.BOX == "[ ] Evet, kaynaktan destekleniyor   [ ] Kısmen   [ ] Hayır, desteklenmiyor   [ ] Kaynaktan karar veremedim"  # Aşama 1 seçenekleri değişmedi
    assert sheet.WATCH_BOX == "[ ] Evet   [ ] Hayır   [ ] Karar veremedim"
    # Aşama 1 bölümlerinde koruma bilgisi yok
    stage1 = []
    cur = False
    for line in t.splitlines():
        if line.startswith("### AŞAMA 1"):
            cur = True
        elif line.startswith("### AŞAMA 2") or line.startswith("## ") or line.startswith("# "):
            cur = False
        if cur and not line.startswith("### AŞAMA 1"):
            stage1.append(line)
    assert stage1 and not any(re.search(r"ÇIKARDI|çıkarmadı|Koruma kararı", l) for l in stage1)
