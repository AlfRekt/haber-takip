"""M10.26: AI analiz öğelerinin İNSAN değerlendirmesi (bağımsız altın küme).

Şimdiye kadarki kalite ölçümleri tek değerlendiricili (Claude) idi. Bu ekranda kullanıcı, kayıtlı YEREL MODEL (DEMO olmayan)
analizlerindeki her öğe için tek soruyu yanıtlar: "Kaynak bu ifadeyi destekliyor mu?"

Katmanlar: modelin yorumları, izleme maddeleri, tahmin gerekçeleri ve korumaların ÇIKARDIĞI yorumlar (guard_removed:
burada "destekleniyor" etiketi korumanın fazla katı davrandığını gösterir). Olgu ve kaynak iddiaları kodla üretildiği için
listelenmez. Analizlere dokunulmaz; yalnız `human_labels` yazılır.
"""
import re
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Event, EventAnalysisRow, HumanLabel
from ..schemas import LabelIn, LabelOut, ReviewItem, ReviewSource, ReviewSummary

router = APIRouter(prefix="/api/review")

LABELS = ("supported", "unsupported", "bad_language", "undecided")
LAYERS = ("interpretation", "watch_item", "prediction", "guard_removed")
_DIR = {"up": "yükseliş", "down": "düşüş"}
_QUOTED = re.compile(r"«(.+)»", re.S)
GUARD_TEXT_LIMIT = 120  # service.ground_detailed: «{text[:120]}»


def _items_of(row: EventAnalysisRow) -> list[dict]:
    """Bir analizin etiketlenebilir öğeleri, kararlı sırayla (katman içi dizin = kayıttaki sıra)."""
    c = (row.payload or {}).get("content") or {}
    out = []
    for i, it in enumerate(c.get("interpretations") or []):
        out.append(dict(layer="interpretation", index=i, text=str(it.get("text") or ""), evidence=it.get("evidence"),
                        refs=list(it.get("basis_refs") or [])))
    for i, w in enumerate(c.get("watch_items") or []):
        out.append(dict(layer="watch_item", index=i, text=str(w)))
    for i, p in enumerate(((c.get("prediction") or {}).get("items")) or []):
        head = f"{p.get('ticker_or_entity', '?')}: {_DIR.get(p.get('direction'), p.get('direction'))} ({p.get('horizon', '?')})"
        out.append(dict(layer="prediction", index=i, text=f"{head} — {p.get('rationale', '')}".strip(),
                        refs=list(p.get("evidence_refs") or [])))
    g = 0
    for u in c.get("unknowns") or []:
        if u.get("origin") != "guard":
            continue
        m = _QUOTED.search(str(u.get("question") or ""))
        if not m:  # korumanın özet soruları ("Yapay zekâ yorumu var mı?") çıkarılmış bir ifade değildir
            continue
        # koruma çıkardığı ifadenin yalnız ilk GUARD_TEXT_LIMIT karakterini saklar (service.py)
        full = u.get("removed_text")  # M10.27: yeni analizlerde tam metin saklanır
        text = full or m.group(1)
        out.append(dict(layer="guard_removed", index=g, text=text, guard_reason=u.get("reason"),
                        truncated=not full and len(text) >= GUARD_TEXT_LIMIT))
        g += 1
    return [o for o in out if o["text"]]


def _rows(db: Session) -> list[EventAnalysisRow]:
    return list(db.scalars(select(EventAnalysisRow).where(EventAnalysisRow.is_demo.is_(False)).order_by(EventAnalysisRow.id)))


def _labels(db: Session) -> dict[tuple, HumanLabel]:
    return {(h.analysis_id, h.layer, h.item_index): h for h in db.scalars(select(HumanLabel))}


@router.get("/items", response_model=list[ReviewItem])
def list_items(db: Session = Depends(get_db)):
    labels = _labels(db)
    out = []
    for row in _rows(db):
        ev = db.get(Event, row.event_id)
        srcs = [ReviewSource(ref=s.get("ref", ""), title=s.get("title"), url=s.get("url"), publisher=s.get("publisher"),
                             excerpt=s.get("excerpt")) for s in (row.payload or {}).get("sources") or []]
        for it in _items_of(row):
            h = labels.get((row.id, it["layer"], it["index"]))
            # etiket başka bir metne verilmişse (beklenmez) gösterme: yanlış öğeye bağlanmasın
            ok = h is not None and h.item_text == it["text"][:1200]
            out.append(ReviewItem(analysis_id=row.id, event_id=row.event_id, event_title=ev.title if ev else f"#{row.event_id}",
                                  model=row.model, prompt_version=row.prompt_version, created_at=row.created_at,
                                  sources=srcs, label=h.label if ok else None, note=h.note if ok else None, **it))
    return out


@router.post("/labels", response_model=LabelOut)
def put_label(body: LabelIn, db: Session = Depends(get_db)):
    """Etiketi yazar veya değiştirir (aynı öğe için tek kayıt). Öğe bulunamazsa 404, metin uyuşmazsa 409: hiçbir şey yazılmaz."""
    if body.label not in LABELS:
        raise HTTPException(422, f"Geçersiz etiket: {body.label} ({', '.join(LABELS)})")
    if body.layer not in LAYERS:
        raise HTTPException(422, f"Geçersiz katman: {body.layer}")
    note = (body.note or "").strip()[:400] or None
    row = db.get(EventAnalysisRow, body.analysis_id)
    if row is None or row.is_demo:
        raise HTTPException(404, "Analiz bulunamadı (DEMO analizler değerlendirilmez).")
    item = next((it for it in _items_of(row) if it["layer"] == body.layer and it["index"] == body.index), None)
    if item is None:
        raise HTTPException(404, "Öğe bulunamadı.")
    if item["text"] != body.text:
        raise HTTPException(409, "Öğe metni değişmiş; sayfayı yenileyin. Hiçbir şey yazılmadı.")
    now = datetime.now(UTC).replace(tzinfo=None)
    h = db.scalar(select(HumanLabel).where(HumanLabel.analysis_id == row.id, HumanLabel.layer == body.layer,
                                           HumanLabel.item_index == body.index))
    if h is None:
        h = HumanLabel(analysis_id=row.id, layer=body.layer, item_index=body.index)
        db.add(h)
    h.item_text, h.label, h.note, h.labeled_at = item["text"][:1200], body.label, note, now
    db.commit()
    return LabelOut(analysis_id=row.id, layer=h.layer, index=h.item_index, label=h.label, note=h.note, labeled_at=now)


@router.get("/summary", response_model=ReviewSummary)
def summary(db: Session = Depends(get_db)):
    items = list_items(db)
    by: dict[str, dict[str, int]] = {}
    for it in items:
        k = it.label or "unlabeled"
        by.setdefault(it.layer, {}).setdefault(k, 0)
        by[it.layer][k] += 1
    return ReviewSummary(total_items=len(items), labeled=sum(1 for i in items if i.label), by_layer=by)
