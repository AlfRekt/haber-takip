"""M7.3: regroup existing events (fictional DEMO data only)."""
import hashlib
import shutil
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from app.models import Event, EventAnalysisRow, MergeSuggestion, SourceArticle
from app.regroup import MERGED_KIND, Plan, PlannedMerge, apply, ensure_merge_schema, event_merges, plan, resolve_event_id
from app.scoring import score
from app.tools import regroup_events
from app.verification import verify

D = datetime(2026, 11, 20, 9, 0)
CO = "Kurgu Demo Holding"  # fictional; does not occur in the seeded demo data


def ev(db, title, etype="lawsuit", date=D, publisher="Demo Yayın A", stype="news", summary=None, company=CO, inputs=None):
    slug = "t-" + hashlib.sha1(f"{title}{publisher}{date}{etype}{stype}".encode()).hexdigest()[:10]
    e = Event(slug=slug, title=title, summary=summary or title, category="us_tech", event_type=etype, event_date=date,
              published_at=date, companies=[company], tickers=[{"ticker": "KRG", "basis": "demo"}], sectors=[], countries=[],
              why_it_matters="", market_impact="", score_inputs=inputs or {"novelty": 0.5}, is_demo=True, kind="event")
    e.sources.append(SourceArticle(url=f"https://demo.example/{slug}", title=title, publisher=publisher, published_at=date,
                                   ingested_at=date, source_type=stype, is_demo=True))
    e.importance_score, e.score_factors = score(e.score_inputs)
    v = verify(e.sources)
    e.verification_status, e.verification_reason = v.status, v.reason
    db.add(e)
    db.flush()
    return e


@pytest.fixture()
def sdb(session_factory):
    ensure_merge_schema(session_factory.kw["bind"])
    with session_factory() as s:
        yield s


def test_type_known_later_pair_merges_without_losing_articles(sdb):
    a = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın A")
    b = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B", date=D + timedelta(hours=3), inputs={"novelty": 0.9})
    b.event_type = "lawsuit"  # was empty at ingestion, reclassified later
    sdb.commit()
    src_ids = {s.id for s in a.sources} | {s.id for s in b.sources}
    p = plan(sdb)
    assert [(m.from_id, m.into_id) for m in p.merges] == [(b.id, a.id)]  # target = lower id
    counts = apply(sdb, p)
    assert counts["merged"] == 1 and counts["sources_moved"] == 1
    assert {s.id for s in sdb.get(Event, a.id).sources} == src_ids  # nothing lost
    assert sdb.scalar(select(SourceArticle).where(SourceArticle.event_id == b.id)) is None
    shell = sdb.get(Event, b.id)
    assert shell is not None and shell.kind == MERGED_KIND  # not deleted
    assert resolve_event_id(sdb, b.id) == a.id
    target = sdb.get(Event, a.id)
    assert target.score_inputs["novelty"] == 0.9 and target.importance_score == score({"novelty": 0.9})[0]
    assert target.tickers == [{"ticker": "KRG", "basis": "demo"}]


def test_merge_keeps_type_when_target_type_is_empty(sdb):
    # M10.58 (#826): the kept event had no type, the merged one had a type -> the type survives
    a = ev(sdb, "Kurgu Demo indicted", etype="")
    b = ev(sdb, "Kurgu Demo exec charged", etype="legal_regulatory", publisher="Demo Yayın B")
    c = ev(sdb, "Kurgu Demo shares fall", etype="earnings", publisher="Demo Yayın C")
    sdb.commit()
    apply(sdb, Plan(merges=[PlannedMerge(from_id=b.id, into_id=a.id, reasons=[])]))
    assert sdb.get(Event, a.id).event_type == "legal_regulatory"
    apply(sdb, Plan(merges=[PlannedMerge(from_id=c.id, into_id=a.id, reasons=[])]))
    assert sdb.get(Event, a.id).event_type == "legal_regulatory"  # a known type is never overwritten


@pytest.mark.parametrize("kw", [
    {"etype": "layoff"},  # different type
    {"date": D + timedelta(days=5)},  # outside DATE_WINDOW_DAYS
    {"stype": "company_pr"},  # different source family -> suggestion only
])
def test_mandatory_conditions_block_merge(sdb, kw):
    ev(sdb, "Kurgu Demo sued over patents")
    ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B", **kw)
    assert plan(sdb).merges == []


def test_number_conflict_blocks_merge(sdb):
    ev(sdb, "Kurgu Demo sued for 5 million")
    ev(sdb, "Kurgu Demo sued for 9 million", publisher="Demo Yayın B")
    assert plan(sdb).merges == []


def test_uncertain_is_not_merged_but_suggested(sdb):
    a = ev(sdb, "Kurgu Demo faces court case")
    b = ev(sdb, "Regulators question unrelated product line", publisher="Demo Yayın B")
    p = plan(sdb)
    assert p.merges == [] and p.uncertain[0][0] == b.id
    assert apply(sdb, p)["suggestions_added"] == 1
    assert sdb.scalar(select(MergeSuggestion).where(MergeSuggestion.event_id == b.id)).other_event_id == a.id
    assert apply(sdb, plan(sdb))["suggestions_added"] == 0  # unique pair


def test_low_similarity_uncertain_no_longer_blocks_a_copy(sdb):
    """The #183/#186/#151 case: before the M7.3 board decision the uncertain #151 blocked; now the copy merges."""
    h = ev(sdb, "Kurgu Demo hearing announced in Congress", date=D - timedelta(hours=20))
    a = ev(sdb, "Kurgu Demo boss to face scrutiny", publisher="Demo Yayın B")
    b = ev(sdb, "Kurgu Demo boss to face scrutiny", publisher="Demo Yayın C", date=D + timedelta(hours=1))
    p = plan(sdb)
    assert [(m.from_id, m.into_id) for m in p.merges] == [(b.id, a.id)]
    assert any(f"[{h.id}]" in r for r in p.merges[0].reasons)  # M10.40: zayıf belirsiz aday gerekçede anılır (sırası değişti)


def test_same_title_two_publishers_stays_single_source(sdb):
    a = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın A")
    ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B")
    apply(sdb, plan(sdb))
    t = sdb.get(Event, a.id)
    assert t.verification_status == "single_source"
    assert "Aynı başlık, olası ortak ajans metni; bağımsız sayılmadı." in t.verification_reason


def test_different_titles_with_shared_number_follow_current_rule(sdb):
    a = ev(sdb, "Kurgu Demo sued for 5 million", publisher="Demo Yayın A")
    ev(sdb, "Court filing seeks 5 million from Kurgu Demo", publisher="Demo Yayın B")
    p = plan(sdb)
    assert len(p.merges) == 1  # shared number is strong support (existing rule)
    apply(sdb, p)
    assert sdb.get(Event, a.id).verification_status == "corroborated"  # two independent, different texts


def test_verify_title_copy_rule_unit():
    s = lambda pub, title: SimpleNamespace(publisher=pub, source_type="news", wire_origin=None, contradicts=False, title=title)
    assert verify([s("A", "Same headline here"), s("B", "Same headline here")]).status == "single_source"
    assert verify([s("A", "Same headline here"), s("B", "Totally other words")]).status == "corroborated"


def test_links_analysis_cache_and_suggestions_stay_consistent(sdb, session_factory):
    from fastapi.testclient import TestClient

    from app.db import get_db
    from app.main import create_app

    a = ev(sdb, "Kurgu Demo sued over patents")
    b = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B")
    x = ev(sdb, "Kurgu Demo unrelated factory note", etype="accident")
    sdb.add_all([MergeSuggestion(event_id=b.id, other_event_id=x.id, reasons=["demo"], created_at=D),
                 MergeSuggestion(event_id=b.id, other_event_id=a.id, reasons=["demo"], created_at=D),
                 EventAnalysisRow(event_id=b.id, input_hash="h", provider="mock", model="m", prompt_version="1",
                                  schema_version="1", support_level="x", source_ids=[], payload={}, created_at=D)])
    sdb.commit()
    counts = apply(sdb, plan(sdb))
    assert counts["suggestions_repointed"] == 1 and counts["suggestions_resolved"] == 1
    sugs = {(s.event_id, s.other_event_id) for s in sdb.scalars(select(MergeSuggestion))}
    assert (a.id, x.id) in sugs and not any(b.id in p for p in sugs)
    assert sdb.scalar(select(EventAnalysisRow.event_id)) == b.id  # history kept under the old id

    app = create_app()

    def override():
        with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override
    api = TestClient(app)
    r = api.get(f"/api/events/{b.id}")
    assert r.status_code == 200 and r.json()["id"] == a.id and r.json()["redirected_from"] == b.id
    assert len(r.json()["sources"]) == 2
    assert api.get(f"/api/events/{a.id}").json()["redirected_from"] is None
    assert b.id not in {e["id"] for e in api.get("/api/events?kind=all").json()}
    assert api.get(f"/api/congress/events/{b.id}/trades").json()["event_id"] == a.id


def test_apply_is_idempotent(sdb):
    ev(sdb, "Kurgu Demo sued over patents")
    ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B")
    ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın C", date=D + timedelta(hours=2))
    first = apply(sdb, plan(sdb))
    assert first["merged"] == 2
    p2 = plan(sdb)
    assert p2.merges == [] and p2.uncertain == []
    assert apply(sdb, p2)["merged"] == 0
    assert len(sdb.execute(select(event_merges)).all()) == 2


def test_dry_run_writes_nothing(session_factory, tmp_path, capsys):
    with session_factory() as s:
        ev(s, "Kurgu Demo sued over patents")
        ev(s, "Kurgu Demo sued over patents", publisher="Demo Yayın B")
        s.commit()
    session_factory.kw["bind"].dispose()
    src = tmp_path / "test.db"
    copy = tmp_path / "copy.db"
    shutil.copy(src, copy)
    before = copy.read_bytes()
    assert regroup_events.main(["--db", str(copy)]) == 0
    assert copy.read_bytes() == before
    assert "1 birleştirme" in capsys.readouterr().out


# --- M7.3 board decision: "same news copy" exception in grouping.decide (live path and regroup) ---
from app.grouping import ArticleCandidate, EventProfile, decide  # noqa: E402

T9 = "alpha beta gamma delta epsilon zeta theta iota kappa lambda"  # 10 tokens


def cand(title, etype="", stype="news_aggregated", date=D, summary=None):
    return ArticleCandidate(url=f"https://demo.example/{hash(title)}", publisher="Demo Yayın B", title=title, published_at=date,
                            source_type=stype, event_type=etype, companies=(CO,), summary=summary)


def prof(key, title, etype="", stypes=("news_aggregated",), date=D, text=None):
    return EventProfile(key=key, title=title, event_type=etype, event_date=date, companies=(CO,), text=text or title,
                        source_types=stypes)


def test_copy_merges_even_when_type_unknown():
    out = decide(cand(T9), [prof(1, T9)], set())
    assert out.action == "attached" and out.event_key == 1 and out.reasons[0] == "aynı haber kopyası (benzerlik 1.00)."


def test_copy_not_blocked_by_low_similarity_uncertain():
    other = prof(2, "Kurgu Demo different hearing story", etype="lawsuit")
    out = decide(cand(T9, etype="lawsuit"), [prof(1, T9, etype="lawsuit"), other], set())
    assert out.action == "attached" and out.event_key == 1


def test_similarity_089_is_not_a_copy():
    eight = " ".join(T9.split()[:8])  # Jaccard 8/9 = 0.889 against a 9-token title
    assert decide(cand(eight), [prof(1, " ".join(T9.split()[:9]))], set()).action == "new_event"
    assert decide(cand(" ".join(T9.split()[:9])), [prof(1, T9)], set()).action == "attached"  # 9/10 = 0.90


def test_copy_needs_same_family():
    assert decide(cand(T9, stype="company_pr"), [prof(1, T9)], set()).action != "attached"


def test_two_copy_candidates_are_not_merged():
    out = decide(cand(T9), [prof(1, T9), prof(2, T9)], set())
    assert out.action == "new_event_uncertain" and set(out.suggested_keys) == {1, 2}


def test_copy_with_number_conflict_is_not_merged():
    assert decide(cand(T9, summary="5 million"), [prof(1, T9, text=f"{T9} 9 million")], set()).action == "new_event"


def test_copy_merge_does_not_raise_verification(sdb):
    a = ev(sdb, T9, etype="", publisher="Demo Yayın A")
    ev(sdb, T9, etype="", publisher="Demo Yayın B")
    p = plan(sdb)
    assert len(p.merges) == 1 and p.merges[0].reasons[0].startswith("aynı haber kopyası")
    apply(sdb, p)
    t = sdb.get(Event, a.id)
    assert t.verification_status == "single_source" and "olası ortak ajans metni" in t.verification_reason


def test_hold_turns_a_rule_merge_into_a_suggestion(sdb):
    """M10.40 `--hold`: the user can stop one automatic merge; the pair goes to #/merges as a suggestion instead."""
    a = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın A")
    b = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B", date=D + timedelta(hours=1))
    p = plan(sdb, hold=frozenset({b.id}))
    assert p.merges == [] and [(x[0], x[1]) for x in p.uncertain] == [(b.id, [a.id])]
    assert "--hold" in p.uncertain[0][2][0]
    counts = apply(sdb, p)
    assert counts["merged"] == 0 and counts["suggestions_added"] == 1
    assert sdb.get(Event, b.id).kind == "event"


def test_rejected_pair_is_never_auto_merged_even_indirectly(sdb):
    """M10.40: a pair the user rejected in #/merges stays apart — directly, and via a third event that would join them."""
    a = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın A")
    b = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B", date=D + timedelta(hours=1))
    sdb.add(MergeSuggestion(event_id=b.id, other_event_id=a.id, reasons=[], created_at=D, status="rejected"))
    sdb.commit()
    assert plan(sdb).merges == []
    c = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın C", date=D + timedelta(hours=2))
    root = {}
    for m in plan(sdb).merges:
        root[m.from_id] = m.into_id

    def top(i):
        while i in root:
            i = root[i]
        return i
    assert top(a.id) != top(b.id)  # a third copy never pulls the rejected pair into one event
    counts = apply(sdb, plan(sdb))
    assert counts["suggestions_resolved"] == 0
    assert sdb.scalar(select(MergeSuggestion.status).where(MergeSuggestion.event_id == b.id)) == "rejected"


def test_held_event_does_not_absorb_newer_events_either(sdb):
    a = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın A")
    b = ev(sdb, "Kurgu Demo sued over patents", publisher="Demo Yayın B", date=D + timedelta(hours=1))
    assert plan(sdb, hold=frozenset({a.id})).merges == []
    assert sdb.get(Event, b.id).kind == "event"
