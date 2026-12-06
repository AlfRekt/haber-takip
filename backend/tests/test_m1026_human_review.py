"""M10.26: AI analiz öğelerinin insan değerlendirmesi (`/api/review`). Ağsız; analiz satırları elle yazılır."""
from datetime import datetime

from sqlalchemy import func, select

from app.models import Event, EventAnalysisRow, HumanLabel

T = datetime(2026, 12, 1, 12, 0)
CONTENT = {
    "facts": [{"text": "olgu", "source_refs": ["S1"]}],
    "source_claims": [{"text": "iddia", "source_refs": ["S1"]}],
    "interpretations": [{"kind": "affected", "text": "Satışlar azalabilir.", "basis_refs": ["S1"], "evidence": "halts shipments"}],
    "counterarguments": [],
    "unknowns": [
        {"question": "Kod sorusu?", "reason": "r", "origin": "code"},
        {"question": "Dayanak bulunamadı (alıntı kaynakta yok): «Pazar payı azalabilir.»", "reason": "alıntı yok", "origin": "guard"},
        {"question": "Yapay zekâ yorumu var mı?", "reason": "özet", "origin": "guard"},
    ],
    "watch_items": ["İhracat lisansları"],
    "prediction": {"items": [{"ticker_or_entity": "NVDA", "direction": "down", "horizon": "1 hafta", "rationale": "Gerekçe.",
                              "evidence_refs": ["S1"]}], "unknown": ""},
}
SOURCES = [{"ref": "S1", "title": "Acme halts shipments", "url": "https://x.example/1", "publisher": "P", "excerpt": "kısa"}]


def _analysis(db, demo=False):
    ev = db.scalars(select(Event)).first()
    row = EventAnalysisRow(event_id=ev.id, input_hash=f"h{demo}", provider="mock" if demo else "ollama", model="m",
                           prompt_version="ollama-13", schema_version="4", is_demo=demo, support_level="limited",
                           source_ids=[], payload={"sources": SOURCES, "content": CONTENT}, created_at=T)
    db.add(row)
    db.commit()
    return row


def test_items_cover_model_layers_only_and_skip_demo(api, db):
    row = _analysis(db)
    _analysis(db, demo=True)
    items = api.get("/api/review/items").json()
    assert {i["analysis_id"] for i in items} == {row.id}  # DEMO analiz yok
    assert [(i["layer"], i["text"]) for i in items] == [
        ("interpretation", "Satışlar azalabilir."), ("watch_item", "İhracat lisansları"),
        ("prediction", "NVDA: düşüş (1 hafta) — Gerekçe."), ("guard_removed", "Pazar payı azalabilir."),
    ]  # olgu/iddia (kodla üretilir) ve koruma dışı bilinmeyenler listelenmez
    assert items[0]["evidence"] == "halts shipments" and items[0]["sources"][0]["title"] == "Acme halts shipments"
    assert items[3]["guard_reason"] == "alıntı yok" and all(i["label"] is None for i in items)
    assert items[3]["truncated"] is False  # özet soru ("Yapay zekâ yorumu var mı?") listelenmedi


def test_guard_text_cut_at_storage_limit_is_marked_truncated(api, db):
    from app.routers.review import GUARD_TEXT_LIMIT
    row = _analysis(db)
    long = "x" * GUARD_TEXT_LIMIT
    row.payload = {**row.payload, "content": {**CONTENT, "unknowns": [{"question": f"Etiket: «{long}»", "reason": "r", "origin": "guard"}]}}
    db.commit()
    (g,) = [i for i in api.get("/api/review/items").json() if i["layer"] == "guard_removed"]
    assert g["truncated"] is True and g["text"] == long


def test_label_is_upserted_and_summarized(api, db):
    row = _analysis(db)
    body = {"analysis_id": row.id, "layer": "interpretation", "index": 0, "text": "Satışlar azalabilir.", "label": "supported"}
    assert api.post("/api/review/labels", json=body).status_code == 200
    r = api.post("/api/review/labels", json={**body, "label": "bad_language", "note": "  bozuk  "})
    assert r.json()["label"] == "bad_language" and r.json()["note"] == "bozuk"
    assert db.scalar(select(func.count()).select_from(HumanLabel)) == 1  # aynı öğe için tek kayıt
    item = api.get("/api/review/items").json()[0]
    assert (item["label"], item["note"]) == ("bad_language", "bozuk")
    s = api.get("/api/review/summary").json()
    assert s["total_items"] == 4 and s["labeled"] == 1
    assert s["by_layer"]["interpretation"] == {"bad_language": 1} and s["by_layer"]["watch_item"] == {"unlabeled": 1}


def test_invalid_or_mismatched_labels_write_nothing(api, db):
    row = _analysis(db)
    demo = _analysis(db, demo=True)
    ok = {"analysis_id": row.id, "layer": "watch_item", "index": 0, "text": "İhracat lisansları", "label": "supported"}
    assert api.post("/api/review/labels", json={**ok, "label": "maybe"}).status_code == 422
    assert api.post("/api/review/labels", json={**ok, "layer": "facts"}).status_code == 422
    assert api.post("/api/review/labels", json={**ok, "index": 5}).status_code == 404
    assert api.post("/api/review/labels", json={**ok, "text": "başka metin"}).status_code == 409
    assert api.post("/api/review/labels", json={**ok, "analysis_id": demo.id}).status_code == 404
    assert api.post("/api/review/labels", json={**ok, "analysis_id": 99999}).status_code == 404
    assert db.scalar(select(func.count()).select_from(HumanLabel)) == 0
