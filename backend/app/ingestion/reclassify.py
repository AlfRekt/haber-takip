"""CLI:  python -m app.ingestion.reclassify [--apply]   (M3.2, kapsam M7.1'de genişletildi)

Tüm kaynakları başlıkla sınıflandırılan sağlayıcılardan (`TITLE_CLASSIFIED_PROVIDERS`) gelen olayları güncel başlık sınıflandırma kurallarıyla yeniden değerlendirir. VARSAYILAN: kuru çalıştırma
(hiçbir şey yazmaz, yalnızca değişiklikleri listeler). `--apply` ile yalnızca şu alanlar güncellenir: event_type, kind,
classification_note, score_inputs, importance_score, score_factors. Kayıt SİLİNMEZ/BİRLEŞTİRİLMEZ; kaynaklar, tarihler,
doğrulama durumu ve revizyon geçmişi (gösterge) dokunulmaz. Ağ erişimi yoktur. İşlem öncesi veritabanı yedeği SİZİN
(veya çağıran betiğin) sorumluluğundadır.

`--source-types` (HABA-16): yalnızca toplayıcı (gnews) kayıtlarının kaynak türünü `aggregated_source_type` ile yeniden
hesaplar ve etkilenen olayların doğrulama durumunu `verify` ile günceller. `--db PATH` başka bir SQLite dosyası seçer.
"""
import argparse
import os
import re
from collections import Counter
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from ..models import Event, SourceArticle
from ..scoring import score
from ..verification import AGGREGATED, PRESS_WIRE, aggregated_source_type, verify
from .classify import (KEEP_AS_EVENT_URLS, PRICE_MOVE_HEADLINE, STATEMENT_HEADLINE, _unclassified_amount_suffix, classify_source,
                       straighten_quotes)
from .watchlist import UNCLASSIFIED_MAGNITUDE_CAP, provisional_inputs_for_title


@dataclass
class Change:
    event_id: int
    title: str
    before: tuple[str, str]  # (event_type, kind)
    after: tuple[str, str]
    note: str
    score_before: float
    score_after: float


# M7.1: başlığı `classify_title` ile sınıflandırılan sağlayıcılar (official_rss: company_pr/regulator; gnews/finnhub: news_aggregated)
TITLE_CLASSIFIED_PROVIDERS = {"official_rss", "gnews", "finnhub", "gdelt", "alpha_vantage", "alpaca", "npr"}


def _eligible(e: Event) -> bool:
    return (not e.is_demo and e.kind != "indicator" and bool(e.sources)
            and all(s.provider in TITLE_CLASSIFIED_PROVIDERS for s in e.sources))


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


def _source_backed_type(e: Event, cls) -> bool:
    """M10.59: birleşmiş/çok kaynaklı olayın dolu türü, yalnız korunan başlık tür vermiyor diye boşa çekilmez — kaynak
    başlıklarından biri hâlâ aynı türü veriyorsa olay olduğu gibi kalır (tür ve birleşmede alınan `score_inputs` korunur).
    `regroup.apply` kuralıyla tutarlı (#826/#839/#252). Hiçbir kaynak türü desteklemiyorsa (kural kaldırıldıysa) eski davranış."""
    return (len(e.sources) > 1 and bool(e.event_type) and cls.kind == "event" and not cls.event_type
            and any(classify_source(s.title or "", s.publisher, s.source_type, s.url).event_type == e.event_type for s in e.sources))


def rule_classification(e: Event):
    # M7.2: yorum kuralları ancak TÜM kaynaklar aynı türdeyse (news_aggregated) ve yayıncı sinyali tek yayıncıysa
    types, pubs = {s.source_type for s in e.sources}, {s.publisher for s in e.sources}
    # M10.62: blog kanalı sinyali yalnız tek kaynaklı olayda (birleşmiş olayda bir bülten de olabilir)
    url = e.sources[0].url if len(e.sources) == 1 else None
    return classify_source(e.title, pubs.pop() if len(pubs) == 1 else None, types.pop() if len(types) == 1 else None, url)


def llm_filter_eligible(e: Event) -> bool:
    """M10.63: yerel model filtresi yalnız şu olaylara: canlı, türü boş `event`, kurallar da tür/belge VERMİYOR ve hiçbir kaynağı
    kurulun korunan listesinde (`KEEP_AS_EVENT_URLS`) değil. Dolu tür hiçbir zaman filtreye girmez."""
    if not (_eligible(e) and e.kind == "event" and not e.event_type):
        return False
    cls = rule_classification(e)
    if cls.kind != "event" or cls.event_type or any(s.url in KEEP_AS_EVENT_URLS for s in e.sources):
        return False
    # M10.63b: fiyat hareketi ve resmî açıklama başlıkları filtreye girmez (olay başlığı ya da herhangi bir kaynak başlığı)
    titles = [straighten_quotes(t) for t in [e.title, *(s.title or "" for s in e.sources)]]
    return not any(PRICE_MOVE_HEADLINE.search(t) or STATEMENT_HEADLINE.search(t) for t in titles)


def reclassify(db: Session, apply: bool = False, type_changes_only: bool = False) -> list[Change]:
    """`type_changes_only` (M10.29): yalnız olay türü/kind DEĞİŞEN olaylar. Yalnız puan girdisi değişenler atlanır; ör. M10.24'te
    duyuru türüne göre yeniden puanlanan resmî duyurular burada başlık-öncülü puana GERİ DÖNMEZ."""
    changes: list[Change] = []
    for e in db.scalars(select(Event).order_by(Event.id)):
        if not _eligible(e):
            continue
        cls = rule_classification(e)
        if _source_backed_type(e, cls):
            continue
        inputs = provisional_inputs_for_title(cls.event_type, bool(e.companies), e.title) if cls.kind == "event" else {}
        new_score, factors = score(inputs)
        if (e.event_type, e.kind, e.classification_note, e.score_inputs) == (cls.event_type, cls.kind, cls.note, inputs):
            continue
        if type_changes_only and (e.event_type, e.kind) == (cls.event_type, cls.kind):
            continue
        changes.append(Change(e.id, e.title, (e.event_type, e.kind), (cls.event_type, cls.kind), cls.note,
                              e.importance_score, new_score))
        if apply:
            e.event_type, e.kind, e.classification_note = cls.event_type, cls.kind, cls.note
            e.score_inputs, e.importance_score, e.score_factors = inputs, new_score, factors
    if apply:
        db.commit()
    return changes


def cap_unclassified_amounts(db: Session, apply: bool = False) -> list[Change]:
    """M10.39: türü belirsiz ("") olaylarda finansal büyüklüğü `UNCLASSIFIED_MAGNITUDE_CAP` ile sınırlar ve gerekçeyi nota ekler.
    Yalnız `financial_magnitude` değişir; diğer puan girdileri (ör. M10.24 düzenleyici ayarı) KORUNUR. İdempotent."""
    changes: list[Change] = []
    for e in db.scalars(select(Event).where(Event.kind == "event", Event.event_type == "").order_by(Event.id)):
        if not _eligible(e):
            continue
        inputs = dict(e.score_inputs or {})
        if float(inputs.get("financial_magnitude", 0)) <= UNCLASSIFIED_MAGNITUDE_CAP:
            continue
        inputs["financial_magnitude"] = UNCLASSIFIED_MAGNITUDE_CAP
        new_score, factors = score(inputs)
        note = (e.classification_note or "") + _unclassified_amount_suffix(e.title)
        changes.append(Change(e.id, e.title, (e.event_type, e.kind), (e.event_type, e.kind), note, e.importance_score, new_score))
        if apply:
            e.score_inputs, e.importance_score, e.score_factors, e.classification_note = inputs, new_score, factors, note
    if apply:
        db.commit()
    return changes


AGGREGATOR_PROVIDERS = {"gnews"}  # ingestion'da `aggregated_source_type` kullanan toplayıcılar


@dataclass
class SourceTypeReport:
    sources_changed: int
    events_affected: int
    transitions: Counter  # (eski durum, yeni durum) -> olay sayısı


def reclassify_source_types(db: Session, apply: bool = False) -> SourceTypeReport:
    """Toplayıcı kayıtlarının `source_type` alanını `aggregated_source_type(url)` ile yeniden hesaplar; değişen kayıtların
    olaylarında doğrulama durumu/gerekçesi mevcut `verify` ile yeniden üretilir. Tek transaction: apply → commit, aksi → rollback."""
    sources = db.scalars(select(SourceArticle).where(
        SourceArticle.provider.in_(AGGREGATOR_PROVIDERS), SourceArticle.source_type.in_({AGGREGATED, PRESS_WIRE}))).all()
    events: dict[int, Event] = {}
    n = 0
    for s in sources:
        new = aggregated_source_type(s.url)
        if new != s.source_type:
            s.source_type, n = new, n + 1
            events[s.event_id] = s.event
    transitions: Counter = Counter()
    for e in events.values():
        v = verify(e.sources)
        transitions[(e.verification_status, v.status)] += 1
        e.verification_status, e.verification_reason = v.status, v.reason
    if apply:
        db.commit()
    else:
        db.rollback()
    return SourceTypeReport(n, len(events), transitions)


def main() -> int:
    from ..db import SessionLocal, engine, ensure_columns, make_engine
    from ..models import Base

    ap = argparse.ArgumentParser(description="başlıkla sınıflandırılan olayları yeniden sınıflandır (varsayılan: kuru çalıştırma)")
    ap.add_argument("--apply", action="store_true", help="değişiklikleri veritabanına yaz")
    ap.add_argument("--db", help="SQLite dosya yolu (varsayılan: ayarlardaki DATABASE_URL)")
    ap.add_argument("--source-types", action="store_true",
                    help="yalnızca toplayıcı kaynak türlerini (news_aggregated/press_release_wire) yeniden sınıflandır")
    ap.add_argument("--type-changes-only", action="store_true",
                    help="yalnız olay türü/kind değişen olayları güncelle (yalnız puanı değişenlere dokunma)")
    ap.add_argument("--cap-unclassified-amounts", action="store_true",
                    help="M10.39: yalnız türü belirsiz olaylarda başlık tutarının finansal büyüklüğünü sınırla (diğer girdilere dokunma)")
    args = ap.parse_args()
    if args.db:
        if not os.path.isfile(args.db):  # yanlış yol boş bir DB oluşturup "0 değişiklik" demesin
            ap.error(f"veritabanı dosyası yok: {args.db}")
        engine = make_engine(f"sqlite:///{args.db}")
        SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    ensure_columns(engine)
    if args.source_types:
        with SessionLocal() as db:
            r = reclassify_source_types(db, apply=args.apply)
        for (old, new), k in sorted(r.transitions.items()):
            print(f"{old} -> {new}: {k} olay")
        print(f"\n{r.sources_changed} kaynak kaydı, {r.events_affected} olay "
              + ("GÜNCELLENDİ." if args.apply else "değişecek (kuru çalıştırma; yazılmadı)."))
        return 0
    if args.cap_unclassified_amounts:
        with SessionLocal() as db:
            changes = cap_unclassified_amounts(db, apply=args.apply)
        for c in changes:
            print(f"#{c.event_id:<5} puan {c.score_before:>5} -> {c.score_after:>5} | {c.title[:90]}")
        print(f"\n{len(changes)} kayıt " + ("GÜNCELLENDİ." if args.apply else "değişecek (kuru çalıştırma; yazılmadı)."))
        return 0
    with SessionLocal() as db:
        changes = reclassify(db, apply=args.apply, type_changes_only=args.type_changes_only)
        stale = strip_stale_notes(db, apply=args.apply)
    for c in changes:
        print(f"#{c.event_id:<4} {c.before[0] or '-':>22}/{c.before[1]:<8} -> {c.after[0] or '-':<22}/{c.after[1]:<8} "
              f"puan {c.score_before:>5} -> {c.score_after:>5} | {c.title[:70]}")
    print(f"\n{len(changes)} kayıt " + ("GÜNCELLENDİ." if args.apply else "değişecek (kuru çalıştırma; yazılmadı)."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
