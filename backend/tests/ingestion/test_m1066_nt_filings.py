"""M10.66: NT 10-Q / NT 10-K (Form 12b-25, geç dosyalama bildirimi) belge olarak toplanır, rapora olay olarak girmez."""
from app.ingestion.base import Window
from app.ingestion.classify import topic_for
from app.ingestion.runner import run_all
from app.ingestion.sec_edgar import DEFAULT_FORMS, SecEdgarAdapter, classify

from .helpers import NOW, client, sec_handler_for

ROWS = [  # örnek EDGAR "recent" sütunları; ağ yok
    {"acc": "0001045810-26-000201", "filing": "2026-10-09", "report": "2026-10-09",
     "accept": "2026-10-09T21:05:00.000Z", "form": "NT 10-Q", "doc": "nt10q.htm"},
    {"acc": "0001045810-26-000202", "filing": "2026-10-10", "report": "2026-07-31",
     "accept": "2026-10-10T21:05:00.000Z", "form": "NT 10-K", "doc": "nt10k.htm"},
    {"acc": "0001045810-26-000203", "filing": "2026-10-10", "accept": "2026-10-10T22:00:00.000Z",
     "form": "NT 20-F", "doc": "nt20f.htm"},  # varsayılan listede yok -> alınmaz
    {"acc": "0001045810-26-000204", "filing": "2026-10-11", "report": "2026-10-10",
     "accept": "2026-10-11T13:00:00.000Z", "form": "8-K", "doc": "8k.htm", "items": "2.02"},
]


def sec():
    http, _ = client(sec_handler_for(ROWS), max_retries=0)
    return SecEdgarAdapter("T t@example.com", ["NVDA"], http, now=lambda: NOW)


def test_classify_nt_forms_as_late_filing_documents():
    for form in ("NT 10-Q", "NT 10-K"):
        et, label, kind = classify(form, "")
        assert (et, kind) == ("late_filing_notice", "document") and form in label and "12b-25" in label
    assert topic_for("late_filing_notice") == "routine_document"
    assert {"NT 10-Q", "NT 10-K"} <= set(DEFAULT_FORMS) and "NT 20-F" not in DEFAULT_FORMS


def test_adapter_matches_spaced_form_names_exactly():
    a = sec()
    raws = a.fetch(Window(NOW.replace(day=1), NOW))
    assert sorted(r.payload["form"] for r in raws) == ["8-K", "NT 10-K", "NT 10-Q"]
    nt = a.normalize(next(r for r in raws if r.payload["form"] == "NT 10-Q"))
    assert nt.kind == "document" and nt.event_type == "late_filing_notice" and nt.score_inputs == {}
    assert nt.source_type == "primary_filing" and nt.url.endswith("/1045810/000104581026000201/nt10q.htm")
    assert nt.title == "NVIDIA Corp.: NT 10-Q — Geç dosyalama bildirimi (NT 10-Q, Form 12b-25)"
    assert nt.claim == "Form NT 10-Q"  # canlı EDGAR'da NT reportDate = dosyalama günü (2026-12-04 NVDA); dönem gibi gösterilmez
    assert nt.event_date == nt.published_at


def test_nt_filings_are_documents_and_stay_out_of_weekly_report(db, api):
    run_all(db, [sec()], now_fn=lambda: NOW)
    events = api.get("/api/events?demo=false").json()
    assert [e["title"] for e in events] == ["NVIDIA Corp.: 8-K — Faaliyet sonuçları ve mali durum"]
    docs = api.get("/api/events?demo=false&kind=document").json()
    assert sorted(d["title"].split(": ")[1].split(" —")[0] for d in docs) == ["NT 10-K", "NT 10-Q"]
    assert all(d["importance_score"] == 0 for d in docs)
    rep = api.get("/api/report/weekly?demo=false&period=all").json()
    assert all("NT 10-" not in e["title"] for e in rep["events"])
    assert all("NT 10-" not in h["title"] for h in rep.get("top_events", []))
