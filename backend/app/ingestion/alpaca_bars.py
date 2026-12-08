"""M10.30: Alpaca Market Data günlük kapanış fiyatları — yalnız tahmin takibi için (kurul kararı 2026-12-07:
"Alpaca prices + new table").

`GET https://data.alpaca.markets/v2/stocks/bars?symbols=&timeframe=1Day&start=&end=&feed=iex&adjustment=all&limit=&page_token=`
  * Anahtarlar YALNIZCA `APCA-API-KEY-ID` / `APCA-API-SECRET-KEY` başlıklarında (URL/log/hata mesajına girmez; HttpClient
    `secrets` ile maskeler). Basic ($0) plan: `feed=iex` (tek borsa; konsolide kapanıştan biraz farklı olabilir).
  * Yanıt: `{"bars": {"NVDA": [{"t": "2026-12-01T05:00:00Z", "c": 123.4, ...}]}, "next_page_token": ...}`. Günlük çubuğun
    `t` alanı New York gün başının UTC karşılığıdır → tarih `t[:10]`.
  * MSA: kişisel/ticari olmayan kullanım, yeniden dağıtım yok, veriyi saklayabilen harici YZ araçlarına verilmez. Fiyatlar yalnız
    yerel veritabanında tutulur; Git'e girmez.
"""
from datetime import date

from .errors import ProviderError
from .http import HttpClient

URL = "https://data.alpaca.markets/v2/stocks/bars"
FEED = "iex"
SOURCE_LABEL = "Alpaca Market Data (IEX, düzeltilmiş günlük kapanış)"
# M10.32: IEX geçmişi ~2020-08'de başlıyor (canlı deneme 2026-12-07: SPY 2016-01 ve 2020-07 boş, 2020-09-01 dolu). SIP
# (konsolide) Basic planda 2016-01-04'ten itibaren yanıt verdi; yalnız geçmiş kapanışlar istenir (bitiş = dün).
SIP_FEED = "sip"
SIP_SOURCE_LABEL = "Alpaca Market Data (SIP, düzeltilmiş günlük kapanış)"
PAGE_LIMIT = 10000
MAX_PAGES = 5
MIN_INTERVAL_SECONDS = 0.5  # Basic: 200 istek/dk


def parse_bars(body) -> tuple[dict[str, list[tuple[date, float]]], str | None]:
    if not isinstance(body, dict) or not isinstance(body.get("bars"), dict):
        raise ProviderError("alpaca_bars: beklenmeyen yanıt biçimi")
    out: dict[str, list[tuple[date, float]]] = {}
    for sym, bars in body["bars"].items():
        rows = []
        for b in bars or []:
            try:
                d, c = date.fromisoformat(str(b["t"])[:10]), float(b["c"])
            except (KeyError, TypeError, ValueError):
                continue  # bozuk çubuk atlanır, fiyat uydurulmaz
            if c > 0:
                rows.append((d, c))
        out[str(sym).upper()] = rows
    return out, body.get("next_page_token") or None


def fetch_daily_closes(http: HttpClient, symbols: list[str], start: date, end: date,
                       max_pages: int = MAX_PAGES, feed: str = FEED) -> dict[str, list[tuple[date, float]]]:
    """Sembol → [(tarih, kapanış)] (artan tarih). Veri yoksa sembol boş liste döner."""
    result: dict[str, list[tuple[date, float]]] = {s: [] for s in symbols}
    token = None
    for _ in range(max_pages):
        params = {"symbols": ",".join(symbols), "timeframe": "1Day", "start": start.isoformat(), "end": end.isoformat(),
                  "feed": feed, "adjustment": "all", "limit": PAGE_LIMIT, "sort": "asc"}
        if token:
            params["page_token"] = token
        page, token = parse_bars(http.get_json(URL, params))
        for sym, rows in page.items():
            result.setdefault(sym, []).extend(rows)
        if not token:
            break
    return {s: sorted(set(rows)) for s, rows in result.items()}


def build_http(settings, http_factory) -> HttpClient | None:
    key_id, secret = settings.alpaca_api_key_id, settings.alpaca_api_secret_key
    if not (http_factory and key_id and secret):
        return None
    return http_factory(headers={"APCA-API-KEY-ID": key_id, "APCA-API-SECRET-KEY": secret},
                        min_interval=MIN_INTERVAL_SECONDS, secrets=(key_id, secret))
