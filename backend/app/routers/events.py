from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_db
from ..models import Event, IndicatorObservation, MergeSuggestion
from ..schemas import RelatedSuggestion
from ..presentation import event_detail, event_summary
from ..schemas import EventDetail, EventSummary, MergeSuggestionOut, WeeklyReport

router = APIRouter(prefix="/api")

CATEGORIES = {"us_tech", "china_tech", "us_energy", "macro", "geopolitics", "regulation"}


KINDS = {"event", "document", "indicator", "all"}
LEVELS = {"high": (70.0, None), "medium": (40.0, 70.0), "low": (None, 40.0)}  # [alt, üst)


@dataclass
class EventFilters:
    category: str | None = None
    min_score: float = 0
    q: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    company: str | None = None
    level: str | None = None
    demo: bool | None = None  # True: yalnızca demo, False: yalnızca canlı, None: hepsi
    kind: str = "event"  # varsayılan: yalnızca piyasa olayları; document/indicator kaynak kayıtları; all: hepsi

    @property
    def applied(self) -> bool:
        return any([self.category, self.min_score, self.q, self.date_from, self.date_to, self.company, self.level]) or self.demo is not None or self.kind != "event"


def get_filters(
    category: str | None = Query(None),
    min_score: float = Query(0, ge=0, le=100),
    q: str | None = Query(None, max_length=100),
    date_from: date | None = Query(None, description="Olay tarihi >= (dahil), YYYY-MM-DD"),
    date_to: date | None = Query(None, description="Olay tarihi <= (gün sonu dahil), YYYY-MM-DD"),
    company: str | None = Query(None, max_length=100, description="Şirket adında geçen metin (büyük/küçük harf duyarsız)"),
    level: str | None = Query(None, description="high (>=70) | medium (40-70) | low (<40)"),
    demo: bool | None = Query(None, description="true: yalnızca DEMO olaylar; false: yalnızca canlı veri"),
    kind: str = Query("event", description="event (varsayılan) | document (rutin resmî belgeler) | indicator (veri noktaları) | all"),
) -> EventFilters:
    if category and category not in CATEGORIES:
        raise HTTPException(422, f"Geçersiz kategori: {category}")
    if kind not in KINDS:
        raise HTTPException(422, f"Geçersiz kayıt türü: {kind} (event, document, indicator veya all olmalı)")
    if level and level not in LEVELS:
        raise HTTPException(422, f"Geçersiz önem seviyesi: {level} (high, medium veya low olmalı)")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(422, "Geçersiz tarih aralığı: başlangıç tarihi bitiş tarihinden sonra olamaz.")
    return EventFilters(category, min_score, q, date_from, date_to, (company or "").strip() or None, level, demo, kind)


def _query(db: Session, f: EventFilters) -> list[Event]:
    stmt = select(Event).options(selectinload(Event.sources), selectinload(Event.observation).selectinload(IndicatorObservation.revisions)).order_by(Event.importance_score.desc(), Event.event_date.desc())
    if f.category:
        stmt = stmt.where(Event.category == f.category)
    if f.min_score:
        stmt = stmt.where(Event.importance_score >= f.min_score)
    if f.q:
        stmt = stmt.where(Event.title.ilike(f"%{f.q}%"))
    if f.date_from:
        stmt = stmt.where(Event.event_date >= datetime.combine(f.date_from, time.min))
    if f.date_to:
        stmt = stmt.where(Event.event_date < datetime.combine(f.date_to + timedelta(days=1), time.min))
    if f.kind != "all":
        stmt = stmt.where(Event.kind == f.kind)
    if f.demo is not None:
        stmt = stmt.where(Event.is_demo.is_(f.demo))
    if f.level:
        low, high = LEVELS[f.level]
        if low is not None:
            stmt = stmt.where(Event.importance_score >= low)
        if high is not None:
            stmt = stmt.where(Event.importance_score < high)
    events = list(db.scalars(stmt))
    if f.company:  # JSON listesi içinde arama: Python tarafında (SQLite/PostgreSQL ortak çalışsın)
        needle = f.company.casefold()
        events = [e for e in events if any(needle in c.casefold() for c in e.companies or [])]
    return events


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/events", response_model=list[EventSummary])
def list_events(f: EventFilters = Depends(get_filters), db: Session = Depends(get_db)):
    return [event_summary(e) for e in _query(db, f)]


@router.get("/events/{event_id}", response_model=EventDetail)
def get_event(event_id: int, db: Session = Depends(get_db)):
    e = db.scalar(select(Event).options(
        selectinload(Event.sources), selectinload(Event.observation).selectinload(IndicatorObservation.revisions),
    ).where(Event.id == event_id))
    if e is None:
        raise HTTPException(404, "Olay bulunamadı")
    prev = None
    if e.observation is not None:  # türetilmiş haftalık değişim için aynı serinin bir önceki dönemi
        o = e.observation
        prev = db.scalar(select(IndicatorObservation).options(selectinload(IndicatorObservation.revisions)).where(
            IndicatorObservation.provider == o.provider, IndicatorObservation.series_id == o.series_id,
            IndicatorObservation.period < o.period).order_by(IndicatorObservation.period.desc()).limit(1))
    related = []
    for sug in db.scalars(select(MergeSuggestion).where((MergeSuggestion.event_id == e.id) | (MergeSuggestion.other_event_id == e.id))):
        other_id = sug.other_event_id if sug.event_id == e.id else sug.event_id
        other = db.scalar(select(Event).options(selectinload(Event.sources)).where(Event.id == other_id))
        if other is not None:
            related.append(RelatedSuggestion(event_id=other.id, title=other.title, source_types=sorted({s.source_type for s in other.sources}),
                                             reasons=list(sug.reasons or [])))
    return event_detail(e, prev, related)


@router.get("/report/weekly", response_model=WeeklyReport)
def weekly_report(f: EventFilters = Depends(get_filters), db: Session = Depends(get_db)):
    events = _query(db, f)
    everything = list(db.scalars(select(Event)))  # filtreden bağımsız: DEMO bayrağı ve şirket listesi
    # Banner/özet etiketi görünen olaylara göre; sonuç boşsa tüm veriye göre (DEMO uyarısı kaybolmasın)
    is_demo = any(e.is_demo for e in (events or everything))
    companies = sorted({c for e in everything for c in (e.companies or [])})
    noun = {"event": "olay", "document": "resmî belge", "indicator": "gösterge", "all": "kayıt"}[f.kind]
    if events and f.kind in ("document", "indicator"):
        text = (f"{len(events)} {noun} listeleniyor. Bunlar piyasa olayı değil, kaynak kayıtlarıdır; "
                "önem puanı ve olay yorumu içermezler.")
    elif events:
        top = events[0]
        unresolved = sum(1 for e in events if e.verification_status in {"single_source", "disputed", "unverified"})
        text = (
            f"{len(events)} olay izleniyor{' (filtrelenmiş görünüm)' if f.applied else ''}. "
            f"En yüksek önem puanlı olay: \"{top.title}\" "
            f"({top.importance_score:.0f}/100). {unresolved} olayın doğrulaması henüz zayıf veya tartışmalı."
        )
    elif f.applied:
        text = f"Seçilen filtrelere uyan {noun} bulunamadı. Filtreleri gevşetmeyi deneyin."
    else:
        text = "Henüz olay yok."
    if is_demo:
        text = "DEMO VERİSİ — gerçek haber değildir. " + text
    return WeeklyReport(
        is_demo=is_demo,
        generated_at=datetime.now(UTC).replace(tzinfo=None),
        executive_summary=text,
        events=[event_summary(e) for e in events],
        available_companies=companies,
        filters_applied=f.applied,
    )


@router.get("/grouping/suggestions", response_model=list[MergeSuggestionOut])
def merge_suggestions(db: Session = Depends(get_db)):
    """Otomatik birleştirilmeyen belirsiz eşleşmeler (insan incelemesi için)."""
    return list(db.scalars(select(MergeSuggestion).order_by(MergeSuggestion.id)))
