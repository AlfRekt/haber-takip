"""M10.37: atlanmış ham kayıtları güncel kurallarla yeniden değerlendirme aracı. Ağsız; geçici SQLite."""
from datetime import datetime

from sqlalchemy import select

from app.ingestion.npr_rss import FEEDS, NprRssAdapter
from app.models import Event, RawRecord as RawRow
from app.tools.renormalize_skipped import apply, plan

FEED = next(f for f in FEEDS if f.key == "npr_business")
SINCE = datetime(2026, 12, 1)
MINE = ["Fed raises interest rates as inflation stays high", "Tesla and SpaceX call off a merger"]  # fixture'da demo olaylar da var


def _raw(db, pid, title, normalized=False):
    db.add(RawRow(provider="npr", provider_id=pid, fetched_at=datetime(2026, 12, 8), normalized=normalized,
                  note=None if normalized else "piyasa ilgisi belirsiz: eski kural",
                  payload={"feed": FEED.key, "title": title, "link": f"https://www.npr.org/2026/12/08/{pid}/x",
                           "guid": pid, "pub_date": "Mon, 08 Dec 2026 10:00:00 -0500", "creator": "NPR Staff"}))
    db.flush()


def test_skipped_records_become_events_once_and_others_keep_fresh_reason(db):
    _raw(db, "a", "Tesla and SpaceX call off a merger")          # Tesla artık izleniyor + iptal kuralı
    _raw(db, "b", "Fed raises interest rates as inflation stays high")  # makro kural
    _raw(db, "c", "Inside a tech rehab center")                  # hâlâ kapsam dışı
    _raw(db, "d", "Already processed headline", normalized=True)  # dokunulmaz
    db.commit()
    adapter = NprRssAdapter(True, None, feeds=[FEED])

    planned = plan(db, adapter, SINCE)
    assert sorted(r.provider_id for r, _, _ in planned) == ["a", "b", "c"]
    assert sorted(r.provider_id for r, c, _ in planned if c is not None) == ["a", "b"]

    stats = apply(db, planned)
    assert stats["new_events"] == 2 and stats["still_skipped"] == 1
    titles = sorted(e.title for e in db.scalars(select(Event).where(Event.title.in_(MINE))).all())
    assert titles == sorted(MINE)
    c = db.scalar(select(RawRow).where(RawRow.provider_id == "c"))
    assert not c.normalized and c.note.startswith("piyasa ilgisi belirsiz: izlenen şirket")  # güncel gerekçe

    # idempotent: ikinci çalıştırma yeni olay üretmez
    again = plan(db, adapter, SINCE)
    assert [r.provider_id for r, _, _ in again] == ["c"]
    assert apply(db, again)["new_events"] == 0
    assert len(db.scalars(select(Event).where(Event.title.in_(MINE))).all()) == 2


def test_dry_run_plan_writes_nothing(db):
    _raw(db, "a", "Tesla and SpaceX call off a merger")
    db.commit()
    plan(db, NprRssAdapter(True, None, feeds=[FEED]), SINCE)
    db.rollback()
    assert db.scalars(select(Event).where(Event.title.in_(MINE))).all() == []
    assert db.scalar(select(RawRow)).normalized is False
