"""M10.43: olay başlığı en güçlü kaynaktan (saf kural + birleştirme yolu + geriye dönük araç)."""
import shutil
from datetime import datetime, timedelta
from types import SimpleNamespace as S

from app.headline import best_source, retitle
from app.models import Event, SourceArticle
from app.regroup import Plan, PlannedMerge, apply, ensure_merge_schema
from app.scoring import score
from app.tools import retitle_events

D = datetime(2026, 12, 3, 10, 0)


def src(title, stype="news_aggregated", h=0, id=0, contradicts=False):
    return S(title=title, source_type=stype, published_at=D + timedelta(hours=h), id=id, contradicts=contradicts)


def test_tier_beats_time_and_commentary_falls_back():
    agg = src("Kurgu Senate grilling turned to gossip", h=-5, id=1)
    news = src("Kurgu CEO testifies to Senate committee", "news", h=2, id=2)
    pr = src("Kurgu announces results", "company_pr", h=9, id=3)
    assert best_source([agg, news]) is news
    assert best_source([agg, news, pr]) is pr
    opinion = src("Should you buy Kurgu stock now?", "news", h=-9, id=4)
    assert best_source([opinion, news]) is news  # same tier: commentary pattern falls back (classify.py rules)
    assert best_source([src("A", h=3, id=5), src("B", h=1, id=6)]).title == "B"  # then earliest


def test_no_lateral_change_contradicting_and_empty_titles_skipped():
    cur, earlier = src("Current aggregator title", h=5, id=1), src("Earlier aggregator title", h=0, id=2)
    assert best_source([cur, earlier], "Current aggregator title") is cur  # same strength: keep current
    assert best_source([src("", "company_pr"), src("Disputed", "news", contradicts=True), cur]) is cur
    assert best_source([]) is None


def test_retitle_updates_repeated_summary_only():
    e = S(title="Gossip", summary="Gossip", sources=[src("Gossip", id=1), src("Testifies", "news", id=2)])
    assert retitle(e) and (e.title, e.summary) == ("Testifies", "Testifies")
    e2 = S(title="Gossip", summary="Real summary from source.", sources=e.sources)
    assert retitle(e2) and e2.summary == "Real summary from source."
    assert not retitle(e)  # idempotent


def _event(db, title, stype, h, demo=False):
    t = D + timedelta(hours=h)
    e = Event(slug=f"m1043-{title[:12]}-{h}", title=title, summary=title, category="us_tech", event_type="lawsuit",
              event_date=t, published_at=t, companies=["Kurgu"], tickers=[], sectors=[], countries=[],
              why_it_matters="", market_impact="", score_inputs={"novelty": 0.5}, is_demo=demo, kind="event")
    e.sources.append(SourceArticle(url=f"https://demo.example/{h}/{stype}", title=title, publisher=f"P{h}", published_at=t,
                                   ingested_at=t, source_type=stype, is_demo=demo))
    e.importance_score, e.score_factors = score(e.score_inputs)
    e.verification_status, e.verification_reason = "single_source", "test"
    db.add(e)
    db.flush()
    return e


def test_merge_path_retitles_without_touching_type_or_score_rules(session_factory):
    ensure_merge_schema(session_factory.kw["bind"])
    with session_factory() as db:
        a = _event(db, "Kurgu gossip at Senate", "news_aggregated", 0)
        b = _event(db, "Kurgu CEO testifies to Senate", "news", 3)
        db.commit()
        apply(db, Plan(merges=[PlannedMerge(from_id=b.id, into_id=a.id, reasons=["test"])]))  # = #/merges endpoint path
        a = db.get(Event, a.id)
        assert (a.title, a.summary, a.event_type) == ("Kurgu CEO testifies to Senate",) * 2 + ("lawsuit",)
        assert a.importance_score == score({"novelty": 0.5})[0]


def test_backfill_dry_run_readonly_apply_idempotent(session_factory, tmp_path, capsys):
    with session_factory() as db:
        e = _event(db, "Kurgu gossip at Senate", "news_aggregated", 0)
        e.sources.append(SourceArticle(url="https://demo.example/npr", title="Kurgu CEO testifies to Senate", publisher="NPR",
                                       published_at=D, ingested_at=D, source_type="news", attached_by_rule=True))
        _event(db, "Demo gossip", "news_aggregated", 1, demo=True).sources.append(
            SourceArticle(url="https://demo.example/d", title="Demo news", publisher="X", published_at=D, ingested_at=D,
                          source_type="news", is_demo=True))
        db.commit()
    session_factory.kw["bind"].dispose()
    copy = tmp_path / "copy.db"
    shutil.copy(tmp_path / "test.db", copy)
    before = copy.read_bytes()
    assert retitle_events.main(["--db", str(copy)]) == 0
    assert copy.read_bytes() == before  # dry run is read-only
    assert "Değişecek olay: 1 " in capsys.readouterr().out  # demo event excluded
    assert retitle_events.main(["--db", str(copy), "--apply", "--backup-dir", str(tmp_path / "bk")]) == 0
    assert "Yazıldı: 1 olay." in capsys.readouterr().out
    assert any((tmp_path / "bk").iterdir())
    assert retitle_events.main(["--db", str(copy), "--apply", "--backup-dir", str(tmp_path / "bk")]) == 0
    assert "Yazıldı: 0 olay." in capsys.readouterr().out
