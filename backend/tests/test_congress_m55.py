"""M5.5: Congress disclosures on the event detail, exact document-ticker match only.

DEMO DATA: all members, events, assets and DocIDs below are fictional. No network.
"""
from datetime import date, datetime
from pathlib import Path

import pytest

from app.models import Event, SourceArticle

from .test_congress_m54 import filing, trade

T0 = datetime(2026, 4, 1, 12, 0)


def event(db, slug, companies, provider="finnhub", source_type="news_aggregated"):
    e = Event(slug=slug, title=f"DEMO {slug}", summary="DEMO", category="us_tech", event_type="", event_date=T0,
              published_at=T0, companies=companies, sectors=[], countries=[], why_it_matters="", market_impact="",
              importance_score=0.42, verification_status="single_source", verification_reason="demo", is_demo=True)
    e.sources.append(SourceArticle(url=f"https://example.test/{slug}", publisher="DEMO", published_at=T0,
                                   ingested_at=T0, source_type=source_type, provider=provider, is_demo=True))
    db.add(e)
    db.flush()
    return e


@pytest.fixture()
def ev(db):
    a = filing(db, "20000101", filed=date(2026, 4, 10))
    b = filing(db, "20000102", last="Beta", filed=date(2026, 5, 20))
    trade(db, a, 1, "NVDA", "purchase", date(2026, 3, 1), "Spouse/DC Over $1,000,000")
    trade(db, b, 1, " nvda ", "sale", date(2026, 5, 1), "$15,001 - $50,000")  # case/space only differ
    trade(db, b, 2, None, "sale", date(2026, 5, 2))  # no ticker in the document (asset name only)
    trade(db, b, 3, "NVDQ", "purchase", date(2026, 5, 3))  # similar, not equal
    trade(db, b, 4, "MSFT", "purchase", date(2026, 5, 4))
    events = {
        "nvda": event(db, "m55-nvda", ["NVIDIA Corp."]),
        "ir": event(db, "m55-ir", ["NVIDIA Corp."], provider="official_rss", source_type="company_pr"),
        "regulator": event(db, "m55-reg", ["NVIDIA Corp."], provider="official_rss", source_type="regulator"),
        "fuzzy": event(db, "m55-fuzzy", ["NVIDIA Corporation", "Nvidia"]),
        "none": event(db, "m55-none", []),
    }
    db.commit()
    return events


def get(api, e, **params):
    r = api.get(f"/api/congress/events/{e.id}/trades", params=params)
    assert r.status_code == 200, r.text
    return r.json()


def test_exact_ticker_match_case_and_space_insensitive(api, ev):
    body = get(api, ev["nvda"])
    assert body["event_tickers"] == ["NVDA"] and body["ticker_basis"] == "watchlist_canonical_name"
    assert body["total"] == 2 and body["no_ticker_reason"] is None
    assert {(i["match"], i["matched_ticker"]) for i in body["items"]} == {("ticker", "NVDA")}
    assert {i["ticker"] for i in body["items"]} == {"NVDA", " nvda "}  # document value shown raw
    assert "nedensellik veya bilgi avantajı" in body["notice"] and "yatırım sinyali değildir" in body["notice"]


def test_tickerless_and_similar_ticker_trades_never_match(api, ev):
    rows = get(api, ev["nvda"])["items"]
    assert all(i["ticker"] is not None for i in rows)
    assert "NVDQ" not in {i["ticker"] for i in rows} and "MSFT" not in {i["ticker"] for i in rows}


def test_company_ir_feed_counts_as_strong_source(api, ev):
    assert get(api, ev["ir"])["total"] == 2


@pytest.mark.parametrize("key", ["regulator", "fuzzy", "none"])
def test_no_reliable_ticker_gives_empty_result_with_reason(api, ev, key):
    body = get(api, ev[key])
    assert body["event_tickers"] == [] and body["total"] == 0 and body["items"] == []
    assert body["no_ticker_reason"]


def test_amount_label_verbatim_and_dates_separate(api, ev):
    row = next(i for i in get(api, ev["nvda"])["items"] if i["ticker"] == "NVDA")
    assert row["amount_range_label"] == "Spouse/DC Over $1,000,000"
    assert (row["transaction_date"], row["notified_date"], row["filed_date"]) == ("2026-03-01", "2026-03-04", "2026-04-10")
    assert row["document_url"].endswith("20000101.pdf") and row["retrieved_at"]
    assert not {"amount_min", "amount_max", "score", "timing", "days_before_event"} & row.keys()


def test_pagination_and_404(api, ev):
    p1, p2 = get(api, ev["nvda"], limit=1), get(api, ev["nvda"], limit=1, offset=1)
    assert p1["total"] == p2["total"] == 2 and p1["items"][0]["id"] != p2["items"][0]["id"]
    assert p1["items"][0]["filed_date"] == "2026-05-20"  # newest filing first; not ordered by event timing
    assert api.get("/api/congress/events/999999/trades").status_code == 404
    assert api.get(f"/api/congress/events/{ev['nvda'].id}/trades", params={"limit": 101}).status_code == 422


def test_event_score_verification_and_sources_unchanged(api, ev, db):
    e = ev["nvda"]
    before = api.get(f"/api/events/{e.id}").json()
    get(api, e)
    after = api.get(f"/api/events/{e.id}").json()
    assert after == before
    assert (after["importance_score"], after["verification_status"]) == (0.42, "single_source")
    assert len(after["sources"]) == 1


CONGRESS_TABLES = {"congress_trades", "congress_filings", "congress_index_files"}


def congress_data_access(source: str) -> list[str]:
    """Kongre VERİSİNE erişim izleri: Kongre/House modüllerinin içe aktarılması, `Congress*` modelleri, Kongre tablo adları.
    M10.21: önceki sürüm "congress" SÖZCÜĞÜNÜ yasaklıyordu; bu, ad korumasındaki "Kongre -> Congress" çeviri eşlemesini de
    engelliyordu. Kontrol artık sözcük değil erişim düzeyinde (AST)."""
    import ast
    hits = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            hits += [a.name for a in node.names if "congress" in a.name.lower() or "house_" in a.name.lower()]
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").lower()
            if "congress" in mod or "house_" in mod:
                hits.append(node.module)
            hits += [a.name for a in node.names if a.name.lower().startswith("congress") or a.name.lower().startswith("house_")]
        elif isinstance(node, ast.Attribute) and node.attr.startswith("Congress"):
            hits.append(node.attr)  # ör. models.CongressTrade
        elif isinstance(node, ast.Name) and node.id.startswith("Congress"):
            hits.append(node.id)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and any(t in node.value.lower() for t in CONGRESS_TABLES):
            hits.append(node.value[:60])
    return hits


def test_ai_analysis_does_not_read_congress_data():
    """Kongre işlemleri yapay zekâ analizine GİRMEZ: analiz paketinin hiçbir dosyası (alt klasörler dahil) Kongre verisine erişmez."""
    analysis = Path(__file__).parents[1] / "app" / "analysis"
    files = list(analysis.rglob("*.py"))
    assert len(files) > 10
    found = {p.relative_to(analysis).as_posix(): h for p in files if (h := congress_data_access(p.read_text(encoding="utf-8-sig")))}
    assert not found


@pytest.mark.parametrize("src", [
    "from app.models import CongressTrade",
    "from ..models import Event, CongressFiling",
    "import app.congress_match",
    "from ..congress_match import match_events",
    "from ..ingestion.house_ptr_pdf import parse",
    "from .. import models\nx = models.CongressTrade",
    "q = 'SELECT * FROM congress_trades'",
])
def test_congress_access_detector_catches_real_access(src):
    assert congress_data_access(src)


def test_congress_access_detector_allows_translation_words():
    assert not congress_data_access('EXONYMS = {"kongre": ("congress", "congressional")}  # Congress')
