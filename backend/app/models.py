"""Veri modeli. Event (olay) ve SourceArticle (kaynak haber) ayrı tutulur.

Doğrulama durumu ve önem puanı veritabanında önbelleklenir ama
`verification.py` / `scoring.py` içindeki saf fonksiyonlarla hesaplanır;
böylece gerekçeleri açıklanabilir ve test edilebilir kalır.
"""
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)  # idempotent seed anahtarı
    title: Mapped[str] = mapped_column(String(300))
    summary: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(40), index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    event_date: Mapped[datetime] = mapped_column(DateTime)
    published_at: Mapped[datetime] = mapped_column(DateTime)  # en erken kaynak yayını
    companies: Mapped[list] = mapped_column(JSON, default=list)
    sectors: Mapped[list] = mapped_column(JSON, default=list)
    countries: Mapped[list] = mapped_column(JSON, default=list)
    why_it_matters: Mapped[str] = mapped_column(Text)
    market_impact: Mapped[str] = mapped_column(Text)  # olası etki; kesin tahmin değil
    score_inputs: Mapped[dict] = mapped_column(JSON, default=dict)
    importance_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    score_factors: Mapped[list] = mapped_column(JSON, default=list)
    verification_status: Mapped[str] = mapped_column(String(40), default="unverified")
    verification_reason: Mapped[str] = mapped_column(Text, default="")
    is_demo: Mapped[bool] = mapped_column(default=False)

    sources: Mapped[list["SourceArticle"]] = relationship(
        back_populates="event", cascade="all, delete-orphan", order_by="SourceArticle.published_at"
    )


class SourceArticle(Base):
    __tablename__ = "source_articles"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    url: Mapped[str] = mapped_column(String(1000), index=True)
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)  # M2: gruplama için makale başlığı
    publisher: Mapped[str] = mapped_column(String(200))
    published_at: Mapped[datetime] = mapped_column(DateTime)
    ingested_at: Mapped[datetime] = mapped_column(DateTime)
    source_type: Mapped[str] = mapped_column(String(40))  # primary_filing | company_pr | regulator | wire | news
    # Aynı ajans haberinin kopyalarını bağımsız saymamak için orijinal kaynak
    wire_origin: Mapped[str | None] = mapped_column(String(100), nullable=True)
    claim: Mapped[str | None] = mapped_column(Text, nullable=True)  # kaynağın öne sürdüğü iddia
    contradicts: Mapped[bool] = mapped_column(default=False)
    is_demo: Mapped[bool] = mapped_column(default=False)

    event: Mapped[Event] = relationship(back_populates="sources")


class MergeSuggestion(Base):
    """Otomatik birleştirilmeyen, belirsiz eşleşmeler (insan incelemesi için).

    (event_id, other_event_id) çifti tekildir; gruplama tekrar çalışınca çoğalmaz.
    """

    __tablename__ = "merge_suggestions"
    __table_args__ = (UniqueConstraint("event_id", "other_event_id", name="uq_merge_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)  # makalenin açtığı olay
    other_event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)  # olası eşleşme
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime)
