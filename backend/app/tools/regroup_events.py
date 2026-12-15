"""M7.3: re-group existing events with today's grouping rules (see `app/regroup.py`).

    python -m app.tools.regroup_events                 # dry run (default): measurements + plan, writes nothing
    python -m app.tools.regroup_events --apply         # backs up the SQLite DB, creates `event_merges`, merges
    python -m app.tools.regroup_events --db PATH       # another SQLite file (e.g. a copy)

Only `merge` decisions are applied; `uncertain` ones become `MergeSuggestion`. No threshold is relaxed. The dry run
opens the database read-only (SQLite `mode=ro`), so it cannot write even by accident.
"""
import argparse
import os
import re
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from ..grouping import DATE_WINDOW_DAYS, MatchResult, match, source_family, title_similarity
from ..models import Event
from ..regroup import Node, Plan, apply, candidates, ensure_merge_schema, plan
from ..verification import verify
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite

PREVENTION_TITLE_SIM = 0.9  # item 5: measured only, NOT used by ingestion

_CATEGORIES = [("Ortak şirket", "ortak şirket yok"), ("Farklı kaynak ailesi", "farklı kaynak ailesi"),
               ("Olay türü bilinmiyor", "tür boş"), ("Olay türü farklı", "tür farklı"),
               ("Olay tarihleri", "tarih penceresi dışı"), ("Sayısal bilgiler çelişiyor", "sayı çelişkisi")]


def category(r: MatchResult) -> str:
    if r.decision != "separate":
        return r.decision
    return next((label for key, label in _CATEGORIES if key in r.reasons[-1]), "diğer")


def norm_title(t: str) -> str:
    return re.sub(r"\W+", " ", t.casefold()).strip()


def _pairs(p: Plan, live_only: bool = True):
    nodes = [n for n in p.nodes.values() if not (live_only and n.event.is_demo)]
    for b in nodes:
        for a in nodes:
            if a.event.id < b.event.id and a.event.is_demo == b.event.is_demo:
                yield a, b


def measure(db: Session, hold: frozenset[int] = frozenset()) -> dict:
    """Read-only measurements on the CURRENT state (pairwise, today's types), live events only."""
    p = plan(db, hold)  # in-memory only
    fresh = Plan(nodes={e.id: Node.of(e) for e in candidates(db)})
    same_title, pair_cats, merge_pairs, uncertain_pairs, prevention = [], Counter(), [], [], []
    groups: dict[str, list[Event]] = {}
    for n in fresh.nodes.values():
        if not n.event.is_demo:
            groups.setdefault(norm_title(n.event.title), []).append(n.event)
    for a, b in _pairs(fresh):
        r = match(b.probe(), a.profile())
        c = category(r)
        if c != "ortak şirket yok":
            pair_cats[c] += 1
        if r.decision == "merge":
            merge_pairs.append((a.event, b.event, r))
        elif r.decision == "uncertain":
            uncertain_pairs.append((a.event, b.event, r))
        if norm_title(a.event.title) == norm_title(b.event.title):
            same_title.append((a.event, b.event, c, r))
        # item 5: type unknown + same family + shared company + date window + title sim >= 0.9
        fam_a = {source_family(s.source_type) for s in a.sources}
        gap = abs((a.event.event_date - b.event.event_date).total_seconds()) / 86400
        sim = title_similarity(a.event.title, b.event.title)
        shared = c != "ortak şirket yok"
        if shared and source_family(b.sources[0].source_type) in fam_a and gap <= DATE_WINDOW_DAYS and sim >= PREVENTION_TITLE_SIM:
            prevention.append((a.event, b.event, c, sim, gap))
    reverify = Counter((e.verification_status, verify(e.sources).status) for e in candidates(db)
                       if not e.is_demo and verify(e.sources).status != e.verification_status)
    return {"plan": p, "groups": {k: v for k, v in groups.items() if len(v) > 1}, "same_title": same_title,
            "pair_cats": pair_cats, "merge_pairs": merge_pairs, "uncertain_pairs": uncertain_pairs,
            "prevention": prevention, "reverify": reverify}


def default_top5(db: Session, p: Plan | None, today) -> list[tuple[int, str, float, str]]:
    """M7.0 default weekly report top 5 (live first, last 7 days incl. today UTC, kind=event, score desc, date desc).
    With `p`: the simulated state after the plan's merges."""
    start, end = datetime.combine(today - timedelta(days=6), datetime.min.time()), datetime.combine(today + timedelta(days=1), datetime.min.time())
    dead = {m.from_id for m in p.merges} if p else set()
    targets = {m.into_id for m in p.merges} if p else set()
    has_live = db.scalar(select(Event.id).where(Event.is_demo.is_(False)).limit(1)) is not None
    rows = []
    for e in db.scalars(select(Event).where(Event.kind == "event", Event.event_date >= start, Event.event_date < end)):
        if e.id in dead or (has_live and e.is_demo):
            continue
        status, sc = p.after(e.id) if e.id in targets else (e.verification_status, e.importance_score)
        rows.append((sc, e.event_date, e.id, e.title, status))
    rows.sort(key=lambda r: (-r[0], -r[1].timestamp()))
    return [(i, t, sc, st) for sc, _, i, t, st in rows[:5]]


def _short(t: str, n: int = 70) -> str:
    return t if len(t) <= n else t[: n - 1] + "…"


def report(db: Session, today, hold: frozenset[int] = frozenset()) -> str:
    m = measure(db, hold)
    p: Plan = m["plan"]
    out = [f"Canlı olay (kind=event, kaynaklı): {sum(1 for n in p.nodes.values() if not n.event.is_demo)}"]
    out.append(f"\n(a) Birebir aynı normalize başlıklı grup: {len(m['groups'])} grup, "
               f"{sum(len(v) for v in m['groups'].values())} olay")
    for a, b, c, _ in m["same_title"]:
        out.append(f"   #{a.id} ↔ #{b.id} [{c}] {_short(a.title)}")
    out.append(f"\n(b) Bugünkü match() ile `merge` çifti: {len(m['merge_pairs'])}")
    for a, b, _ in m["merge_pairs"]:
        out.append(f"   #{a.id} ← #{b.id} {_short(b.title)}")
    out.append(f"(c) `uncertain` çifti: {len(m['uncertain_pairs'])}")
    for a, b, r in m["uncertain_pairs"][:15]:
        out.append(f"   #{a.id} ? #{b.id} {_short(b.title, 50)} | {r.reasons[-1][:110]}")
    out.append("Ortak şirketli çiftlerin karar/ayrı kalma nedeni kırılımı: "
               + ", ".join(f"{k}={v}" for k, v in m["pair_cats"].most_common()))

    out.append(f"\nPLAN (grouping.decide + kopya istisnası, sabit nokta): {len(p.merges)} birleştirme, {len(p.uncertain)} belirsiz olay")
    clusters: dict[int, list[int]] = {}
    for mg in p.merges:
        clusters.setdefault(mg.into_id, []).append(mg.from_id)
    for into, froms in clusters.items():
        a = p.nodes[into].event
        status, sc = p.after(into)
        pubs = sorted({s.publisher for s in p.nodes[into].sources})
        out.append(f" * hedef #{into} ← {', '.join('#' + str(f) for f in froms)} | {_short(a.title)}")
        out.append(f"     yayıncılar: {', '.join(pubs)}")
        out.append(f"     doğrulama {a.verification_status} → {status}; puan {a.importance_score} → {sc}")
        for mg in p.merges:
            if mg.into_id == into:
                out.append(f"     gerekçe #{mg.from_id}: {' '.join(mg.reasons)}")
        out.append(f"     yeni doğrulama gerekçesi: {verify(p.nodes[into].sources).reason}")
    for b_id, keys, _ in p.uncertain:
        out.append(f" ⚠ #{b_id} birleştirilmez (öneri): " + ", ".join(f"#{a}" for a in keys))

    out.append(f"\nMadde 4: güncel verify() ile durumu değişecek canlı olay: {sum(m['reverify'].values())} "
               + str(dict(m["reverify"])))
    out.append(f"\nMadde 5 (ikili ölçüm; kopya istisnası artık decide() içinde): tür bilinmiyor/aile/şirket/tarih/benzerlik>={PREVENTION_TITLE_SIM} kuralına uyan çift: "
               f"{len(m['prevention'])}; bugün türü boş olduğu için ayrı kalan: {sum(1 for x in m['prevention'] if x[2] == 'tür boş')}")
    for a, b, c, sim, gap in m["prevention"]:
        out.append(f"   #{a.id} ↔ #{b.id} [{c}] benzerlik {sim:.2f}, {gap:.1f} gün | {_short(a.title, 60)}")

    out.append(f"\nM7.0 varsayılan rapor ilk 5 (bugün={today}):")
    before, after = default_top5(db, None, today), default_top5(db, p, today)
    for label, rows in (("ÖNCE", before), ("SONRA", after)):
        out.append(f"  {label}:")
        out += [f"    #{i} {sc:>5} {st:<28} {_short(t, 60)}" for i, t, sc, st in rows]
    return "\n".join(out)


def main(argv=None) -> int:
    from ..config import settings

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="write merges (after a DB backup)")
    ap.add_argument("--db", help="SQLite file path (default: DATABASE_URL)")
    ap.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_DIR)
    ap.add_argument("--hold", type=int, action="append", default=[], metavar="EVENT_ID",
                    help="M10.40: keep this event out of automatic merging in both directions; if the rule would merge it, a suggestion is recorded instead (repeatable)")
    args = ap.parse_args(argv)
    hold = frozenset(args.hold)

    if args.db:
        if not os.path.isfile(args.db):
            ap.error(f"veritabanı dosyası yok: {args.db}")
        path = args.db
    elif settings.database_url.startswith("sqlite:///"):
        path = settings.database_url.removeprefix("sqlite:///")
    else:
        raise SystemExit("Only SQLite is supported by this tool for now.")
    if args.apply:
        print("Yedek:", backup_sqlite(path, args.backup_dir, "pre-m73-regroup"))
        engine = create_engine(f"sqlite:///{path}")
        ensure_merge_schema(engine)
    else:  # read-only connection: the dry run physically cannot write
        engine = create_engine("sqlite://", creator=lambda: __import__("sqlite3").connect(
            f"file:{Path(path).resolve().as_posix()}?mode=ro", uri=True))
    today = datetime.now(UTC).date()
    with sessionmaker(bind=engine, autoflush=False)() as db:
        print(report(db, today, hold))
        if args.apply:
            print("\nYazıldı:", apply(db, plan(db, hold)))
        else:
            print("\nKuru çalıştırma: hiçbir şey yazılmadı (--apply ile yazılır).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
