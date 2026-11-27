"""GERÇEK AĞ testleri. Varsayılan olarak ÇALIŞMAZ:  pytest -m network

Yalnızca yapı/biçim doğrular (veri içeriği değil). Anahtar/kimlik yoksa ilgili test atlanır.
Kota dostu: her test tek (SEC için iki) istek yapar.
"""
import os
from datetime import UTC, datetime, timedelta

import pytest

from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import Window
from app.ingestion.eia import EiaAdapter
from app.ingestion.errors import ProviderUnavailable, QuotaExceeded
from app.ingestion.gdelt import GdeltAdapter
from app.ingestion.http import HttpClient
from app.ingestion.sec_edgar import SecEdgarAdapter

pytestmark = pytest.mark.network
NOW = datetime.now(UTC).replace(tzinfo=None)
WINDOW = Window(since=NOW - timedelta(days=30), until=NOW)


def need(var):
    v = os.environ.get(var)
    if not v:
        pytest.skip(f"{var} ayarlı değil")
    return v


def test_live_sec_edgar():
    ua = need("SEC_USER_AGENT")
    adapter = SecEdgarAdapter(ua, ["NVDA"], HttpClient(headers={"User-Agent": ua}, min_interval=0.2))
    raws = adapter.fetch(WINDOW)
    for r in raws:
        c = adapter.normalize(r)
        assert c is None or (c.url.startswith("https://www.sec.gov/Archives/") and c.published_at)


def test_live_eia():
    """Doğrulanmış tek seri (WCESTUS1), 3 satır, tek istek. Rota/seri/birim/tarih biçimi değişirse burada görülür."""
    key = need("EIA_API_KEY")
    adapter = EiaAdapter(key, HttpClient(secrets=(key,), min_interval=1.0, max_retries=0), rows=3)
    raws = adapter.fetch(Window(since=NOW - timedelta(days=60), until=NOW))
    assert not adapter.warnings and adapter.failed == 0, adapter.warnings
    assert 1 <= len(raws) <= 3
    for r in raws:
        assert r.payload["series_id"] == "WCESTUS1" and r.payload["units"] == "MBBL"
        c = adapter.normalize(r)
        assert c is not None and c.kind == "indicator" and c.event_date.hour == 0
        assert key not in repr(r.payload) and key not in c.claim


def test_live_alpha_vantage_news_on_this_key():
    key = need("ALPHA_VANTAGE_API_KEY")
    adapter = AlphaVantageAdapter(key, ["NVDA"], HttpClient(secrets=(key,)), max_requests=1)
    try:
        raws = adapter.fetch(WINDOW)
    except (ProviderUnavailable, QuotaExceeded) as exc:
        pytest.skip(f"Bu anahtarla kullanılamıyor: {exc}")  # ücretsiz planda erişilemezse zorunlu değil
    assert isinstance(raws, list)


def test_live_gdelt():
    if os.environ.get("GDELT_LIVE") != "1":
        pytest.skip("GDELT_LIVE=1 ile açın (hız limiti dokümante edilmediği için bilinçli)")
    adapter = GdeltAdapter(True, HttpClient(min_interval=6.0), max_records=5)
    raws = adapter.fetch(Window(since=NOW - timedelta(days=1), until=NOW))
    assert isinstance(raws, list)


def test_live_official_rss_federal_reserve_and_sec():
    """Resmî duyuru akışları: akış başına tek istek, anahtarsız. SEC akışı SEC_USER_AGENT (ortam değişkeni) ister."""
    from app.ingestion.official_rss import FEEDS, OfficialRssAdapter

    ua = os.environ.get("SEC_USER_AGENT")
    clients = {"generic": HttpClient(headers={"User-Agent": "HaberTakip/0.1 (kisisel arastirma; resmi RSS)"}, min_interval=1.0, max_retries=0)}
    feeds = [f for f in FEEDS if f.client == "generic" and f.key == "fed_monetary"]
    if ua and "@" in ua:
        clients["sec"] = HttpClient(headers={"User-Agent": ua}, min_interval=0.3, max_retries=0, secrets=(ua,))
        feeds += [f for f in FEEDS if f.client == "sec"]
    adapter = OfficialRssAdapter(True, clients, feeds=feeds, max_items=3)
    raws = adapter.fetch(Window(since=NOW - timedelta(days=120), until=NOW))
    assert adapter.failed == 0, adapter.warnings
    assert raws
    for r in raws:
        c = adapter.normalize(r)
        assert c is not None and c.url.startswith("https://") and c.published_at_estimated is False
        assert ua is None or ua not in repr(r.payload)


def test_live_company_feed_amd_ir():
    """Şirket IR akışı (AMD): tek istek, anahtarsız. Şirket akış sahibinden gelir; kaynak türü company_pr."""
    from app.ingestion.official_rss import FEEDS, OfficialRssAdapter

    feed = next(f for f in FEEDS if f.key == "amd_ir")
    clients = {"generic": HttpClient(headers={"User-Agent": "HaberTakip/0.1 (kisisel arastirma; resmi RSS)"}, min_interval=1.0, max_retries=0)}
    adapter = OfficialRssAdapter(True, clients, feeds=[feed], max_items=3)
    raws = adapter.fetch(Window(since=NOW - timedelta(days=120), until=NOW))
    assert adapter.failed == 0, adapter.warnings
    assert raws
    for r in raws:
        c = adapter.normalize(r)
        assert c is not None and c.source_type == "company_pr" and c.companies == ("Advanced Micro Devices, Inc.",)
        assert c.url.startswith("https://ir.amd.com/") and c.published_at_estimated is False
