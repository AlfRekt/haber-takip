"""Alpaca Market Data `news` adaptörü (M9.1) — haber TOPLAYICISI; varsayılan KAPALI (`ALPACA_NEWS_ENABLED=false`).

Resmî kaynaklar (2026-12-01 okundu; ayrıntı docs/DATA_SOURCES.md "M9.0" ve "M9.0 ek"):
  * `GET https://data.alpaca.markets/v1beta1/news?symbols=&start=&limit=&sort=&page_token=`; anahtarlar YALNIZCA
    `APCA-API-KEY-ID` / `APCA-API-SECRET-KEY` başlıklarında (URL/log/hata mesajına girmez). Sayfa başına en çok 50,
    devamı `next_page_token`. Alanlar `id, headline, author, created_at, updated_at, summary, content, url, symbols, source,
    images`. Basic plan: geçmiş API 200 istek/dk; gerçek zamanlı yetki yoksa bitiş "15 minutes before the current time".
  * MSA (Oct 19, 2026): kişisel/ticari olmayan kullanım, yeniden dağıtım yok (§6(b), §9(a)); §9(i) veriyi saklayabilen/eğitimde
    kullanabilen AI araçlarına vermek yasak → harici AI `prohibited`, yerel model serbest (permissions.py).

Bu bir TOPLAYICIDIR (`source` ör. `benzinga`): özgün muhabirlik doğrulanmadı → `news_aggregated` (bağımsız teyit SAYILMAZ).
Saklanan: başlık, orijinal haber URL'si, `source` (yayıncı), `author` (yalnız ham kayıtta), `created_at`, kimlik, semboller ve
en çok 280 karakterlik `summary` alıntısı (ham kayıtta, `source`'a atfedilir). `content` (tam metin) ve `images` SAKLANMAZ.
Yayıncı = `source`: yazar adı yayıncı dizesine katılmaz; aksi hâlde aynı akış her yazar için ayrı "yayıncı" görünürdü.
Şirket eşleşmesi (Finnhub deseni): sembol `symbols` listesinde VE şirket başlıkta anılmalı; en çok 3 izlenen şirket.
"""
import re
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .classify import classify_source
from .gnews import _parse_published
from .http import HttpClient
from .watchlist import WATCHLIST, match_companies, parse_tickers, provisional_inputs_for_title

URL = "https://data.alpaca.markets/v1beta1/news"
PAGE_MAX = 50  # API: sayfa başına en çok 50
MAX_ITEMS_CAP = 50  # çalıştırma başına mutlak tavan
MAX_PAGES = 2  # çalıştırma başına istek tavanı
SUMMARY_MAX = 280
MAX_RELATED = 3
MIN_INTERVAL_SECONDS = 0.5  # Basic: 200 istek/dk


class AlpacaNewsAdapter(SourceAdapter):
    name = "alpaca"
    display_name = "Alpaca Market Data News (toplayıcı; Benzinga vb.)"
    terms_url = "https://files.alpaca.markets/disclosures/library/Alpaca+-+Market+Data+-+Master+Services+Agreement.pdf"
    config_hint = ("ALPACA_NEWS_ENABLED=true, ALPACA_API_KEY_ID ve ALPACA_API_SECRET_KEY gerekir (varsayılan kapalı). Basic plan: "
                   "kişisel/ticari olmayan kullanım, yeniden dağıtım yok, harici AI'ye gönderim yok. Anahtarlar yalnızca backend/.env.")

    def __init__(self, key_id: str | None, secret: str | None, tickers: list[str], http: HttpClient | None, *,
                 enabled: bool = False, max_items: int = MAX_ITEMS_CAP, now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.key_id, self.secret, self.http, self.enabled, self._now = key_id, secret, http, bool(enabled), now
        self.tickers = [t for t in tickers if t in WATCHLIST]  # yalnızca izlenen şirketler sorgulanır
        self.max_items = max(1, min(int(max_items), MAX_ITEMS_CAP))

    def is_configured(self) -> bool:
        return self.enabled and bool(self.key_id) and bool(self.secret)

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        records: list[RawRecord] = []
        token = None
        for _ in range(MAX_PAGES):
            self.attempted += 1  # birim = sayfa isteği (bozuk 2. sayfa, 1. sayfanın kayıtlarını düşürmez → partial)
            params = {"symbols": ",".join(self.tickers), "start": window.since.strftime("%Y-%m-%dT%H:%M:%SZ"),
                      "limit": str(min(PAGE_MAX, self.max_items - len(records))), "sort": "desc", "include_content": "false"}
            if token:
                params["page_token"] = token
            body = self.http.get_json(URL, params)  # 401/403/429/ağ hataları koşucuya çıkar (tek birim)
            if not isinstance(body, dict) or not isinstance(body.get("news"), list):
                self.failed += 1
                self.warnings.append("beklenmeyen yanıt biçimi")
                break
            for it in body["news"]:
                if not isinstance(it, dict) or it.get("id") in (None, "") or len(records) >= self.max_items:
                    continue  # kimliksiz kayıt tekrar kontrolüne giremez
                summary = it.get("summary") if isinstance(it.get("summary"), str) else ""
                # YALNIZCA izin verilen alanlar: content/images ham kayda bile girmez
                records.append(RawRecord(self.name, str(it["id"]), fetched_at, {
                    "id": it["id"], "headline": it.get("headline"), "url": it.get("url"), "source": it.get("source"),
                    "author": it.get("author"), "created_at": it.get("created_at"), "symbols": it.get("symbols"),
                    "summary_excerpt": summary.strip()[:SUMMARY_MAX] or None,
                }))
            token = body.get("next_page_token")
            if not token or len(records) >= self.max_items:
                break
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        headline = p.get("headline").strip() if isinstance(p.get("headline"), str) else ""
        url = p.get("url").strip() if isinstance(p.get("url"), str) else ""
        if not headline:
            self.skip_reasons[raw.provider_id] = "başlık yok"
            return None
        if not re.match(r"^https?://", url):
            self.skip_reasons[raw.provider_id] = "orijinal haber URL'si yok (Alpaca `url` boş)"
            return None
        if any(s and s in url for s in (self.key_id, self.secret)) or re.search(r"[?&](token|api_?key)=", url, re.I):
            self.skip_reasons[raw.provider_id] = "URL anahtar/token içeriyor: saklanmadı"
            return None
        published = _parse_published(p.get("created_at"))
        if published is None:
            self.skip_reasons[raw.provider_id] = "yayın zamanı yok/geçersiz (uydurulmadı)"
            return None
        publisher = p.get("source").strip() if isinstance(p.get("source"), str) else ""
        if not publisher:
            self.skip_reasons[raw.provider_id] = "yayıncı (`source`) yok: olaya bağlanmadı"
            return None
        raw_symbols = p.get("symbols") if isinstance(p.get("symbols"), list) else []
        symbols = [s.strip().upper() for s in raw_symbols if isinstance(s, str)]
        in_title = {c.ticker for c in match_companies(headline)}
        watched = [t for t in dict.fromkeys(symbols) if t in WATCHLIST and t in in_title]
        if not watched:
            self.skip_reasons[raw.provider_id] = "şirket eşleşmesi belirsiz: başlık `symbols` içindeki izlenen bir şirketi anmıyor"
            return None
        if len(watched) > MAX_RELATED:
            self.skip_reasons[raw.provider_id] = f"şirket eşleşmesi belirsiz: {len(watched)} izlenen şirket anılıyor (genel özet/derleme)"
            return None
        companies = [WATCHLIST[t] for t in watched]
        first = companies[0]
        cls = classify_source(headline, publisher, "news_aggregated")
        return ArticleCandidate(
            url=url, publisher=publisher, title=headline, published_at=published, event_date=None,
            source_type="news_aggregated", category=first.category, event_type=cls.event_type,
            companies=tuple(c.name for c in companies), sectors=(first.sector,), countries=(first.country,),
            tickers=tuple((t, "alpaca_symbols") for t in watched),
            provider=self.name, external_id=raw.provider_id, published_at_estimated=False, kind=cls.kind,
            score_inputs=provisional_inputs_for_title(cls.event_type, True, headline) if cls.kind == "event" else {},
            classification_note=cls.note,
        )


def build(settings, http_factory) -> AlpacaNewsAdapter:
    key_id, secret = settings.alpaca_api_key_id, settings.alpaca_api_secret_key
    enabled = bool(settings.alpaca_news_enabled)
    http = (http_factory(headers={"APCA-API-KEY-ID": key_id, "APCA-API-SECRET-KEY": secret},
                         min_interval=MIN_INTERVAL_SECONDS, secrets=(key_id, secret))
            if (http_factory and key_id and secret and enabled) else None)
    return AlpacaNewsAdapter(key_id, secret, parse_tickers(settings.alpaca_news_symbols), http, enabled=enabled,
                             max_items=settings.alpaca_news_max_items)
