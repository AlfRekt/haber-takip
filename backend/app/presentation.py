"""Depolanan değerleri API'de DÜRÜST anlamlarıyla sunar (tarih anlamları, doğrulama kapsamı).

Saklanan `published_at` bazı sağlayıcılarda gerçek yayın zamanı DEĞİLDİR (EIA: alınma zamanı, GDELT: ilk görülme).
API bu değeri `published_at` olarak sunmaz: `published_at=None` döner; GDELT için ilk görülme zamanı
`first_seen_at` alanındadır. Alınma zamanı her zaman ayrıca `ingested_at` olarak sunulur.
"""
from datetime import datetime, time

from .indicators import to_decimal
from .ingestion.classify import TOPIC_LABELS, topic_for
from .models import Event, IndicatorObservation, SourceArticle
from .schemas import DerivedChange, EventDetail, EventSummary, ObservationOut, RevisionOut, SourceOut
from .verification import PRIMARY_TYPES, verify

FIRST_SEEN_PROVIDERS = {"gdelt"}  # saklanan zaman "ilk görülme" olan sağlayıcılar


def is_date_only(dt: datetime) -> bool:
    """Kaynakta yalnızca tarih varsa depolama UTC gece yarısıdır (00:00:00). Gerçek bir zaman damgasının
    tam gece yarısı olması pratikte olası değildir; bu varsayım belgelenmiştir."""
    return dt.time() == time.min


def source_out(s: SourceArticle) -> SourceOut:
    real = not s.published_at_estimated
    first_seen = s.published_at if (not real and s.provider in FIRST_SEEN_PROVIDERS) else None
    return SourceOut(
        id=s.id, url=s.url, title=s.title, publisher=s.publisher,
        published_at=s.published_at if real else None, first_seen_at=first_seen,
        ingested_at=s.ingested_at, source_type=s.source_type, wire_origin=s.wire_origin, claim=s.claim,
        contradicts=s.contradicts, is_demo=s.is_demo, provider=s.provider,
        published_at_estimated=s.published_at_estimated,
    )


def event_date_basis(e: Event) -> str:
    """M10.9: olay tarihinin dayanağı. Haber adaptörleri olay tarihi vermez (`event_date=None`); grup motoru o zaman yayın
    zamanını kullanır (grouping_service: `a.event_date or a.published_at`). Bu yüzden olay tarihi bir kaynağın saklanan
    zamanına EŞİTSE dayanak o zamandır; değilse kaynak ayrı bir olay tarihi vermiştir (ör. SEC 8-K rapor tarihi)."""
    if (e.kind or "event") == "indicator":
        return "period"
    same = [s for s in e.sources if s.published_at == e.event_date]
    if not same:
        return "event"
    return "publication" if any(not s.published_at_estimated for s in same) else "first_seen"


def _revision_count(e: Event) -> int:
    o = e.observation
    return max(0, len(o.revisions) - 1) if o is not None else 0


def event_summary(e: Event) -> EventSummary:
    real = [s.published_at for s in e.sources if not s.published_at_estimated]
    summary = e.summary
    o = e.observation
    if o is not None and _revision_count(e):
        # Saklanan özet İLK alınan değerin anlık görüntüsüdür ve değiştirilmez; revize olduğu açıkça eklenir.
        summary += (f" [Revize edildi: güncel değer {o.value_text} {o.units or ''}; ilk alınan değer "
                    f"{o.revisions[0].value_text} {o.revisions[0].units or ''}; {_revision_count(e)} revizyon.]").replace("  ", " ")
    ingested = [s.ingested_at for s in e.sources if s.ingested_at is not None]
    return EventSummary(
        id=e.id, title=e.title, summary=summary, category=e.category, event_type=e.event_type,
        event_date=e.event_date, event_date_precision="date" if is_date_only(e.event_date) else "datetime",
        event_date_basis=event_date_basis(e),
        published_at=min(real) if real else None,
        source_last_ingested_at=max(ingested) if ingested else None,  # YALNIZCA SourceArticle.ingested_at; yayın/olay tarihinden türetilmez
        companies=e.companies or [], sectors=e.sectors or [], countries=e.countries or [],
        importance_score=e.importance_score, verification_status=e.verification_status,
        source_count=len(e.sources), is_demo=e.is_demo, kind=e.kind or "event",
        revision_count=_revision_count(e),
        topic=topic_for(e.event_type), topic_label=TOPIC_LABELS[topic_for(e.event_type)],
    )


def observation_out(o: IndicatorObservation, prev: IndicatorObservation | None) -> ObservationOut:
    first = o.revisions[0] if o.revisions else None
    derived = None
    cur, pv = to_decimal(o.value_text), (to_decimal(prev.value_text) if prev is not None else None)
    # Birimi geçmişte değişmiş (data_quality != ok) bir gözlemin değeri ölçek açısından güvenilmez: fark hesaplanmaz.
    if (prev is not None and cur is not None and pv is not None and o.units and o.units == prev.units
            and o.data_quality == "ok" and prev.data_quality == "ok"):
        derived = DerivedChange(
            value=f"{cur - pv:+}", units=o.units, vs_period=prev.period,
            formula=f"{o.period:%Y-%m-%d} güncel değeri − {prev.period:%Y-%m-%d} güncel değeri = {o.value_text} − {prev.value_text}",
        )
    return ObservationOut(
        series_id=o.series_id, period=o.period, units=o.units, current_value=o.value_text,
        first_value=first.value_text if first else o.value_text, first_units=first.units if first else o.units,
        first_seen_at=o.first_seen_at, last_checked_at=o.last_checked_at, last_changed_at=o.last_changed_at,
        data_quality=o.data_quality, last_check_issue=o.last_check_issue,
        revision_count=max(0, len(o.revisions) - 1), source_ref=o.source_ref,
        revisions=[RevisionOut(
            seq=r.seq, detected_at=r.detected_at, value=r.value_text, units=r.units,
            previous_value=r.previous_value_text, previous_units=r.previous_units, change_kind=r.change_kind,
            difference=r.difference_text, data_quality=r.data_quality) for r in o.revisions],
        derived_weekly_change=derived,
    )


def event_detail(e: Event, prev_observation: IndicatorObservation | None = None, suggestions: list | None = None) -> EventDetail:
    v = verify(e.sources)
    return EventDetail(
        **event_summary(e).model_dump(),
        why_it_matters=e.why_it_matters, market_impact=e.market_impact,
        score_factors=e.score_factors or [], verification_reason=e.verification_reason,
        verification_scope=v.scope,
        has_primary_document=any(s.source_type in PRIMARY_TYPES for s in e.sources),
        observation=observation_out(e.observation, prev_observation) if e.observation is not None else None,
        classification_note=e.classification_note, related_suggestions=suggestions or [],
        sources=[source_out(s) for s in e.sources],
    )
