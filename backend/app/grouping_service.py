"""Gruplama kararlarını veritabanına uygular (karar mantığı grouping.py içindedir).

İdempotenttir: aynı makale (kanonik URL) ikinci kez gelirse hiçbir kayıt üretilmez;
belirsiz eşleşme çiftleri (MergeSuggestion) tekildir.
Makaleler her zaman ayrı `SourceArticle` kayıtları olarak korunur.
"""
import hashlib
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from .grouping import ArticleCandidate, EventProfile, GroupingOutcome, canonical_url, decide
from .models import Event, MergeSuggestion, SourceArticle
from .scoring import score
from .verification import verify


def _profiles(db: Session) -> list[EventProfile]:
    return [
        EventProfile(
            key=e.id,
            title=e.title,
            event_type=e.event_type,
            event_date=e.event_date,
            companies=tuple(e.companies or ()),
            text=f"{e.title} {e.summary}",
        )
        for e in db.scalars(select(Event))
    ]


def _known_urls(db: Session) -> set[str]:
    return {canonical_url(u) for u in db.scalars(select(SourceArticle.url))}


def _source_from(a: ArticleCandidate, now: datetime) -> SourceArticle:
    return SourceArticle(
        url=a.url, title=a.title, publisher=a.publisher, published_at=a.published_at,
        ingested_at=now, source_type=a.source_type, wire_origin=a.wire_origin,
        claim=a.claim, contradicts=False, is_demo=a.is_demo,
    )


def _refresh(event: Event) -> None:
    v = verify(event.sources)
    event.verification_status, event.verification_reason = v.status, v.reason
    event.published_at = min(s.published_at for s in event.sources)


def apply_grouping(
    db: Session, articles: list[ArticleCandidate], now: datetime | None = None
) -> list[tuple[ArticleCandidate, GroupingOutcome]]:
    now = now or datetime.now(UTC).replace(tzinfo=None)
    results: list[tuple[ArticleCandidate, GroupingOutcome]] = []

    for a in articles:
        # Her makaleden önce yeniden okunur: aynı partideki önceki makalelerin açtığı olaylar görünür.
        out = decide(a, _profiles(db), _known_urls(db))

        if out.action == "attached":
            event = db.get(Event, out.event_key)
            event.sources.append(_source_from(a, now))
            _refresh(event)
        elif out.action in ("new_event", "new_event_uncertain"):
            slug = "auto-" + hashlib.sha1(canonical_url(a.url).encode()).hexdigest()[:12]
            event = Event(
                slug=slug, title=a.title, summary=a.summary or a.claim or a.title,
                category=a.category, event_type=a.event_type,
                event_date=a.event_date or a.published_at, published_at=a.published_at,
                companies=list(a.companies), sectors=[], countries=[],
                why_it_matters="", market_impact="",  # analiz katmanı henüz yok (M3)
                score_inputs={}, is_demo=a.is_demo,
            )
            event.sources.append(_source_from(a, now))
            event.importance_score, event.score_factors = score({})
            _refresh(event)
            db.add(event)
            db.flush()
            for other in out.suggested_keys:
                exists = db.scalar(
                    select(MergeSuggestion.id).where(
                        MergeSuggestion.event_id == event.id,
                        MergeSuggestion.other_event_id == other,
                    )
                )
                if exists is None:
                    db.add(MergeSuggestion(event_id=event.id, other_event_id=other,
                                           reasons=out.reasons, created_at=now))
        db.flush()
        results.append((a, out))

    db.commit()
    return results
