"""Mock HTTP yardımcıları ve ELLE YAZILMIŞ örnek yanıtlar (canlı yanıttan yakalanmadı)."""
from datetime import datetime

import httpx

from app.ingestion.http import HttpClient

NOW = datetime(2026, 10, 12, 12, 0, 0)


def client(handler, **kw) -> tuple[HttpClient, list[float]]:
    sleeps: list[float] = []
    kw.setdefault("sleep", sleeps.append)
    return HttpClient(transport=httpx.MockTransport(handler), **kw), sleeps


def json_resp(data, status=200, headers=None):
    return httpx.Response(status, json=data, headers=headers)


# ---------- SEC ----------
TICKERS_JSON = {
    "0": {"cik_str": 1045810, "ticker": "NVDA", "title": "NVIDIA CORP"},
    "1": {"cik_str": 34088, "ticker": "XOM", "title": "EXXON MOBIL CORP"},
}


def submissions(name="NVIDIA CORP"):
    return {
        "name": name,
        "filings": {"recent": {
            "accessionNumber": ["0001045810-26-000101", "0001045810-26-000090", "0001045810-26-000102", "0001045810-26-000103"],
            "filingDate": ["2026-10-08", "2026-08-20", "2026-10-09", "2026-10-10"],
            "reportDate": ["2026-10-07", "2026-08-19", "", "2026-09-30"],
            "acceptanceDateTime": ["2026-10-08T20:15:32.000Z", "2026-08-20T20:00:00.000Z", "2026-10-09T13:00:00.000Z", "2026-10-10T21:30:00.000Z"],
            "form": ["8-K", "8-K", "4", "10-Q"],
            "primaryDocument": ["nvda-8k.htm", "old-8k.htm", "form4.xml", "nvda-10q.htm"],
            "items": ["2.02,9.01", "5.02", "", ""],
        }},
    }


def sec_handler(request: httpx.Request):
    url = str(request.url)
    if url.endswith("company_tickers.json"):
        return json_resp(TICKERS_JSON)
    if "CIK0001045810" in url:
        return json_resp(submissions())
    if "CIK0000034088" in url:
        return json_resp(submissions("EXXON MOBIL CORP") | {"filings": {"recent": {
            "accessionNumber": ["0000034088-26-000007"], "filingDate": ["2026-10-09"], "reportDate": ["2026-10-08"],
            "acceptanceDateTime": ["2026-10-09T12:00:00.000Z"], "form": ["8-K"], "primaryDocument": ["xom-8k.htm"],
            "items": ["2.05"]}}})
    return httpx.Response(404)


# ---------- EIA ----------
def eia_body(series_id="WCESTUS1", rows=None):
    rows = rows if rows is not None else [
        {"period": "2026-10-02", "series": series_id, "value": "425500", "units": "MBBL", "series-description": "x"},
        {"period": "2026-09-25", "series": series_id, "value": "423900", "units": "MBBL"},
        {"period": "2026-09-18", "series": series_id, "value": "421000", "units": "MBBL"},
    ]
    return {"response": {"total": str(len(rows)), "dateFormat": "YYYY-MM-DD", "frequency": "weekly", "data": rows}}


# ---------- Alpha Vantage ----------
AV_FEED = {"feed": [
    {"title": "Nvidia supplier update", "url": "https://news.example/nvda-1", "time_published": "20261010T143000",
     "source": "Örnek Haber", "source_domain": "news.example", "summary": "(kopyalanmaz)",
     "ticker_sentiment": [{"ticker": "NVDA", "relevance_score": "0.8", "ticker_sentiment_score": "0.3"}]},
    {"title": "Chip market notes", "url": "https://news.example/nvda-2", "time_published": "20261010T150000",
     "source": "Başka Haber", "ticker_sentiment": [{"ticker": "NVDA", "relevance_score": "0.6"}]},
    {"title": "Bozuk kayıt", "url": "https://news.example/bad", "time_published": "tarih-degil"},
]}


# ---------- GDELT ----------
GDELT_BODY = {"articles": [
    {"url": "https://site-a.example/x1", "title": "Exxon announces new project", "seendate": "20261011T083000Z",
     "domain": "site-a.example", "language": "English", "sourcecountry": "United States"},
    {"url": "https://site-b.example/x2", "title": "Unrelated sports story", "seendate": "20261011T090000Z", "domain": "site-b.example"},
    {"url": "https://site-c.example/x3", "title": "Alibaba cloud expansion", "seendate": "bozuk", "domain": "site-c.example"},
]}


def sec_rows(rows, name="NVIDIA CORP"):
    """rows: [{acc, filing, report, accept, form, doc, items}] -> sütunlu submissions yanıtı"""
    cols = {"accessionNumber": "acc", "filingDate": "filing", "reportDate": "report", "acceptanceDateTime": "accept",
            "form": "form", "primaryDocument": "doc", "items": "items"}
    return {"name": name, "filings": {"recent": {k: [r.get(v, "") for r in rows] for k, v in cols.items()}}}


def sec_handler_for(rows):
    def handler(request):
        url = str(request.url)
        if url.endswith("company_tickers.json"):
            return json_resp(TICKERS_JSON)
        if "CIK0001045810" in url:
            return json_resp(sec_rows(rows))
        return httpx.Response(404)
    return handler
