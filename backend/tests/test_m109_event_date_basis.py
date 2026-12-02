"""M10.9: olay tarihinin dayanağı API'de açıkça verilir (`event_date_basis`). Ağsız; kayıtlar kurgusal DEMO verisidir."""
from datetime import datetime

from app.models import Event, SourceArticle
from app.presentation import event_date_basis

PUB = datetime(2026, 11, 27, 16, 1)
REPORT = datetime(2026, 11, 25)  # SEC 8-K rapor tarihi: yalnız tarih


def ev(event_date, *sources, kind="event"):
    e = Event(slug="x", title="DEMO", summary="DEMO", category="us_tech", event_type="", event_date=event_date, published_at=PUB,
              companies=[], sectors=[], countries=[], why_it_matters="", market_impact="", kind=kind, verification_status="single_source")
    for i, (published, estimated) in enumerate(sources):
        e.sources.append(SourceArticle(url=f"https://x.example/{i}", title="DEMO", publisher="P", published_at=published, ingested_at=PUB,
                                       source_type="news_aggregated", provider="finnhub", published_at_estimated=estimated))
    return e


def test_news_event_date_is_the_publication_time():
    assert event_date_basis(ev(PUB, (PUB, False))) == "publication"


def test_first_seen_when_the_only_matching_time_is_estimated():
    assert event_date_basis(ev(PUB, (PUB, True))) == "first_seen"
    assert event_date_basis(ev(PUB, (PUB, True), (PUB, False))) == "publication"  # gerçek yayın zamanı varsa o


def test_separate_event_date_from_the_source_is_an_event_date():
    assert event_date_basis(ev(REPORT, (PUB, False))) == "event"


def test_indicator_is_a_data_period():
    assert event_date_basis(ev(REPORT, (PUB, True), kind="indicator")) == "period"


def test_merged_event_keeps_publication_basis_if_any_source_matches():
    assert event_date_basis(ev(PUB, (datetime(2026, 11, 28, 9, 0), False), (PUB, False))) == "publication"


def test_api_exposes_basis(api):
    items = api.get("/api/events").json()
    assert items and all(i["event_date_basis"] in {"event", "publication", "first_seen", "period"} for i in items)
    detail = api.get(f"/api/events/{items[0]['id']}").json()
    assert detail["event_date_basis"] == items[0]["event_date_basis"]
