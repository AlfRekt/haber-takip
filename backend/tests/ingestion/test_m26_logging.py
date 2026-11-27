"""M2.6 P1-8: ham HTTP hata metinleri (URL, API anahtarı) loglara ve kayıtlara girmemeli."""
import logging

import httpx
import pytest
from sqlalchemy import select

from app.ingestion.base import SourceAdapter
from app.ingestion.eia import ALL_SERIES, EiaAdapter
from app.ingestion.errors import ProviderError
from app.ingestion.http import HttpClient, scrub
from app.ingestion.runner import run_all
from app.models import IngestionRun

from .helpers import NOW, client, eia_body, json_resp

SECRET = "TOPSECRET-EIA-KEY-123"
LEAKY = f"https://api.eia.gov/v2/petroleum/stoc/wstk/data/?api_key={SECRET}&frequency=weekly"


def test_scrub_masks_key_like_query_params():
    s = scrub(f"GET {LEAKY} failed; also token=abc&x=1 apikey=zzz")
    assert SECRET not in s and "api_key=***" in s and "token=***" in s and "apikey=***" in s and "frequency=weekly" in s


@pytest.mark.parametrize("exc", [
    httpx.InvalidURL(f"Invalid URL {LEAKY}"),
    httpx.TooManyRedirects(f"Exceeded redirects for {LEAKY}"),
    httpx.DecodingError(f"bad body from {LEAKY}"),
    RuntimeError(f"boom {LEAKY}"),
])
def test_unexpected_http_exceptions_become_clean_provider_errors(exc):
    def handler(req):
        raise exc

    http, _ = client(handler, secrets=(SECRET,), max_retries=0)
    with pytest.raises(ProviderError) as e:
        http.get("https://api.eia.gov/v2/x/data/", {"api_key": SECRET})
    msg = str(e.value)
    assert SECRET not in msg and "api_key" not in msg and type(exc).__name__ in msg
    assert e.value.__cause__ is None  # özgün istisna (URL'li metin) zincirde taşınmaz


def test_timeout_message_has_no_url_query():
    def handler(req):
        raise httpx.ReadTimeout(f"timeout for {LEAKY}", request=req)

    http, _ = client(handler, secrets=(SECRET,), max_retries=0)
    with pytest.raises(ProviderError) as e:
        http.get("https://api.eia.gov/v2/x/data/", {"api_key": SECRET})
    assert SECRET not in str(e.value) and e.value.__cause__ is None


def test_httpx_request_logging_does_not_leak_key_at_info_level(caplog):
    http = HttpClient(transport=httpx.MockTransport(lambda r: json_resp({})), secrets=(SECRET,))
    with caplog.at_level(logging.INFO):
        http.get("https://api.eia.gov/v2/x/data/", {"api_key": SECRET})
    assert SECRET not in caplog.text
    assert logging.getLogger("httpx").level >= logging.WARNING


def test_redacting_filter_cleans_records_on_ingestion_loggers(caplog):
    with caplog.at_level(logging.WARNING):
        logging.getLogger("ingestion").warning("istek: %s", LEAKY)
        logging.getLogger("httpx").warning("HTTP Request: GET %s", LEAKY)
    assert SECRET not in caplog.text and "api_key=***" in caplog.text


class LeakyAdapter(SourceAdapter):
    name, display_name, terms_url = "leaky", "Leaky", "https://x.example"

    def is_configured(self): return True
    def fetch(self, window): raise RuntimeError(f"iç hata: {LEAKY}")
    def normalize(self, raw): return None


def test_runner_never_logs_or_stores_raw_exception_text(live_db, caplog):
    with caplog.at_level(logging.DEBUG):
        (r,) = run_all(live_db, [LeakyAdapter()], now_fn=lambda: NOW)
    assert r.status == "error" and r.message == "Beklenmeyen hata (RuntimeError)"
    assert SECRET not in caplog.text and "api_key" not in caplog.text
    assert SECRET not in live_db.scalar(select(IngestionRun.message))
    assert any("RuntimeError" in rec.getMessage() for rec in caplog.records)  # hata türü yine de loglanır


def test_eia_server_error_flow_leaves_no_secret_in_report_warnings_or_db(live_db, caplog):
    def handler(req):
        if req.url.params["facets[series][]"] == "WCESTUS1":
            raise httpx.InvalidURL(f"x {req.url}")  # tam URL (anahtarlı) istisna metninde
        return json_resp(eia_body(req.url.params["facets[series][]"]))

    http, _ = client(handler, secrets=(SECRET,), max_retries=0)
    with caplog.at_level(logging.DEBUG):
        (r,) = run_all(live_db, [EiaAdapter(SECRET, http, series=ALL_SERIES, now=lambda: NOW)], now_fn=lambda: NOW)
    assert r.status == "partial"
    stored = live_db.scalar(select(IngestionRun.message))
    assert SECRET not in r.message and SECRET not in stored and SECRET not in caplog.text
    assert "WCESTUS1" in r.message


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s
