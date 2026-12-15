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
from .headline import retitle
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
            source_types=tuple(s.source_type for s in e.sources),
            titles=tuple(s.title for s in e.sources if s.title),  # M10.40
        )
        for e in db.scalars(select(Event).where(Event.kind == "event"))  # belge/gösterge kayıtları eşleşmeye girmez
    ]


def _known_urls(db: Session) -> set[str]:
    rows = db.execute(select(SourceArticle.url).where(SourceArticle.url_is_identity.is_(True)))
    return {canonical_url(u) for (u,) in rows}


def _known_ids(db: Session) -> set[str]:
    rows = db.execute(
        select(SourceArticle.provider, SourceArticle.external_id).where(SourceArticle.external_id.is_not(None))
    )
    return {f"{p}:{e}" for p, e in rows if p}


def _source_from(a: ArticleCandidate, now: datetime, attached_by_rule: bool = False) -> SourceArticle:
    return SourceArticle(
        url=a.url, title=a.title, publisher=a.publisher, published_at=a.published_at,
        ingested_at=now, source_type=a.source_type, wire_origin=a.wire_origin,
        claim=a.claim, contradicts=False, is_demo=a.is_demo, provider=a.provider,
        external_id=a.external_id, published_at_estimated=a.published_at_estimated,
        url_is_identity=a.url_is_identity, attached_by_rule=attached_by_rule,
    )


def merge_tickers(current: list | None, new) -> list[dict]:
    """M5.6: union of {ticker, basis} entries, unique and sorted (idempotent)."""
    pairs = {(t["ticker"], t["basis"]) for t in current or []} | {(t, b) for t, b in new}
    return [{"ticker": t, "basis": b} for t, b in sorted(pairs)]


def _refresh(event: Event) -> None:
    v = verify(event.sources)
    event.verification_status, event.verification_reason = v.status, v.reason
    event.published_at = min(s.published_at for s in event.sources)
    retitle(event)  # M10.43: kaynak eklenince/birleşince başlık en güçlü kaynaktan (puan/tür değişmez)


def apply_grouping(
    db: Session, articles: list[ArticleCandidate], now: datetime | None = None
) -> list[tuple[ArticleCandidate, GroupingOutcome]]:
    now = now or datetime.now(UTC).replace(tzinfo=None)
    results: list[tuple[ArticleCandidate, GroupingOutcome]] = []

    for a in articles:
        # Her makaleden önce yeniden okunur: aynı partideki önceki makalelerin açtığı olaylar görünür.
        # Yalnızca olay adayları mevcut olaylarla eşleştirilebilir; belge/gösterge kayıtları yalnızca tekrar kontrolünden geçer.
        profiles = _profiles(db) if a.kind == "event" else []
        out = decide(a, profiles, _known_urls(db), _known_ids(db))

        if out.action == "attached":
            event = db.get(Event, out.event_key)
            event.sources.append(_source_from(a, now, attached_by_rule=True))
            if a.tickers:
                event.tickers = merge_tickers(event.tickers, a.tickers)
            _refresh(event)
        elif out.action in ("new_event", "new_event_uncertain"):
            slug = "auto-" + hashlib.sha1((a.identity_key or canonical_url(a.url)).encode()).hexdigest()[:12]
            event = Event(
                slug=slug, title=a.title, summary=a.summary or a.claim or a.title,
                category=a.category, event_type=a.event_type,
                event_date=a.event_date or a.published_at, published_at=a.published_at,
                companies=list(a.companies), tickers=merge_tickers([], a.tickers), sectors=list(a.sectors), countries=list(a.countries),
                why_it_matters="", market_impact="",  # analiz katmanı henüz yok (M3)
                score_inputs=dict(a.score_inputs), is_demo=a.is_demo, kind=a.kind,
                classification_note=a.classification_note,
            )
            event.sources.append(_source_from(a, now))
            event.importance_score, event.score_factors = score(a.score_inputs)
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


def generate_suggestions(db: Session, now: datetime | None = None) -> int:
    """MEVCUT olaylar arasında farklı kaynak ailelerinden (şirket açıklaması ↔ bağımsız haber ↔ resmî belge) olası aynı
    olayları bulup ilişkilendirme ÖNERİSİ yazar. Hiçbir kaydı birleştirmez/silmez/değiştirmez; çift başına tekil."""
    from .grouping import ArticleCandidate as _A, match

    now = now or datetime.now(UTC).replace(tzinfo=None)
    events = list(db.scalars(select(Event).where(Event.kind == "event")))
    created = 0
    for b in events:
        if not b.sources:
            continue
        s0 = b.sources[0]
        probe = _A(url=s0.url, publisher=s0.publisher, title=b.title, published_at=b.event_date, source_type=s0.source_type,
                   event_type=b.event_type, companies=tuple(b.companies or ()), event_date=b.event_date)
        for a in events:
            if a.id >= b.id or not a.sources:
                continue
            profile = EventProfile(key=a.id, title=a.title, event_type=a.event_type, event_date=a.event_date,
                                   companies=tuple(a.companies or ()), text=f"{a.title} {a.summary}",
                                   source_types=tuple(s.source_type for s in a.sources))
            res = match(probe, profile)
            if res.decision != "uncertain" or not any("Farklı kaynak ailesi" in r for r in res.reasons):
                continue
            pair = db.scalar(select(MergeSuggestion.id).where(
                ((MergeSuggestion.event_id == b.id) & (MergeSuggestion.other_event_id == a.id))
                | ((MergeSuggestion.event_id == a.id) & (MergeSuggestion.other_event_id == b.id))))
            if pair is None:
                db.add(MergeSuggestion(event_id=b.id, other_event_id=a.id, reasons=res.reasons, created_at=now))
                created += 1
    db.commit()
    return created
