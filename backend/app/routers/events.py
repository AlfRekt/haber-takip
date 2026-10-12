from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_db
from ..models import Event, MergeSuggestion
from ..schemas import EventDetail, EventSummary, MergeSuggestionOut, WeeklyReport

router = APIRouter(prefix="/api")

CATEGORIES = {"us_tech", "china_tech", "us_energy", "macro", "geopolitics", "regulation"}


def _summary(e: Event) -> EventSummary:
    return EventSummary(
        **{f: getattr(e, f) for f in EventSummary.model_fields if f != "source_count"},
        source_count=len(e.sources),
    )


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

    @property
    def applied(self) -> bool:
        return any([self.category, self.min_score, self.q, self.date_from, self.date_to, self.company, self.level])


def get_filters(
    category: str | None = Query(None),
    min_score: float = Query(0, ge=0, le=100),
    q: str | None = Query(None, max_length=100),
    date_from: date | None = Query(None, description="Olay tarihi >= (dahil), YYYY-MM-DD"),
    date_to: date | None = Query(None, description="Olay tarihi <= (gün sonu dahil), YYYY-MM-DD"),
    company: str | None = Query(None, max_length=100, description="Şirket adında geçen metin (büyük/küçük harf duyarsız)"),
    level: str | None = Query(None, description="high (>=70) | medium (40-70) | low (<40)"),
) -> EventFilters:
    if category and category not in CATEGORIES:
        raise HTTPException(422, f"Geçersiz kategori: {category}")
    if level and level not in LEVELS:
        raise HTTPException(422, f"Geçersiz önem seviyesi: {level} (high, medium veya low olmalı)")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(422, "Geçersiz tarih aralığı: başlangıç tarihi bitiş tarihinden sonra olamaz.")
    return EventFilters(category, min_score, q, date_from, date_to, (company or "").strip() or None, level)


def _query(db: Session, f: EventFilters) -> list[Event]:
    stmt = select(Event).options(selectinload(Event.sources)).order_by(Event.importance_score.desc())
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
    return [_summary(e) for e in _query(db, f)]


@router.get("/events/{event_id}", response_model=EventDetail)
def get_event(event_id: int, db: Session = Depends(get_db)):
    e = db.scalar(select(Event).options(selectinload(Event.sources)).where(Event.id == event_id))
    if e is None:
        raise HTTPException(404, "Olay bulunamadı")
    return EventDetail(
        **_summary(e).model_dump(),
        why_it_matters=e.why_it_matters,
        market_impact=e.market_impact,
        score_factors=e.score_factors,
        verification_reason=e.verification_reason,
        sources=e.sources,
    )


@router.get("/report/weekly", response_model=WeeklyReport)
def weekly_report(f: EventFilters = Depends(get_filters), db: Session = Depends(get_db)):
    events = _query(db, f)
    everything = list(db.scalars(select(Event)))  # filtreden bağımsız: DEMO bayrağı ve şirket listesi
    is_demo = any(e.is_demo for e in everything)
    companies = sorted({c for e in everything for c in (e.companies or [])})
    if events:
        top = events[0]
        unresolved = sum(1 for e in events if e.verification_status in {"single_source", "disputed", "unverified"})
        text = (
            f"{len(events)} olay izleniyor{' (filtrelenmiş görünüm)' if f.applied else ''}. "
            f"En yüksek önem puanlı olay: \"{top.title}\" "
            f"({top.importance_score:.0f}/100). {unresolved} olayın doğrulaması henüz zayıf veya tartışmalı."
        )
    elif f.applied:
        text = "Seçilen filtrelere uyan olay bulunamadı. Filtreleri gevşetmeyi deneyin."
    else:
        text = "Henüz olay yok."
    if is_demo:
        text = "DEMO VERİSİ — gerçek haber değildir. " + text
    return WeeklyReport(
        is_demo=is_demo,
        generated_at=datetime.now(UTC).replace(tzinfo=None),
        executive_summary=text,
        events=[_summary(e) for e in events],
        available_companies=companies,
        filters_applied=f.applied,
    )


@router.get("/grouping/suggestions", response_model=list[MergeSuggestionOut])
def merge_suggestions(db: Session = Depends(get_db)):
    """Otomatik birleştirilmeyen belirsiz eşleşmeler (insan incelemesi için)."""
    return list(db.scalars(select(MergeSuggestion).order_by(MergeSuggestion.id)))
