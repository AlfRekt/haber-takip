from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    title: str | None = None
    publisher: str
    published_at: datetime
    ingested_at: datetime
    source_type: str
    wire_origin: str | None
    claim: str | None
    contradicts: bool
    is_demo: bool


class ScoreFactor(BaseModel):
    key: str
    label: str
    weight: float
    value: float
    points: float


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    summary: str
    category: str
    event_type: str
    event_date: datetime
    published_at: datetime
    companies: list[str]
    sectors: list[str]
    countries: list[str]
    importance_score: float
    verification_status: str
    source_count: int
    is_demo: bool


class EventDetail(EventSummary):
    why_it_matters: str
    market_impact: str
    score_factors: list[ScoreFactor]
    verification_reason: str
    sources: list[SourceOut]


class WeeklyReport(BaseModel):
    is_demo: bool
    generated_at: datetime
    executive_summary: str
    events: list[EventSummary]
    available_companies: list[str] = []  # M2: filtre seçenekleri (filtreden bağımsız)
    filters_applied: bool = False  # M2


class MergeSuggestionOut(BaseModel):
    id: int
    event_id: int
    other_event_id: int
    reasons: list[str]
    created_at: datetime
