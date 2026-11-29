"""GNews `search` adaptörü (M4) — İSTEĞE BAĞLI haber toplayıcısı; varsayılan KAPALI (`GNEWS_ENABLED=false`).

Resmî kaynaklar (2026-11-17, tarayıcıyla okundu):
  * Şartlar https://gnews.io/legal/terms-of-service (Last Updated 2026-10-18): ücretsiz plan yalnızca kişisel, akademik,
    değerlendirme ve diğer TİCARİ OLMAYAN kullanım; "reasonable caching" serbest; rakip hizmet/yeniden dağıtım/limit aşma
    amaçlı sistematik veritabanı yasak; üçüncü taraf içerik telifi sahiplerinde; atıf "appreciated but not required".
  * Fiyat https://gnews.io/pricing: ücretsiz plan 100 istek/gün, istek başına en çok 10 makale, 12 SAAT GECİKME, son 30 gün,
    içerik 250 karaktere kesik.
  * Belgeler https://docs.gnews.io (2026-11-11): `GET /api/v4/search?q=&lang=&max=&from=`; anahtar `apikey` sorgusu YA DA
    `X-Api-Key` başlığı → burada YALNIZCA BAŞLIK (anahtar URL/log/hata mesajına girmez); ücretsiz planda saniyede 1 istek
    (aşımda 429); 403 = e-posta doğrulanmamış VEYA günlük kota dolmuş; alanlar `id, title, description, content, url, image,
    publishedAt (UTC ISO 8601), lang, source{id,name,url,country}`.
CANLI DOĞRULAMA (2026-11-17, tek istek `q=NVIDIA&lang=en&max=10`, HTTP 200): 10 makale, 9 yayıncı; tüm makalelerde `title`,
`publishedAt`, `source.name`, `source.url` vardı; en yeni makale istekten ~12,1 saat önce (ücretsiz plan gecikmesiyle uyumlu).
`publishedAt`'ın gerçek yayın zamanı olduğu ve ajans kopyalarının ayrıştığı BAĞIMSIZ DOĞRULANMADI.

Bu bir TOPLAYICIDIR: özgün yayıncı/ajans kopyası bağımsızlığı bilinmez → `news_aggregated` (doğrulamada toplamda TEK bağımsız
kaynak; bağımsız teyit sayılmaz). Saklanan YALNIZCA: başlık, makale URL'si, özgün yayıncı adı (`source.name`), `publishedAt`,
kimlik ve sorgulanan sembol. `description`, `content` ve `image` SAKLANMAZ.
Şirket eşleşmesi: sorgu izlenen şirketin ayırt edici takma adıyla yapılır; kayıt yalnızca BAŞLIK o şirketi anıyorsa (ve en çok 3
izlenen şirket anılıyorsa) bağlanır. Yayıncı adı yoksa/belirsizse kayıt ham saklanır ama olaya bağlanmaz.
"""
import re
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from ..verification import aggregated_source_type
from .base import RawRecord, SourceAdapter, Window
from .classify import classify_source
from .errors import ProviderAuthError, ProviderError, RateLimited
from .http import HttpClient
from .watchlist import WATCHLIST, match_companies, parse_tickers, provisional_inputs_for_title

URL = "https://gnews.io/api/v4/search"
FREE_MAX_PER_REQUEST = 10  # ücretsiz plan üst sınırı
MAX_REQUESTS_CAP = 10  # çalıştırma başına mutlak tavan (günlük kota 100)
MIN_INTERVAL_SECONDS = 1.1  # ücretsiz plan: saniyede en çok 1 istek
MAX_RELATED = 3
_BAD_PUBLISHERS = {"", "unknown", "bilinmiyor", "gnews", "gnews api"}


def _parse_published(v) -> datetime | None:
    """`publishedAt` UTC ISO 8601 (ör. 2025-09-30T19:38:25Z). Saat dilimsiz/bozuk değer KABUL EDİLMEZ (uydurulmaz)."""
    if not isinstance(v, str) or not v.strip():
        return None
    try:
        dt = datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(UTC).replace(tzinfo=None)


class GNewsAdapter(SourceAdapter):
    name = "gnews"
    display_name = "GNews (haber toplayıcı; ücretsiz planda 12 saat gecikmeli)"
    terms_url = "https://gnews.io/legal/terms-of-service"
    config_hint = ("GNEWS_ENABLED=true ve GNEWS_API_KEY gerekir (varsayılan kapalı). Ücretsiz plan: yalnızca kişisel/ticari olmayan "
                   "kullanım, 100 istek/gün, saniyede 1 istek, 12 saat gecikme. Anahtarı SİZ alırsınız; yalnızca backend/.env.")

    def __init__(self, api_key: str | None, tickers: list[str], http: HttpClient | None, *, enabled: bool = False,
                 max_requests: int = 3, max_items: int = FREE_MAX_PER_REQUEST,
                 now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.api_key, self.http, self.enabled, self._now = api_key, http, bool(enabled), now
        # Sorgular yalnızca İZLENEN şirketlerle sınırlı; bilinmeyen semboller atlanır (sorgu uydurulmaz)
        self.tickers = [t for t in tickers if t in WATCHLIST]
        self.ignored_tickers = [t for t in tickers if t not in WATCHLIST]
        self.max_requests = max(1, min(int(max_requests), MAX_REQUESTS_CAP))
        self.max_items = max(1, min(int(max_items), FREE_MAX_PER_REQUEST))

    def is_configured(self) -> bool:
        return self.enabled and bool(self.api_key)  # durum paneli HTTP istemcisi kurmadan sorar (ağ isteği yok)

    @staticmethod
    def query_for(ticker: str) -> str:
        return f'"{WATCHLIST[ticker].aliases[0]}"'  # ayırt edici ilk takma ad, tam ifade

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        planned = self.tickers[: self.max_requests]  # çalıştırma başına İSTEK TAVANI
        if self.ignored_tickers:
            self.warnings.append("izlenmeyen semboller sorgulanmadı: " + ",".join(self.ignored_tickers))
        if len(self.tickers) > len(planned):
            self.provider_notes.append(f"istek tavanı {self.max_requests}: {','.join(self.tickers[len(planned):])} bu çalıştırmada sorgulanmadı")
        self.attempted = len(planned)
        records: list[RawRecord] = []
        for ticker in planned:
            params = {"q": self.query_for(ticker), "lang": "en", "max": str(self.max_items), "sortby": "publishedAt",
                      "from": window.since.strftime("%Y-%m-%dT%H:%M:%SZ")}
            try:
                body = self.http.get_json(URL, params)  # anahtar YALNIZCA X-Api-Key başlığında
            except RateLimited:
                raise
            except ProviderAuthError as exc:
                # 401: anahtar eşleşmiyor; 403: e-posta doğrulanmamış VEYA günlük kota (ücretsiz 100) dolmuş. Çalıştırma durur.
                raise ProviderAuthError(f"{exc} — GNews: anahtar geçersiz, e-posta doğrulanmamış veya günlük kota dolmuş olabilir") from None
            except ProviderError as exc:  # bir sembolün hatası diğerlerini durdurmaz
                self.failed += 1
                self.warnings.append(f"{ticker}: {exc}")
                continue
            if not isinstance(body, dict) or not isinstance(body.get("articles"), list):
                self.failed += 1
                self.warnings.append(f"{ticker}: beklenmeyen yanıt biçimi")
                continue
            if isinstance(body.get("information"), dict) and body["information"]:
                self.provider_notes.append("ücretsiz plan bildirimi: makaleler gecikmeli (12 saat)")
            for it in body["articles"][: self.max_items]:
                if not isinstance(it, dict):
                    continue
                ident = it.get("id") or it.get("url")
                if not ident:
                    continue  # kimliksiz kayıt tekrar kontrolüne giremez
                src = it.get("source") if isinstance(it.get("source"), dict) else {}
                # YALNIZCA izin verilen alanlar saklanır: description/content/image ham kayda bile girmez
                records.append(RawRecord(self.name, str(ident), fetched_at, {
                    "id": it.get("id"), "ticker": ticker, "title": it.get("title"), "url": it.get("url"),
                    "publishedAt": it.get("publishedAt"), "source_name": src.get("name"),
                }))
        self.provider_notes = list(dict.fromkeys(self.provider_notes))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        title = (p.get("title") or "").strip() if isinstance(p.get("title"), str) else ""
        url = (p.get("url") or "").strip() if isinstance(p.get("url"), str) else ""
        if not title:
            self.skip_reasons[raw.provider_id] = "başlık yok"
            return None
        if not re.match(r"^https?://", url):
            self.skip_reasons[raw.provider_id] = "geçerli URL yok"
            return None
        if self.api_key and (self.api_key in url or re.search(r"[?&](token|api_?key)=", url, re.I)):
            self.skip_reasons[raw.provider_id] = "URL anahtar/token içeriyor: saklanmadı"  # sır sızıntısı önlemi
            return None
        published = _parse_published(p.get("publishedAt"))
        if published is None:
            self.skip_reasons[raw.provider_id] = "yayın zamanı yok/geçersiz (uydurulmadı)"
            return None
        publisher = (p.get("source_name") or "").strip() if isinstance(p.get("source_name"), str) else ""
        if publisher.casefold() in _BAD_PUBLISHERS:
            self.skip_reasons[raw.provider_id] = "yayıncı eşleşmesi belirsiz: özgün yayıncı adı yok (olaya bağlanmadı)"
            return None
        ticker = p.get("ticker")
        named = {c.ticker for c in match_companies(title)} & set(WATCHLIST)
        if ticker not in named:
            self.skip_reasons[raw.provider_id] = "şirket eşleşmesi belirsiz: başlık sorgulanan şirketi anmıyor"
            return None
        if len(named) > MAX_RELATED:
            self.skip_reasons[raw.provider_id] = f"şirket eşleşmesi belirsiz: {len(named)} izlenen şirket anılıyor (genel özet/derleme)"
            return None
        first = WATCHLIST[ticker]
        companies = [first] + [WATCHLIST[t] for t in sorted(named - {ticker})]
        source_type = aggregated_source_type(url)
        cls = classify_source(title, publisher, source_type)
        return ArticleCandidate(
            url=url, publisher=publisher, title=title, published_at=published, event_date=None,
            source_type=source_type, category=first.category, event_type=cls.event_type,
            companies=tuple(c.name for c in companies), sectors=(first.sector,), countries=(first.country,),
            tickers=((first.ticker, "watchlist_query"),),  # the queried watchlist ticker only, not other title names
            provider=self.name, external_id=raw.provider_id, published_at_estimated=False, kind=cls.kind,
            score_inputs=provisional_inputs_for_title(cls.event_type, True, title) if cls.kind == "event" else {},
            classification_note=cls.note,
        )


def build(settings, http_factory) -> GNewsAdapter:
    key = getattr(settings, "gnews_api_key", None)
    enabled = bool(getattr(settings, "gnews_enabled", False))
    http = (http_factory(headers={"X-Api-Key": key}, min_interval=MIN_INTERVAL_SECONDS, secrets=(key,), max_retries=0)
            if (http_factory and key and enabled) else None)
    return GNewsAdapter(key, parse_tickers(getattr(settings, "gnews_tickers", "NVDA,MSFT")), http, enabled=enabled,
                        max_requests=getattr(settings, "gnews_max_requests", 3))
