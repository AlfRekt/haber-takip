"""Alpha Vantage NEWS_SENTIMENT adaptörü (OPSİYONEL).

Doğrulanan: ücretsiz anahtar günde 25 istek; resmî dokümanda NEWS_SENTIMENT bölümü
"premium API function" notu taşıyor. Ücretsiz anahtarla çalışıp çalışmadığı anahtarsız ortamda
DOĞRULANAMADI. Bu yüzden adaptör, "Information"/"Note" yanıtlarını açık bir durumla raporlar
(kota aşıldı / plan kapsamı dışı) ve entegrasyon zorunlu değildir.

Duyarlılık (sentiment) skorları saklanmaz/gösterilmez (model çıktısı, doğrulanmış bilgi değil).
Makale özet metni kopyalanmaz; yalnızca başlık, bağlantı, yayıncı ve zaman damgası.
ŞİRKET EŞLEŞMESİ (M2.6): yalnızca sağlayıcının `ticker_sentiment` listesinde izlenen bir ticker'ın
`relevance_score >= 0.5` ile yer alması kabul edilir. "İstenen ticker" tek başına kanıt sayılmaz (makalede
yalnızca anılmış olabilir); eşleşme yoksa kayıt ham saklanır ama olaya bağlanmaz.
`time_published` UTC varsayılmıştır (belge doğrulanmadı). Aynı haberin ajans kopyaları bu kaynakta
ayırt edilemez (wire_origin bilinmez); bu yüzden bağımsız teyit olarak SAYILMAZ: haber olayları
otomatik birleştirilmez (olay türü bilinmediği için gruplama ayrı tutar).
"""
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .errors import ProviderError, ProviderUnavailable, QuotaExceeded, RateLimited
from .http import HttpClient, redact
from .classify import classify_title
from .watchlist import WATCHLIST, parse_tickers, provisional_inputs_for_title

URL = "https://www.alphavantage.co/query"
MIN_RELEVANCE = 0.5


def _parse_time(v: str | None) -> datetime | None:
    for fmt in ("%Y%m%dT%H%M%S", "%Y%m%dT%H%M"):
        try:
            return datetime.strptime(v or "", fmt)
        except ValueError:
            continue
    return None


class AlphaVantageAdapter(SourceAdapter):
    name = "alpha_vantage"
    display_name = "Alpha Vantage (haber)"
    terms_url = "https://www.alphavantage.co/terms_of_service/"
    config_hint = ("Alpha Vantage NEWS_SENTIMENT ücretsiz anahtarda PREMIUM kapılı (canlı doğrulandı: 'This is a premium endpoint'). "
                   "Premium plan varsa ALPHA_VANTAGE_API_KEY ve ALPHA_VANTAGE_ENABLED=true ayarlayın.")

    def __init__(self, api_key: str | None, tickers: list[str], http: HttpClient | None,
                 max_requests: int = 2, limit: int = 20, now=lambda: datetime.now(UTC).replace(tzinfo=None),
                 enabled: bool = True):
        super().__init__()
        self.enabled = enabled
        self.api_key, self.tickers, self.http = api_key, tickers, http
        self.max_requests, self.limit, self._now = max_requests, limit, now

    def is_configured(self) -> bool:
        return bool(self.api_key) and self.enabled

    def _raise_for_notice(self, body: dict) -> None:
        notice = body.get("Information") or body.get("Note")
        if notice is None and "Error Message" not in body:
            return
        text = redact(str(notice or body.get("Error Message")), (self.api_key or "",))[:200]
        low = text.lower()
        if "premium" in low:
            raise ProviderUnavailable(f"Alpha Vantage: bu endpoint mevcut planda kullanılamıyor olabilir ({text})")
        if "rate limit" in low or "requests per day" in low or "25 requests" in low:
            raise QuotaExceeded(f"Alpha Vantage: günlük kota aşıldı ({text})")
        if "frequency" in low or "per minute" in low or "call frequency" in low:
            raise RateLimited(f"Alpha Vantage: çağrı sıklığı sınırı ({text})")
        raise ProviderError(f"Alpha Vantage: beklenmeyen yanıt ({text})")

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        records: list[RawRecord] = []
        batch = self.tickers[: self.max_requests]
        self.attempted = len(batch)  # birim = ticker isteği
        for ticker in batch:
            params = {
                "function": "NEWS_SENTIMENT", "tickers": ticker, "sort": "LATEST", "limit": self.limit,
                "time_from": window.since.strftime("%Y%m%dT%H%M"), "apikey": self.api_key,
            }
            body = self.http.get_json(URL, params)
            if not isinstance(body, dict):
                raise ProviderError("Alpha Vantage: beklenmeyen yanıt biçimi")
            self._raise_for_notice(body)
            for item in body.get("feed") or []:
                url = item.get("url")
                if not url:
                    continue
                records.append(RawRecord(self.name, url, fetched_at, {**item, "_requested_ticker": ticker}))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        published = _parse_time(p.get("time_published"))
        title, url = p.get("title"), p.get("url")
        if not (title and url and published):
            self.skip_reasons[raw.provider_id] = "eksik alan (başlık/URL/time_published)"
            return None
        scored = []
        for ts in p.get("ticker_sentiment") or []:
            try:
                rel = float(ts.get("relevance_score", 0))
                if ts.get("ticker") in WATCHLIST and rel >= MIN_RELEVANCE:
                    scored.append((rel, ts["ticker"]))
            except (TypeError, ValueError):
                continue
        tickers = [t for _, t in sorted(scored, reverse=True)]
        if not tickers:
            self.skip_reasons[raw.provider_id] = f"şirket eşleşmesi belirsiz: ilgi puanı >= {MIN_RELEVANCE} olan izlenen ticker yok"
            return None
        first = WATCHLIST[tickers[0]]
        cls = classify_title(title)
        return ArticleCandidate(
            url=url,
            publisher=p.get("source") or p.get("source_domain") or "bilinmiyor",
            title=title,
            published_at=published,
            event_date=None,  # haberde olay tarihi bilinmiyor; Event.event_date yayın tarihine düşer
            source_type="news",
            category=first.category,
            event_type=cls.event_type,
            kind=cls.kind,
            classification_note=cls.note,
            companies=tuple(WATCHLIST[t].name for t in tickers),
            tickers=tuple((t, "alpha_vantage_ticker_sentiment") for t in tickers),  # provider's structured list
            sectors=(first.sector,),
            countries=(first.country,),
            provider=self.name,
            external_id=url,
            score_inputs=provisional_inputs_for_title(cls.event_type, True, title) if cls.kind == "event" else {},
        )


def build(settings, http_factory) -> AlphaVantageAdapter:
    key = settings.alpha_vantage_api_key
    http = http_factory(secrets=(key,) if key else (), min_interval=1.5) if http_factory else None
    return AlphaVantageAdapter(key, parse_tickers(settings.av_tickers), http, settings.av_max_requests,
                               enabled=settings.alpha_vantage_enabled)

