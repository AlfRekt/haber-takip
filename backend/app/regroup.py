"""M7.3: re-group EXISTING events with today's `grouping.match` rules (same thresholds, no relaxation).

Why: an article whose `event_type` was empty at ingestion opened its own event (match rule 2). A later reclassification
gave it a type, but nothing re-grouped it, so the same news can sit in two events.

Semantics (no data loss):
* Same decision as live ingestion: `grouping.decide` itself (incl. the M7.3 "same news copy" exception) with the newer
  event B as the article and older events as candidates. `attached` → B goes into A; ambiguous → `MergeSuggestion`.
* Target = the event with the lower id (recorded first): links, AI analysis cache and suggestions most likely point at
  it, and it mirrors live ingestion where a later article attaches to the earlier event.
* B is never deleted: its sources move to A (`attached_by_rule=True`), B gets `kind="merged"` (hidden from lists) and a
  row in `event_merges` redirects `#/event/{B}` to A. B's AI analyses stay as history under B's id.
* A: companies/sectors/countries union, tickers via `merge_tickers`, score_inputs key-wise max re-scored by `score`,
  verification by `verify`.
* `event_merges` lives on its own MetaData: app startup / ingestion `create_all` never creates it; only `--apply` does.
"""
from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import SimpleNamespace

from sqlalchemy import JSON, Column, DateTime, Integer, MetaData, Table, select
from sqlalchemy.orm import Session

from .grouping import ArticleCandidate, EventProfile, decide
from .grouping_service import _refresh, merge_tickers
from .models import Event, MergeSuggestion
from .scoring import score
from .verification import verify

MERGED_KIND = "merged"

merge_metadata = MetaData()
event_merges = Table(
    "event_merges", merge_metadata,
    Column("from_event_id", Integer, primary_key=True),
    Column("into_event_id", Integer, nullable=False, index=True),
    Column("merged_at", DateTime, nullable=False),
    Column("reasons", JSON, nullable=False),
    Column("moved_source_ids", JSON, nullable=False),
)


def ensure_merge_schema(eng) -> None:
    """Idempotent, additive (like `db.ensure_columns`). Called only by `regroup_events --apply` and tests."""
    merge_metadata.create_all(eng)


def resolve_event_id(db: Session, event_id: int) -> int:
    """Follows merge redirects; returns the live event id (or the input when it is not a merged event)."""
    seen = set()
    while event_id not in seen:
        seen.add(event_id)
        e = db.get(Event, event_id)
        if e is None or e.kind != MERGED_KIND:
            return event_id
        nxt = db.execute(select(event_merges.c.into_event_id).where(event_merges.c.from_event_id == event_id)).scalar()
        if nxt is None:
            return event_id
        event_id = nxt
    return event_id


@dataclass
class Node:
    """In-memory state of one event during planning (the DB is not touched)."""
    event: Event
    companies: list
    sectors: list
    countries: list
    tickers: list
    score_inputs: dict
    sources: list  # SourceArticle or SimpleNamespace copies (moved ones carry attached_by_rule=True)
    alive: bool = True

    @classmethod
    def of(cls, e: Event) -> "Node":
        return cls(e, list(e.companies or []), list(e.sectors or []), list(e.countries or []), list(e.tickers or []),
                   dict(e.score_inputs or {}), list(e.sources))

    def probe(self) -> ArticleCandidate:
        e, s0 = self.event, self.sources[0]
        return ArticleCandidate(url=s0.url, publisher=s0.publisher, title=e.title, published_at=e.event_date,
                                source_type=s0.source_type, event_type=e.event_type, companies=tuple(self.companies),
                                event_date=e.event_date, summary=e.summary)

    def profile(self) -> EventProfile:
        e = self.event
        return EventProfile(key=e.id, title=e.title, event_type=e.event_type, event_date=e.event_date,
                            companies=tuple(self.companies), text=f"{e.title} {e.summary}",
                            source_types=tuple(s.source_type for s in self.sources),
                            titles=tuple(s.title for s in self.sources if s.title))  # M10.40


def _union(a: list, b: list) -> list:
    return a + [x for x in b if x not in a]


def merged_inputs(a: dict, b: dict) -> dict:
    return {k: max(float(a.get(k, 0.0)), float(b.get(k, 0.0))) for k in a.keys() | b.keys()}


def _moved(s) -> SimpleNamespace:
    return SimpleNamespace(**{k: getattr(s, k) for k in ("id", "publisher", "source_type", "wire_origin", "contradicts",
                                                         "title", "published_at")}, attached_by_rule=True)


@dataclass
class PlannedMerge:
    from_id: int
    into_id: int
    reasons: list[str]


@dataclass
class Plan:
    merges: list[PlannedMerge] = field(default_factory=list)
    uncertain: list[tuple[int, list[int], list[str]]] = field(default_factory=list)  # (newer id, candidate ids, reasons)
    nodes: dict[int, Node] = field(default_factory=dict)  # simulated end state

    def after(self, event_id: int) -> tuple[str, float]:
        """Simulated (verification_status, importance_score) of a target after all merges."""
        n = self.nodes[event_id]
        return verify(n.sources).status, score(n.score_inputs)[0]


def candidates(db: Session) -> list[Event]:
    """Events that take part in grouping: kind=event with at least one source (merged shells are excluded)."""
    return [e for e in db.scalars(select(Event).where(Event.kind == "event").order_by(Event.id)) if e.sources]


def plan(db: Session, hold: frozenset[int] = frozenset()) -> Plan:
    """Runs the live `grouping.decide` for each event (newer one as the article, older ones as candidates) and repeats
    passes until nothing changes, so a second run over the applied result finds nothing (idempotent)."""
    p = Plan(nodes={e.id: Node.of(e) for e in candidates(db)})
    nodes = list(p.nodes.values())
    # M10.40: insanın REDDETTİĞİ öneri çiftleri (#/merges) hiçbir zaman otomatik birleştirilmez — dolaylı yoldan da
    # (A ile B reddedildiyse, A'yı içeren bir olay B'yi içeren bir olayla birleşmez). Bu kararlar kullanıcıya/CEO'ya aittir.
    rejected = {frozenset(r) for r in db.execute(select(MergeSuggestion.event_id, MergeSuggestion.other_event_id)
                                                 .where(MergeSuggestion.status == "rejected")).all()}
    members = {n.event.id: {n.event.id} for n in nodes}

    def vetoed(a_id: int, b_id: int) -> bool:
        return any(frozenset((x, y)) in rejected for x in members[a_id] for y in members[b_id])
    changed = True
    while changed:
        changed, p.uncertain = False, []
        for b in nodes:
            if not b.alive:
                continue
            profiles = [a.profile() for a in nodes
                        if a.alive and a.event.id < b.event.id and a.event.is_demo == b.event.is_demo
                        and not (rejected and vetoed(a.event.id, b.event.id))
                        and a.event.id not in hold]  # bekletilen olay başka olay da ÇEKMEZ (iki yönde dışarıda)
            out = decide(b.probe(), profiles, set())
            if out.action == "attached" and b.event.id in hold:
                # M10.40: kurul/kullanıcı bu olayın OTOMATİK birleşmesini durdurdu; karar #/merges önerisine bırakılır.
                p.uncertain.append((b.event.id, [out.event_key],
                                    ["Kural birleştirirdi; kullanıcı kararına bırakıldı (--hold)."] + out.reasons))
            elif out.action == "attached":
                a = p.nodes[out.event_key]
                a.companies, a.sectors = _union(a.companies, b.companies), _union(a.sectors, b.sectors)
                a.countries = _union(a.countries, b.countries)
                a.tickers = merge_tickers(a.tickers, [(t["ticker"], t["basis"]) for t in b.tickers])
                a.score_inputs = merged_inputs(a.score_inputs, b.score_inputs)
                a.sources = a.sources + [_moved(s) for s in b.sources]
                b.alive, changed = False, True
                members[a.event.id] |= members.pop(b.event.id)
                p.merges.append(PlannedMerge(b.event.id, a.event.id, out.reasons))
            elif out.action == "new_event_uncertain":
                p.uncertain.append((b.event.id, out.suggested_keys, out.reasons))
    return p


def _suggest(db: Session, a: int, b: int, reasons: list, now: datetime) -> bool:
    pair = db.scalar(select(MergeSuggestion.id).where(
        ((MergeSuggestion.event_id == a) & (MergeSuggestion.other_event_id == b))
        | ((MergeSuggestion.event_id == b) & (MergeSuggestion.other_event_id == a))))
    if pair is None:
        db.add(MergeSuggestion(event_id=a, other_event_id=b, reasons=reasons, created_at=now))
    return pair is None


def apply(db: Session, p: Plan, now: datetime | None = None) -> dict:
    """Writes the plan in one transaction. Call `ensure_merge_schema` first. Returns counts."""
    now = now or datetime.now(UTC).replace(tzinfo=None)
    counts = {"merged": 0, "sources_moved": 0, "suggestions_added": 0, "suggestions_repointed": 0, "suggestions_resolved": 0}
    for m in p.merges:
        a, b = db.get(Event, m.into_id), db.get(Event, m.from_id)
        moved = list(b.sources)
        for s in moved:
            s.attached_by_rule = True
            a.sources.append(s)  # re-parents s (not an orphan, so cascade delete-orphan does not fire)
        a.companies, a.sectors = _union(list(a.companies or []), b.companies or []), _union(list(a.sectors or []), b.sectors or [])
        a.countries = _union(list(a.countries or []), b.countries or [])
        if not a.event_type and b.event_type:  # M10.58: the kept event's empty type must not drop the merged one's (#826)
            a.event_type = b.event_type
        a.tickers = merge_tickers(a.tickers, [(t["ticker"], t["basis"]) for t in b.tickers or []])
        a.score_inputs = merged_inputs(a.score_inputs or {}, b.score_inputs or {})
        a.importance_score, a.score_factors = score(a.score_inputs)
        _refresh(a)
        b.kind = MERGED_KIND
        db.flush()
        db.execute(event_merges.insert().values(from_event_id=b.id, into_event_id=a.id, merged_at=now,
                                                reasons=m.reasons, moved_source_ids=[s.id for s in moved]))
        for sug in db.scalars(select(MergeSuggestion).where(
                (MergeSuggestion.event_id == b.id) | (MergeSuggestion.other_event_id == b.id))).all():
            ev, other = (a.id if sug.event_id == b.id else sug.event_id), (a.id if sug.other_event_id == b.id else sug.other_event_id)
            dup = db.scalar(select(MergeSuggestion.id).where(MergeSuggestion.id != sug.id, (
                ((MergeSuggestion.event_id == ev) & (MergeSuggestion.other_event_id == other))
                | ((MergeSuggestion.event_id == other) & (MergeSuggestion.other_event_id == ev)))))
            if ev == other or dup is not None:  # the pair is now one event (or already suggested): resolved
                db.delete(sug)
                counts["suggestions_resolved"] += 1
            else:
                sug.event_id, sug.other_event_id = ev, other
                counts["suggestions_repointed"] += 1
            db.flush()
        counts["merged"] += 1
        counts["sources_moved"] += len(moved)
    for b_id, keys, reasons in p.uncertain:
        for a_id in keys:
            counts["suggestions_added"] += _suggest(db, b_id, a_id, reasons, now)
    db.commit()
    return counts
