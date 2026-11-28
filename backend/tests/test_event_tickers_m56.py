"""M5.6: Event.tickers from adapters' structured data, merge on grouping, backfill, M5.5 uses stored first.

DEMO DATA: all events, headlines, URLs and accession numbers below are fictional. No network.
"""
from datetime import datetime

import pytest
from sqlalchemy import create_engine, inspect, select, text

from app.db import ensure_columns
from app.grouping import ArticleCandidate
from app.grouping_service import apply_grouping, merge_tickers
from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import RawRecord
from app.ingestion.finnhub import FinnhubAdapter
from app.ingestion.gdelt import GdeltAdapter
from app.ingestion.gnews import GNewsAdapter
from app.ingestion.official_rss import FEEDS, OfficialRssAdapter
from app.ingestion.sec_edgar import SecEdgarAdapter
from app.models import Event, RawRecord as RawRow
from app.tools import backfill_event_tickers as bf

from .test_congress_m54 import filing, trade
from .test_congress_m55 import event as m55_event

T0 = datetime(2026, 4, 1, 12, 0)
TWO_NAMES = "DEMO: Nvidia and Microsoft sign chip deal"  # title names a second watched company


def raw(provider, pid, payload):
    return RawRecord(provider, pid, T0, payload)


def adapters():
    return {
        "finnhub": FinnhubAdapter(None, ["NVDA"], None),
        "sec_edgar": SecEdgarAdapter(None, ["NVDA"], None),
        "gnews": GNewsAdapter(None, ["NVDA"], None),
        "official_rss": OfficialRssAdapter(True, {}, feeds=FEEDS),
        "alpha_vantage": AlphaVantageAdapter(None, ["NVDA"], None),
        "gdelt": GdeltAdapter(True, None),
    }


RAWS = {
    "finnhub": raw("finnhub", "fh-1", {"symbol": "NVDA", "related": "NVDA,MSFT", "headline": TWO_NAMES,
                                       "url": "https://example.test/fh-1", "datetime": 1775044800, "source": "DEMO"}),
    "sec_edgar": raw("sec_edgar", "0000000000-26-000001", {
        "ticker": "NVDA", "cik": 1, "company": "DEMO", "form": "8-K", "accession": "0000000000-26-000001",
        "filing_date": "2026-04-01", "report_date": "2026-04-01", "acceptance": "2026-04-01T12:00:00.000Z",
        "primary_doc": "d.htm", "items": "8.01"}),
    "gnews": raw("gnews", "gn-1", {"id": "gn-1", "ticker": "NVDA", "title": TWO_NAMES, "url": "https://example.test/gn-1",
                                   "publishedAt": "2026-04-01T12:00:00Z", "source_name": "DEMO Wire"}),
    "official_rss": raw("official_rss", "nvidia_newsroom:x1", {
        "feed": "nvidia_newsroom", "title": "DEMO launch", "link": "https://example.test/ir-1", "guid": "x1",
        "pub_date": "Wed, 01 Apr 2026 12:00:00 GMT", "date_kind": "published"}),
    "alpha_vantage": raw("alpha_vantage", "https://example.test/av-1", {
        "title": TWO_NAMES, "url": "https://example.test/av-1", "time_published": "20260401T120000", "source": "DEMO",
        "ticker_sentiment": [{"ticker": "NVDA", "relevance_score": "0.9"}, {"ticker": "MSFT", "relevance_score": "0.1"}]}),
}


@pytest.mark.parametrize("name,expected", [
    ("finnhub", (("NVDA", "finnhub_symbol"),)),  # MSFT is in `related` and title, but only the request symbol counts
    ("sec_edgar", (("NVDA", "sec_cik_watchlist"),)),
    ("gnews", (("NVDA", "watchlist_query"),)),  # MSFT named in title: not inferred
    ("official_rss", (("NVDA", "company_feed_owner"),)),
    ("alpha_vantage", (("NVDA", "alpha_vantage_ticker_sentiment"),)),  # MSFT below relevance threshold
])
def test_adapters_write_structured_tickers_only(name, expected):
    cand = adapters()[name].normalize(RAWS[name])
    assert cand is not None and cand.tickers == expected


def test_title_only_sources_write_no_ticker():
    rss, gdelt = adapters()["official_rss"], adapters()["gdelt"]
    reg = rss.normalize(raw("official_rss", "sec_press:1", {
        "feed": "sec_press", "title": "DEMO: SEC charges Nvidia", "link": "https://example.test/sec-1", "guid": "1",
        "pub_date": "Wed, 01 Apr 2026 12:00:00 GMT", "date_kind": "published"}))
    gd = gdelt.normalize(raw("gdelt", "https://example.test/gd-1", {
        "title": "DEMO: Nvidia shares move", "url": "https://example.test/gd-1", "seendate": "20260401T120000Z",
        "domain": "example.test"}))
    assert reg.companies == ("NVIDIA Corp.",) and reg.tickers == ()  # company from headline, no ticker
    assert gd.companies == ("NVIDIA Corp.",) and gd.tickers == ()


def test_merge_tickers_union_unique_sorted_idempotent():
    cur = merge_tickers([], [("NVDA", "sec_cik_watchlist")])
    once = merge_tickers(cur, [("MSFT", "finnhub_symbol"), ("NVDA", "sec_cik_watchlist")])
    assert once == [{"ticker": "MSFT", "basis": "finnhub_symbol"}, {"ticker": "NVDA", "basis": "sec_cik_watchlist"}]
    assert merge_tickers(once, [("MSFT", "finnhub_symbol")]) == once


def cand(url, tickers, title="DEMO NVIDIA Corp. raises guidance", source_type="news_aggregated"):
    return ArticleCandidate(url=url, publisher="DEMO", title=title, published_at=T0, source_type=source_type,
                            event_type="guidance", companies=("NVIDIA Corp.",), tickers=tickers, provider="demo",
                            external_id=url, score_inputs={"financial_magnitude": 0.5}, is_demo=True)


def test_grouping_merges_tickers_and_leaves_score_and_verification_alone(db):
    a = cand("https://example.test/m56-a", (("NVDA", "finnhub_symbol"),))
    (_, out), = apply_grouping(db, [a], now=T0)
    e = db.get(Event, out.event_key) if out.event_key else db.scalar(select(Event).where(Event.title == a.title))
    assert e.tickers == [{"ticker": "NVDA", "basis": "finnhub_symbol"}]
    before = (e.importance_score, e.score_factors)

    b = cand("https://example.test/m56-b", (("NVDA", "watchlist_query"),))
    (_, out_b), = apply_grouping(db, [b], now=T0)
    assert out_b.action == "attached" and out_b.event_key == e.id
    db.refresh(e)
    assert e.tickers == [{"ticker": "NVDA", "basis": "finnhub_symbol"}, {"ticker": "NVDA", "basis": "watchlist_query"}]
    assert (e.importance_score, e.score_factors) == before

    # Same candidates without tickers: identical score and verification (tickers are not an input)
    plain = cand("https://example.test/m56-c", (), title="DEMO NVIDIA Corp. other news")
    tagged = cand("https://example.test/m56-d", (("NVDA", "finnhub_symbol"),), title="DEMO NVIDIA Corp. other news")
    apply_grouping(db, [plain], now=T0)
    e1 = db.scalar(select(Event).where(Event.slug.like("auto-%"), Event.title == plain.title))
    from app.scoring import score
    from app.verification import verify
    assert (e1.importance_score, e1.score_factors) == score(tagged.score_inputs)
    assert e1.verification_status == verify(e1.sources).status


def test_ensure_columns_adds_tickers_idempotently():
    eng = create_engine("sqlite://")
    with eng.begin() as c:
        c.execute(text("CREATE TABLE events (id INTEGER PRIMARY KEY, title VARCHAR(300), kind VARCHAR(20), "
                       "classification_note VARCHAR(400))"))
        c.execute(text("INSERT INTO events (id, title, kind) VALUES (1, 'DEMO old', 'event')"))
    ensure_columns(eng)
    ensure_columns(eng)
    assert "tickers" in {c["name"] for c in inspect(eng).get_columns("events")}
    with eng.connect() as c:
        assert c.execute(text("SELECT title, tickers FROM events")).one() == ("DEMO old", "[]")


# ---- backfill ---------------------------------------------------------------------------------------------------

@pytest.fixture()
def bf_events(db):
    e_sec = m55_event(db, "m56-sec", ["NVIDIA Corp."], provider="sec_edgar", source_type="primary_filing")
    e_sec.sources[0].external_id = "0000000000-26-000001"
    r = RAWS["sec_edgar"]
    db.add(RawRow(provider=r.provider, provider_id=r.provider_id, fetched_at=T0, payload=r.payload, normalized=True))
    events = {
        "sec": e_sec,  # structured raw record -> sec_cik_watchlist
        "rule_a": m55_event(db, "m56-a", ["Microsoft Corp."]),  # finnhub, no raw record -> rule A fallback
        "regulator": m55_event(db, "m56-reg", ["NVIDIA Corp."], provider="official_rss", source_type="regulator"),
        "fuzzy": m55_event(db, "m56-fuzzy", ["Nvidia"]),
    }
    db.commit()
    return events


def test_backfill_dry_run_writes_nothing_and_apply_is_idempotent(db, bf_events):
    ads = adapters()
    changes = bf.plan(db, ads)
    by_slug = {e.slug: t for e, t in changes}
    assert by_slug == {"m56-sec": [{"ticker": "NVDA", "basis": "sec_cik_watchlist"}],
                       "m56-a": [{"ticker": "MSFT", "basis": "watchlist_canonical_name"}]}
    db.rollback()
    assert all(e.tickers in ([], None) for e in bf_events.values())  # plan alone wrote nothing
    assert not db.dirty

    for e, t in bf.plan(db, ads):
        e.tickers = t
    db.commit()
    assert bf.plan(db, ads) == []  # re-run: 0 changes


def test_backfill_main_dry_run_and_apply_with_backup(tmp_path, monkeypatch, capsys):
    from sqlalchemy.orm import sessionmaker

    import app.db as dbmod
    from app.db import Base, make_engine

    path = tmp_path / "demo.db"
    eng = make_engine(f"sqlite:///{path}")
    Base.metadata.create_all(eng)
    Session = sessionmaker(bind=eng, expire_on_commit=False)
    with Session() as s:
        m55_event(s, "m56-main", ["Microsoft Corp."])
        s.commit()
    monkeypatch.setattr(dbmod, "engine", eng)
    monkeypatch.setattr(dbmod, "SessionLocal", Session)

    assert bf.main([]) == 0
    assert "Değişecek olay: 1" in capsys.readouterr().out
    with Session() as s:
        assert s.scalar(select(Event)).tickers == []
    assert bf.main(["--apply", "--backup-dir", str(tmp_path / "bk")]) == 0
    out = capsys.readouterr().out
    assert "Yedek:" in out and len(list((tmp_path / "bk").glob("*.db"))) == 1
    with Session() as s:
        assert s.scalar(select(Event)).tickers == [{"ticker": "MSFT", "basis": "watchlist_canonical_name"}]
    bf.main(["--apply", "--backup-dir", str(tmp_path / "bk")])
    assert "Değişecek olay: 0" in capsys.readouterr().out
    eng.dispose()


# ---- M5.5 lookup order ------------------------------------------------------------------------------------------

def test_m55_uses_stored_tickers_first_then_rule_a(api, db):
    f = filing(db, "20000201")
    trade(db, f, 1, "MSFT", "purchase", T0.date())
    trade(db, f, 2, "NVDA", "sale", T0.date())
    stored = m55_event(db, "m56-stored", ["NVIDIA Corp."])  # name says NVDA, stored ticker says MSFT
    stored.tickers = [{"ticker": "MSFT", "basis": "finnhub_symbol"}]
    fallback = m55_event(db, "m56-fallback", ["NVIDIA Corp."])
    reg = m55_event(db, "m56-reg2", ["NVIDIA Corp."], provider="official_rss", source_type="regulator")
    db.commit()

    body = api.get(f"/api/congress/events/{stored.id}/trades").json()
    assert body["event_tickers"] == ["MSFT"] and body["ticker_basis"] == "event_tickers"
    assert body["ticker_sources"] == [{"ticker": "MSFT", "basis": "finnhub_symbol"}]
    assert [i["matched_ticker"] for i in body["items"]] == ["MSFT"]

    body = api.get(f"/api/congress/events/{fallback.id}/trades").json()
    assert body["event_tickers"] == ["NVDA"] and body["ticker_basis"] == "watchlist_canonical_name"
    assert body["ticker_sources"] == []

    body = api.get(f"/api/congress/events/{reg.id}/trades").json()
    assert body["event_tickers"] == [] and body["no_ticker_reason"]
