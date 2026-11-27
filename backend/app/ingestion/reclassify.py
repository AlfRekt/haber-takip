"""CLI:  python -m app.ingestion.reclassify [--apply]   (M3.2)

Mevcut `official_rss` olaylarını güncel başlık sınıflandırma kurallarıyla yeniden değerlendirir. VARSAYILAN: kuru çalıştırma
(hiçbir şey yazmaz, yalnızca değişiklikleri listeler). `--apply` ile yalnızca şu alanlar güncellenir: event_type, kind,
classification_note, score_inputs, importance_score, score_factors. Kayıt SİLİNMEZ/BİRLEŞTİRİLMEZ; kaynaklar, tarihler,
doğrulama durumu ve revizyon geçmişi (gösterge) dokunulmaz. Ağ erişimi yoktur. İşlem öncesi veritabanı yedeği SİZİN
(veya çağıran betiğin) sorumluluğundadır.
"""
import argparse
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Event
from ..scoring import score
from .classify import classify_title
from .watchlist import provisional_inputs_for_title


@dataclass
class Change:
    event_id: int
    title: str
    before: tuple[str, str]  # (event_type, kind)
    after: tuple[str, str]
    note: str
    score_before: float
    score_after: float


def _eligible(e: Event) -> bool:
    return (not e.is_demo and e.kind != "indicator" and bool(e.sources)
            and all(s.provider == "official_rss" for s in e.sources))


_STALE_SENTENCE = re.compile(r"\s*Başlık kuralıyla sınıflandırıldı: [\w.]+\.")


def strip_stale_notes(db: Session, apply: bool = False) -> int:
    """Eski sınıflandırıcının `claim`/`summary` alanına eklediği otomatik cümleyi ("Başlık kuralıyla sınıflandırıldı: <kural>.")
    kaldırır: o kural kimlikleri artık yoktur ve cümle kaynağın iddiası gibi görünür. Gerekçe `classification_note` alanındadır.
    Kaynağın kendi metnine dokunmaz; yalnızca bu kalıbı siler. Dönüş: değişen kayıt sayısı."""
    n = 0
    for e in db.scalars(select(Event)):
        touched = False
        for s in e.sources:
            if s.claim and _STALE_SENTENCE.search(s.claim):
                touched = True
                if apply:
                    s.claim = _STALE_SENTENCE.sub("", s.claim).strip() or None
        if e.summary and _STALE_SENTENCE.search(e.summary):
            touched = True
            if apply:
                e.summary = _STALE_SENTENCE.sub("", e.summary).strip() or e.title
        n += touched
    if apply:
        db.commit()
    return n


def reclassify(db: Session, apply: bool = False) -> list[Change]:
    changes: list[Change] = []
    for e in db.scalars(select(Event).order_by(Event.id)):
        if not _eligible(e):
            continue
        cls = classify_title(e.title)
        inputs = provisional_inputs_for_title(cls.event_type, bool(e.companies), e.title) if cls.kind == "event" else {}
        new_score, factors = score(inputs)
        if (e.event_type, e.kind, e.classification_note, e.score_inputs) == (cls.event_type, cls.kind, cls.note, inputs):
            continue
        changes.append(Change(e.id, e.title, (e.event_type, e.kind), (cls.event_type, cls.kind), cls.note,
                              e.importance_score, new_score))
        if apply:
            e.event_type, e.kind, e.classification_note = cls.event_type, cls.kind, cls.note
            e.score_inputs, e.importance_score, e.score_factors = inputs, new_score, factors
    if apply:
        db.commit()
    return changes


def main() -> int:
    from ..db import SessionLocal, engine, ensure_columns
    from ..models import Base

    ap = argparse.ArgumentParser(description="official_rss olaylarını yeniden sınıflandır (varsayılan: kuru çalıştırma)")
    ap.add_argument("--apply", action="store_true", help="değişiklikleri veritabanına yaz")
    args = ap.parse_args()
    Base.metadata.create_all(engine)
    ensure_columns(engine)
    with SessionLocal() as db:
        changes = reclassify(db, apply=args.apply)
        stale = strip_stale_notes(db, apply=args.apply)
    for c in changes:
        print(f"#{c.event_id:<4} {c.before[0] or '-':>22}/{c.before[1]:<8} -> {c.after[0] or '-':<22}/{c.after[1]:<8} "
              f"puan {c.score_before:>5} -> {c.score_after:>5} | {c.title[:70]}")
    print(f"\n{len(changes)} kayıt " + ("GÜNCELLENDİ." if args.apply else "değişecek (kuru çalıştırma; yazılmadı)."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
