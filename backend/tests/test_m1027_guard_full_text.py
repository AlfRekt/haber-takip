"""M10.27: koruma çıkardığı ifadenin TAMAMINI saklar (soru metni 120 karakterle kısa kalır); değerlendirme ekranı tam metni kullanır."""
from app.analysis import service
from app.analysis.schema import AnalysisContent, Interpretation, Unknown
from tests.test_m1026_human_review import CONTENT, _analysis

LONG = ("Eğer bu karar uygulanırsa şirketin Güneydoğu Asya'daki veri merkezi müşterilerine yaptığı satışlar önümüzdeki "
        "çeyreklerde belirgin biçimde azalabilir ve gelir beklentileri aşağı yönlü revize edilebilir.")


def test_guard_keeps_full_removed_text_and_short_question():
    assert len(LONG) > 120
    content = AnalysisContent(facts=[], source_claims=[], interpretations=[
        Interpretation(kind="affected", text=LONG, basis_refs=["S9"], confidence="low"),  # geçersiz kaynak → çıkarılır
    ], counterarguments=[], unknowns=[], watch_items=[])
    out, removed = service.ground_detailed(content, {"S1"}, "limited")
    assert out.interpretations == [] and removed[0]["text"] == LONG
    (u,) = [u for u in out.unknowns if u.origin == "guard" and u.removed_text]
    assert u.removed_text == LONG and f"«{LONG[:120]}»" in u.question  # panelde görünen soru değişmedi


def test_old_unknowns_without_full_text_still_validate():
    assert Unknown(question="q", reason="r", origin="guard").removed_text is None


def test_review_prefers_full_text_and_does_not_mark_it_truncated(api, db):
    row = _analysis(db)
    unknowns = [{"question": f"Dayanak bulunamadı: «{LONG[:120]}»", "reason": "r", "origin": "guard", "removed_text": LONG},
                {"question": f"Eski kayıt: «{LONG[:120]}»", "reason": "r", "origin": "guard"}]
    row.payload = {**row.payload, "content": {**CONTENT, "unknowns": unknowns}}
    db.commit()
    new, old = [i for i in api.get("/api/review/items").json() if i["layer"] == "guard_removed"]
    assert (new["text"], new["truncated"]) == (LONG, False)
    assert (old["text"], old["truncated"]) == (LONG[:120], True)
