from collections import Counter
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_db
from ..models import Event, IndicatorObservation, MergeSuggestion
from ..schemas import RelatedSuggestion
from ..presentation import event_detail, event_summary, source_out
from ..regroup import MERGED_KIND, Plan, PlannedMerge, ensure_merge_schema, resolve_event_id
from ..regroup import apply as regroup_apply
from ..grouping import title_similarity
from ..schemas import (BatchRejectIn, ContinuingEvent, EventDetail, EventSummary, MergeDecisionOut, MergeReviewItem, MergeSuggestionOut, ReportHighlight,
                       ReviewEvent, WeeklyReport)
from ..verification import verify

router = APIRouter(prefix="/api")

CATEGORIES = {"us_tech", "china_tech", "us_energy", "macro", "geopolitics", "regulation"}


VERIFICATION_STATUSES = ("confirmed_by_primary_source", "corroborated", "single_source", "disputed", "unverified")
KINDS = {"event", "document", "indicator", "all"}
# M10.5: önem seviyesi eşikleri arayüzdeki renk ölçeğiyle (frontend/src/labels.ts IMPORTANCE_MEDIUM_MIN=40, IMPORTANCE_HIGH_MIN=55,
# YUVARLANMIŞ puan) tek ölçüttür. Yuvarlama yarımı yukarı olduğu için ham puan sınırları 39.5 ve 54.5'tir: ekrandaki sayı, rengi ve
# filtre her zaman aynı seviyeyi gösterir. (Eski filtre ≥70 / 40–70 idi; gerçek veride ≥70 olay yoktu.) Testler iki tarafı eşler.
IMPORTANCE_MEDIUM_MIN, IMPORTANCE_HIGH_MIN = 40, 55
LEVELS = {"high": (IMPORTANCE_HIGH_MIN - 0.5, None), "medium": (IMPORTANCE_MEDIUM_MIN - 0.5, IMPORTANCE_HIGH_MIN - 0.5),
          "low": (None, IMPORTANCE_MEDIUM_MIN - 0.5)}  # [alt, üst) ham puan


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


def _base_filters(
    category: str | None = Query(None),
    min_score: float = Query(0, ge=0, le=100),
    q: str | None = Query(None, max_length=100),
    date_from: date | None = Query(None, description="Olay tarihi >= (dahil), YYYY-MM-DD"),
    date_to: date | None = Query(None, description="Olay tarihi <= (gün sonu dahil), YYYY-MM-DD"),
    company: str | None = Query(None, max_length=100, description="Şirket adında geçen metin (büyük/küçük harf duyarsız)"),
    level: str | None = Query(None, description="high (yuvarlanmış puan ≥55) | medium (40–54) | low (<40)"),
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
    return EventFilters(category, min_score, q, date_from, date_to, (company or "").strip() or None, level, None, kind)


def get_filters(
    f: EventFilters = Depends(_base_filters),
    demo: bool | None = Query(None, description="true: yalnızca DEMO olaylar; false: yalnızca canlı veri"),
) -> EventFilters:
    f.demo = demo
    return f


def _today() -> date:  # testlerde sabitlenir
    return datetime.now(UTC).date()


@dataclass
class ReportFilters:
    f: EventFilters
    applied: bool  # kullanıcının açık seçimi var mı (varsayılan hafta / önce-canlı sayılmaz)
    period_default: bool


def get_report_filters(
    f: EventFilters = Depends(_base_filters),
    demo: str | None = Query(None, description="true: yalnız DEMO | false: yalnız canlı | all: hepsi | verilmezse: canlı varsa yalnız canlı"),
    period: str | None = Query(None, description="all: tüm tarihler. Tarih verilmezse varsayılan: bugün dahil son 7 gün (UTC)"),
    db: Session = Depends(get_db),
) -> ReportFilters:
    if demo not in (None, "true", "false", "all"):
        raise HTTPException(422, f"Geçersiz veri seçeneği: {demo} (true, false veya all olmalı)")
    if period not in (None, "all"):
        raise HTTPException(422, f"Geçersiz dönem: {period} (yalnızca all)")
    applied = f.applied or demo is not None or period is not None
    if demo is None:  # önce canlı: DB'de canlı kayıt varsa DEMO gizlenir; boş kurulumda DEMO görünür
        f.demo = False if db.scalar(select(Event.id).where(Event.is_demo.is_(False)).limit(1)) is not None else None
    else:
        f.demo = {"true": True, "false": False, "all": None}[demo]
    period_default = period is None and f.date_from is None and f.date_to is None
    if period_default:
        f.date_to = _today()
        f.date_from = f.date_to - timedelta(days=6)
    return ReportFilters(f, applied, period_default)


# M10.49: olay tarihi pencereden en fazla bu kadar gün önce olan olaylar, pencere içinde yeni kaynak alırsa ayrı bölümde görünür.
# Gerekçe (gerçek DB, 2026-12-15): canlı olayların 950 gerçek yayın zamanlı kaynağında yayın ile olay tarihi arası en fazla 5 gün.
# 7 gün = bir önceki rapor haftası; bugünkü veride hiçbir adayı kesmez, aylar önceki bir olayı tek geç kaynakla geri getirmez.
CONTINUING_MAX_DAYS = 7


def _continuing(db: Session, f: EventFilters) -> list[ContinuingEvent]:
    """M10.49: olay tarihi pencereden önceki CONTINUING_MAX_DAYS gün içinde olan ve pencere içinde gerçek yayın zamanlı
    (`published_at_estimated=False`) en az bir kaynağı bulunan olaylar. Sisteme alınma zamanı kullanılmaz: geç toplanan eski
    bir haber "bu hafta haberi sürdü" sayılmamalı. Diğer filtreler aynen uygulanır; hiçbir şey yazılmaz."""
    if f.date_from is None:
        return []
    start = datetime.combine(f.date_from, time.min)
    end = datetime.combine(f.date_to + timedelta(days=1), time.min) if f.date_to else None
    older = replace(f, date_from=f.date_from - timedelta(days=CONTINUING_MAX_DAYS), date_to=f.date_from - timedelta(days=1))
    out = []
    for e in _query(db, older):  # puana göre sıralı
        if e.kind != "event":
            continue
        fresh = [s.published_at for s in e.sources
                 if not s.published_at_estimated and s.published_at >= start and (end is None or s.published_at < end)]
        if fresh:
            out.append(ContinuingEvent(**event_summary(e).model_dump(), sources_in_period=len(fresh), last_source_published_at=max(fresh)))
    return out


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
    else:
        stmt = stmt.where(Event.kind != MERGED_KIND)  # M7.3: merged shells are redirects, not records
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
    requested, event_id = event_id, resolve_event_id(db, event_id)  # M7.3: a merged event redirects to its target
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
    for sug in db.scalars(select(MergeSuggestion).where(((MergeSuggestion.event_id == e.id) | (MergeSuggestion.other_event_id == e.id))
                                                        & (MergeSuggestion.status != "rejected"))):  # M10.10: reddedilen gösterilmez
        other_id = sug.other_event_id if sug.event_id == e.id else sug.event_id
        other = db.scalar(select(Event).options(selectinload(Event.sources)).where(Event.id == other_id))
        if other is not None:
            related.append(RelatedSuggestion(event_id=other.id, title=other.title, source_types=sorted({s.source_type for s in other.sources}),
                                             reasons=list(sug.reasons or [])))
    detail = event_detail(e, prev, related)
    detail.redirected_from = requested if requested != e.id else None
    return detail


@router.get("/report/weekly", response_model=WeeklyReport)
def weekly_report(rf: ReportFilters = Depends(get_report_filters), db: Session = Depends(get_db)):
    f = rf.f
    events = _query(db, f)
    everything = list(db.scalars(select(Event)))  # filtreden bağımsız: DEMO bayrağı ve şirket listesi
    # Banner/özet etiketi görünen olaylara göre; sonuç boşsa DEMO'ya izin veren görünümde tüm veriye göre (uyarı kaybolmasın)
    is_demo = any(e.is_demo for e in events) if events else (f.demo is not False and any(e.is_demo for e in everything))
    companies = sorted({c for e in everything for c in (e.companies or [])})
    noun = {"event": "olay", "document": "resmî belge", "indicator": "gösterge", "all": "kayıt"}[f.kind]
    if events and f.kind in ("document", "indicator"):
        text = (f"{len(events)} {noun} listeleniyor. Bunlar piyasa olayı değil, kaynak kayıtlarıdır; "
                "önem puanı ve olay yorumu içermezler.")
    elif events:
        top = events[0]
        unresolved = sum(1 for e in events if e.verification_status in {"single_source", "disputed", "unverified"})
        text = (
            f"{len(events)} olay izleniyor{' (filtrelenmiş görünüm)' if rf.applied else ''}. "
            f"En yüksek önem puanlı olay: \"{top.title}\" "
            f"({top.importance_score:.0f}/100). {unresolved} olayın doğrulaması henüz zayıf veya tartışmalı."
        )
    elif rf.applied:
        text = f"Seçilen filtrelere uyan {noun} bulunamadı. Filtreleri gevşetmeyi deneyin."
    elif rf.period_default and everything:
        text = f"Bu dönemde {noun} yok. Önceki haftalara veya tüm tarihlere bakabilirsiniz."
    else:
        text = "Henüz olay yok."
    continuing = _continuing(db, f)
    if continuing:
        text += (f" Ayrıca olay tarihi bu dönemden önce olan {len(continuing)} olay bu dönemde yeni kaynak aldı "
                 "(ayrı bölümde; yukarıdaki sayımlara ve öne çıkanlara dahil değil).")
    if is_demo:
        text = "DEMO VERİSİ — gerçek haber değildir. " + text
    ranked = [e for e in events if e.kind == "event"]  # belge/gösterge kayıtları öne çıkarılmaz (puansız kaynak kayıtları)
    return WeeklyReport(
        is_demo=is_demo,
        generated_at=datetime.now(UTC).replace(tzinfo=None),
        executive_summary=text,
        events=[event_summary(e) for e in events],
        available_companies=companies,
        filters_applied=rf.applied,
        period_start=f.date_from,
        period_end=f.date_to,
        period_default=rf.period_default,
        top_events=[ReportHighlight(id=e.id, title=e.title, category=e.category, importance_score=e.importance_score,
                                    verification_status=e.verification_status) for e in ranked[:5]],  # _query zaten puana göre sıralı
        category_counts=dict(Counter(e.category for e in events)),
        verification_counts={s: sum(1 for e in events if e.verification_status == s) for s in VERIFICATION_STATUSES},
        continuing_events=continuing,
    )


@router.get("/grouping/suggestions", response_model=list[MergeSuggestionOut])
def merge_suggestions(db: Session = Depends(get_db)):
    """Otomatik birleştirilmeyen belirsiz eşleşmeler (insan incelemesi için). M10.10: `status` ile (pending/rejected)."""
    return list(db.scalars(select(MergeSuggestion).order_by(MergeSuggestion.id)))


def _reviewable(db: Session, sug: MergeSuggestion) -> tuple[Event, Event] | None:
    """İki taraf da canlı (kind=event, birleşmiş değil) ve aynı DEMO/canlı sınıfındaysa (daha eski, daha yeni)."""
    a, b = db.get(Event, sug.event_id), db.get(Event, sug.other_event_id)
    if a is None or b is None or a.id == b.id or (a.kind or "event") != "event" or (b.kind or "event") != "event":
        return None
    if a.is_demo != b.is_demo or not a.sources or not b.sources:
        return None
    return (a, b) if a.id < b.id else (b, a)


def _review_event(e: Event) -> ReviewEvent:
    return ReviewEvent(**event_summary(e).model_dump(), sources=[source_out(s) for s in e.sources])


def _review_items(db: Session, status: str) -> list[MergeReviewItem]:
    """M10.10/M10.11: verilen durumdaki birleştirilebilir öneriler + kümeler. Hiçbir şey yazmaz."""
    out = []
    for sug in db.scalars(select(MergeSuggestion).where(MergeSuggestion.status == status).order_by(MergeSuggestion.id)):
        pair = _reviewable(db, sug)
        if pair is None:
            continue
        into, other = pair
        v = verify(list(into.sources) + list(other.sources))
        out.append(MergeReviewItem(id=sug.id, reasons=list(sug.reasons or []), created_at=sug.created_at,
                                   into=_review_event(into), other=_review_event(other),
                                   merged_verification_status=v.status, merged_verification_reason=v.reason,
                                   merged_source_count=len(into.sources) + len(other.sources),
                                   current_title_similarity=round(title_similarity(into.title, other.title), 2), status=sug.status))
    # Kümeler: listedeki çiftlerin bağlantılı bileşenleri (union-find). Anahtar = bileşendeki en küçük olay kimliği.
    parent: dict[int, int] = {}

    def find(x: int) -> int:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for it in out:
        ra, rb = find(it.into.id), find(it.other.id)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    members: dict[int, set[int]] = {}
    for it in out:
        for e in (it.into.id, it.other.id):
            members.setdefault(find(e), set()).add(e)
    for it in out:
        root = find(it.into.id)
        it.cluster, it.cluster_event_ids = root, sorted(members[root])
    out.sort(key=lambda it: (it.cluster, it.id))
    return out


@router.get("/grouping/review", response_model=list[MergeReviewItem])
def merge_review(db: Session = Depends(get_db)):
    """M10.10: insan onayı bekleyen öneriler (iki taraf da canlı olay), kümelere göre sıralı. Hiçbir şey yazmaz."""
    return _review_items(db, "pending")


@router.get("/grouping/rejected", response_model=list[MergeReviewItem])
def merge_rejected(db: Session = Depends(get_db)):
    """M10.11: reddedilmiş (geri alınabilir) öneriler. Hiçbir şey yazmaz."""
    return _review_items(db, "rejected")


MAX_BATCH = 200


@router.post("/grouping/suggestions/reject-batch", response_model=list[MergeDecisionOut])
def reject_batch(body: BatchRejectIn, db: Session = Depends(get_db)):
    """M10.11: kullanıcının TEK TEK seçtiği önerileri reddeder. Eşik/ölçüt yoktur. Hepsi ya da hiçbiri: listede bulunmayan
    ya da zaten karara bağlanmış bir kimlik varsa hiçbir şey yazılmaz (409/404). Ret geri alınabilir (`/reopen`)."""
    ids = list(dict.fromkeys(body.ids))
    if not ids or len(ids) > MAX_BATCH:
        raise HTTPException(422, f"1 ile {MAX_BATCH} arasında öneri seçilmeli.")
    sugs = [_pending(db, i) for i in ids]  # biri bile uygun değilse istisna; henüz hiçbir şey değişmedi
    now = datetime.now(UTC).replace(tzinfo=None)
    for s in sugs:
        s.status, s.decided_at = "rejected", now
    db.commit()
    return [MergeDecisionOut(suggestion_id=s.id, decision="rejected") for s in sugs]


@router.post("/grouping/suggestions/{suggestion_id}/reopen", response_model=MergeDecisionOut)
def reopen_suggestion(suggestion_id: int, db: Session = Depends(get_db)):
    """M10.11: reddi geri alır (öneri yeniden incelemeye döner). Birleştirme bu yolla geri alınmaz."""
    sug = db.get(MergeSuggestion, suggestion_id)
    if sug is None:
        raise HTTPException(404, "Öneri bulunamadı.")
    if sug.status != "rejected":
        raise HTTPException(409, f"Yalnız reddedilmiş öneri geri alınabilir (durum: {sug.status}).")
    sug.status, sug.decided_at = "pending", None
    db.commit()
    return MergeDecisionOut(suggestion_id=suggestion_id, decision="reopened")


def _pending(db: Session, suggestion_id: int) -> MergeSuggestion:
    sug = db.get(MergeSuggestion, suggestion_id)
    if sug is None:
        raise HTTPException(404, "Öneri bulunamadı (birleştirilmiş ya da hiç olmamış olabilir).")
    if sug.status != "pending":
        raise HTTPException(409, f"Öneri zaten karara bağlanmış: {sug.status}.")
    return sug


@router.post("/grouping/suggestions/{suggestion_id}/merge", response_model=MergeDecisionOut)
def approve_merge(suggestion_id: int, db: Session = Depends(get_db)):
    """M10.10: kullanıcı onayıyla iki olayı birleştirir (M7.3 `regroup.apply` ile aynı yol). Hiçbir kayıt silinmez:
    yeni olayın kaynakları eski olaya taşınır, yeni olay `merged` olur ve `event_merges` yönlendirmesi yazılır."""
    sug = _pending(db, suggestion_id)
    pair = _reviewable(db, sug)
    if pair is None:
        raise HTTPException(409, "Bu öneri artık birleştirilemez (taraflardan biri olay değil, birleşmiş ya da DEMO/canlı farklı).")
    into, other = pair
    reasons = ["Kullanıcı onayıyla birleştirildi (inceleme ekranı)."] + list(sug.reasons or [])
    ensure_merge_schema(db.get_bind())
    regroup_apply(db, Plan(merges=[PlannedMerge(from_id=other.id, into_id=into.id, reasons=reasons)]))
    return MergeDecisionOut(suggestion_id=suggestion_id, decision="merged", into_event_id=into.id, from_event_id=other.id)


@router.post("/grouping/suggestions/{suggestion_id}/reject", response_model=MergeDecisionOut)
def reject_merge(suggestion_id: int, db: Session = Depends(get_db)):
    """M10.10: öneriyi reddeder; kayıt silinmez (aynı çift gruplamada yeniden önerilmez), olaylar ayrı kalır."""
    sug = _pending(db, suggestion_id)
    sug.status, sug.decided_at = "rejected", datetime.now(UTC).replace(tzinfo=None)
    db.commit()
    return MergeDecisionOut(suggestion_id=suggestion_id, decision="rejected")
