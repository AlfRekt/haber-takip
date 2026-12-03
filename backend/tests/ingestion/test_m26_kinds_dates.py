"""M2.6 P0-4 (tarih anlamları) ve P0-5 (olay / belge / gösterge ayrımı), API düzeyinde."""
from datetime import datetime

import pytest
from sqlalchemy import select

from app.grouping import ArticleCandidate
from app.grouping_service import apply_grouping
from app.ingestion.eia import ALL_SERIES, EiaAdapter
from app.ingestion.gdelt import GdeltAdapter
from app.ingestion.runner import run_all
from app.ingestion.sec_edgar import SecEdgarAdapter, classify
from app.models import Event, RawRecord

from .helpers import GDELT_BODY, NOW, client, eia_body, json_resp, sec_handler, sec_handler_for

from app.ingestion.eia import ALL_SERIES as _ALL_EIA_SERIES

CRUDE_ONLY = [s for s in _ALL_EIA_SERIES if s.series_id == "WCESTUS1"]  # M10.14: these fixtures answer crude rows only


def sec(handler=sec_handler, tickers=("NVDA", "XOM")):
    http, _ = client(handler, max_retries=0)
    return SecEdgarAdapter("T t@example.com", list(tickers), http, now=lambda: NOW)


def eia():
    http, _ = client(lambda req: json_resp(eia_body(req.url.params["facets[series][]"])), secrets=("K",))
    return EiaAdapter("K", http, series=ALL_SERIES, now=lambda: NOW)


def gdelt():
    http, _ = client(lambda req: json_resp(GDELT_BODY))
    return GdeltAdapter(True, http, 25, now=lambda: NOW)


# ---------------- P0-5: kayıt türleri ----------------
def test_routine_filings_are_documents_8k_are_events(db, api):
    run_all(db, [sec()], now_fn=lambda: NOW)
    events = api.get("/api/events?demo=false").json()
    assert {e["kind"] for e in events} == {"event"} and len(events) == 2  # NVDA 8-K, XOM 8-K
    docs = api.get("/api/events?demo=false&kind=document").json()
    assert len(docs) == 1 and "10-Q" in docs[0]["title"] and docs[0]["kind"] == "document"
    assert len(api.get("/api/events?demo=false&kind=all").json()) == 3


def test_document_records_are_preserved_with_sources(db, api):
    run_all(db, [sec()], now_fn=lambda: NOW)
    doc = api.get("/api/events?demo=false&kind=document").json()[0]
    d = api.get(f"/api/events/{doc['id']}").json()
    assert d["sources"][0]["source_type"] == "primary_filing" and d["sources"][0]["url"].startswith("https://www.sec.gov/")
    assert doc["importance_score"] == 0  # belge: piyasa önem puanı yok


def test_eia_points_are_indicators_not_events(db, api):
    run_all(db, [eia()], now_fn=lambda: NOW)
    assert api.get("/api/events?demo=false").json() == []  # varsayılan listede yok
    ind = api.get("/api/events?demo=false&kind=indicator").json()
    assert len(ind) == 4 and all(i["kind"] == "indicator" and i["importance_score"] == 0 for i in ind)
    assert all(i["title"].startswith("EIA göstergesi") for i in ind)
    # M7.0: fixture EIA periods are older than the default 7-day report window
    r = api.get("/api/report/weekly?demo=false&kind=indicator&period=all").json()
    assert "kaynak kayıtlarıdır" in r["executive_summary"] and r["filters_applied"] is True


def test_default_and_demo_views_unchanged_and_invalid_kind_422(api):
    assert len(api.get("/api/events").json()) == 5 and len(api.get("/api/events?kind=event").json()) == 5
    assert api.get("/api/events?kind=document").json() == []
    assert api.get("/api/events?kind=foo").status_code == 422
    assert api.get("/api/report/weekly").json()["filters_applied"] is False


def test_sec_item_classification_9_01_and_unknown_items():
    assert classify("8-K", "9.01") == ("exhibits_only", "Yalnızca ekler (Kalem 9.01: Finansal tablolar ve ekler)", "document")
    et, label, kind = classify("8-K", "2.02,9.01")
    assert (et, kind) == ("earnings", "event") and label == "Faaliyet sonuçları ve mali durum"
    et, label, kind = classify("8-K", "3.99")
    assert et == "other_8k" and kind == "event" and "etiket tanımlı değil" in label
    assert classify("8-K", "")[2] == "event" and "alınamadı" in classify("8-K", "")[1]
    assert classify("10-K", "")[2] == "document" and classify("6-K", "")[2] == "document"
    assert classify("20-F", "")[2] == "document"


def test_sec_8k_keeps_all_item_labels_in_claim_and_9_01_only_becomes_document(db, api):
    rows = [
        {"acc": "0001045810-26-000201", "filing": "2026-10-09", "report": "2026-10-08", "accept": "2026-10-09T13:00:00.000Z",
         "form": "8-K", "doc": "a.htm", "items": "2.02,9.01"},
        {"acc": "0001045810-26-000202", "filing": "2026-10-10", "report": "2026-10-09", "accept": "2026-10-10T13:00:00.000Z",
         "form": "8-K", "doc": "b.htm", "items": "9.01"},
    ]
    run_all(db, [sec(sec_handler_for(rows), tickers=("NVDA",))], now_fn=lambda: NOW)
    events = api.get("/api/events?demo=false").json()
    assert len(events) == 1 and events[0]["event_type"] == "earnings"
    d = api.get(f"/api/events/{events[0]['id']}").json()
    claim = d["sources"][0]["claim"]
    assert "2.02 Faaliyet sonuçları ve mali durum" in claim and "9.01 Finansal tablolar ve ekler" in claim
    docs = api.get("/api/events?demo=false&kind=document").json()
    assert len(docs) == 1 and "9.01" in docs[0]["title"]


def test_document_and_indicator_candidates_are_never_grouped_into_events(db):
    base = dict(publisher="P", title="NVIDIA Corp.: aynı başlık", published_at=datetime(2026, 10, 8, 20),
                event_type="earnings", companies=("NVIDIA Corp.",), category="us_tech")
    apply_grouping(db, [ArticleCandidate(url="https://a.example/1", **base)])
    ((_, out),) = apply_grouping(db, [ArticleCandidate(url="https://a.example/2", kind="document", **base)])
    assert out.action == "new_event"  # olay adayı gibi eşleşmedi
    ((_, out),) = apply_grouping(db, [ArticleCandidate(url="https://a.example/3", kind="event", **base)])
    assert out.action == "attached"  # olay, yalnızca kind=event olan olayla eşleşti
    ev = next(e for e in db.scalars(select(Event)) if e.kind == "event" and "NVIDIA Corp." in e.companies)
    assert {s.url for s in ev.sources} == {"https://a.example/1", "https://a.example/3"}


# ---------------- P0-4: tarih anlamları ----------------
def test_date_only_values_are_flagged_and_real_timestamps_are_not(db, api):
    run_all(db, [sec()], now_fn=lambda: NOW)
    ev = next(e for e in api.get("/api/events?demo=false").json() if "NVIDIA" in e["title"])
    assert ev["event_date_precision"] == "date" and ev["event_date"].startswith("2026-10-07T00:00:00")  # reportDate
    assert ev["published_at"] == "2026-10-08T20:15:32"  # kabul zamanı gerçek zaman damgası
    doc = api.get("/api/events?demo=false&kind=document").json()[0]
    assert doc["event_date_precision"] == "datetime" and doc["published_at"] is not None
    demo = api.get("/api/events?demo=true").json()[0]
    assert demo["event_date_precision"] == "datetime" and demo["published_at"] is not None


def test_eia_ingestion_time_is_never_presented_as_publication_date(db, api):
    run_all(db, [eia()], now_fn=lambda: NOW)
    ind = api.get("/api/events?demo=false&kind=indicator").json()[0]
    assert ind["event_date_precision"] == "date"  # dönem tarihi
    assert ind["published_at"] is None  # yayın tarihi mevcut değil
    s = api.get(f"/api/events/{ind['id']}").json()["sources"][0]
    assert s["published_at"] is None and s["first_seen_at"] is None
    assert s["published_at_estimated"] is True and s["ingested_at"] is not None  # alınma zamanı ayrı alan
    assert s["provider"] == "eia"


def test_gdelt_first_seen_is_labeled_as_such_not_as_publication(db, api):
    run_all(db, [gdelt()], now_fn=lambda: NOW)
    ev = api.get("/api/events?demo=false").json()[0]
    assert ev["published_at"] is None
    s = api.get(f"/api/events/{ev['id']}").json()["sources"][0]
    assert s["published_at"] is None and s["first_seen_at"] == "2026-10-11T08:30:00"
    assert s["published_at_estimated"] is True


def test_event_published_at_uses_only_real_publication_times(db, api):
    base = dict(publisher="P", title="NVIDIA Corp. test", event_type="earnings", companies=("NVIDIA Corp.",),
                category="us_tech", event_date=datetime(2026, 10, 8, 12))
    apply_grouping(db, [ArticleCandidate(url="https://g.example/1", published_at=datetime(2026, 10, 8, 9),
                                         published_at_estimated=True, **base)])
    ev = api.get("/api/events?demo=false").json()[0]
    assert ev["published_at"] is None
    apply_grouping(db, [ArticleCandidate(url="https://g.example/2", published_at=datetime(2026, 10, 8, 15), **base)])
    ev = api.get("/api/events?demo=false").json()[0]
    assert ev["published_at"] == "2026-10-08T15:00:00"  # tahmini 09:00 değil, gerçek 15:00


def test_unnormalized_raw_records_keep_reason_note(db):
    run_all(db, [gdelt()], now_fn=lambda: NOW)
    notes = {r.provider_id: r.note for r in db.scalars(select(RawRecord))}
    assert "belirsiz" in notes["https://site-b.example/x2"]  # başlıkta izlenen şirket yok
    assert "eksik alan" in notes["https://site-c.example/x3"]
    assert notes["https://site-a.example/x1"] is None


def test_indicators_with_equal_scores_are_listed_newest_period_first(db, api):
    http, _ = client(lambda req: json_resp(eia_body(req.url.params["facets[series][]"])), secrets=("K",))
    run_all(db, [EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW)], days=90, now_fn=lambda: NOW)
    dates = [e["event_date"] for e in api.get("/api/events?demo=false&kind=indicator").json()]
    assert len(dates) == 3 and dates == sorted(dates, reverse=True)
