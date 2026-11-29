"""Finnhub `company-news` adaptörü (M3.2) — ücretsiz anahtarla şirket haberi (toplayıcı).

Resmî doküman (2026-10-13, tarayıcıyla okundu): `GET /api/v1/company-news?symbol=&from=&to=` yalnızca Kuzey Amerika
şirketleri; "Free Tier: 1 year of historical news and new updates"; yanıt öğeleri `category, datetime (UNIX saniye), headline,
id, image, related, source, summary, url`; anahtar `token=` sorgusu YA DA `X-Finnhub-Token` header'ı → burada HEADER
kullanılır (anahtar URL'ye/loga girmez); limit aşımında 429; ücretsiz plan 60 çağrı/dk, ayrıca 30 çağrı/sn tavan.
Kullanım şartları (finnhub.io/terms-of-service): ücretsiz/ücretli tüm planlar KİŞİSEL kullanım içindir (ticari/iş amaçlı,
menkul kıymet profesyoneli kullanamaz); verinin veya türev sonuçların üçüncü kişilerle PAYLAŞILMASI/yeniden dağıtımı yasak;
abonelik bitince veri silinmeli; üçüncü taraf içerik telifi kullanıcının sorumluluğunda. Haber içeriği için ayrı saklama
kısıtı belirtilmemiş (❌ doğrulanamadı).

CANLI DOĞRULAMA (2026-10-15, NVDA, tek istek, HTTP 200): yanıt 250 öğe (`limit` parametresi yok → istemci tarafı kırpılır); alanlar
dokümanla uyumlu; `url` değerleri finnhub.io alan adında (yayıncının orijinal bağlantısı DEĞİL, Finnhub yönlendirmesi).
Bu bir TOPLAYICIDIR: haberler Yahoo, CNBC vb. üçüncü taraflardan gelir ve basın bülteni kopyaları içerebilir; özgün yayıncı
bağımsızlığı BİLİNMEZ → kaynak türü `news_aggregated` (doğrulamada toplamda TEK bağımsız kaynak sayılır).
Saklanan: başlık, URL, yayın zamanı, yayıncı adı, kimlik. `summary` ve `image` SAKLANMAZ.
Şirket eşleşmesi: `related` listesinde sorgulanan sembol VE başlıkta şirket adı geçmeli (canlı gözlem: `related` güvenilir değil); en çok 3 şirket;
aksi hâlde kayıt ham saklanır ama olaya bağlanmaz (yanlış şirkete bağlama riski alınmaz).
"""
import re
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .classify import classify_source
from .errors import ProviderAuthError, ProviderError, RateLimited
from .http import HttpClient
from .watchlist import WATCHLIST, match_companies, parse_tickers, provisional_inputs_for_title

URL = "https://finnhub.io/api/v1/company-news"
MAX_RELATED = 3


class FinnhubAdapter(SourceAdapter):
    name = "finnhub"
    display_name = "Finnhub (şirket haberleri, toplayıcı)"
    terms_url = "https://finnhub.io/terms-of-service"
    config_hint = ("FINNHUB_API_KEY ayarlanmadı. Ücretsiz anahtarı SİZ almalısınız (finnhub.io; kişisel/ticari olmayan kullanım "
                   "şartı; verinin paylaşılması yasak).")

    def __init__(self, api_key: str | None, tickers: list[str], http: HttpClient | None, max_items: int = 10,
                 now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.api_key, self.tickers, self.http = api_key, tickers, http
        self.max_items, self._now = max(1, min(int(max_items), 50)), now

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        self.attempted = len(self.tickers)  # birim = sembol isteği
        records: list[RawRecord] = []
        for symbol in self.tickers:
            params = {"symbol": symbol, "from": window.since.strftime("%Y-%m-%d"), "to": window.until.strftime("%Y-%m-%d")}
            try:
                body = self.http.get_json(URL, params)  # anahtar HEADER'da: URL/mesajlarda yok
            except (RateLimited, ProviderAuthError):
                raise
            except ProviderError as exc:  # bir sembolün hatası diğerlerini durdurmaz
                self.failed += 1
                self.warnings.append(f"{symbol}: {exc}")
                continue
            if isinstance(body, dict):  # {"error": "..."} biçimi
                self.failed += 1
                self.warnings.append(f"{symbol}: Finnhub hata yanıtı döndürdü")
                continue
            if not isinstance(body, list):
                self.failed += 1
                self.warnings.append(f"{symbol}: beklenmeyen yanıt biçimi")
                continue
            items = sorted((i for i in body if isinstance(i, dict)), key=lambda i: i.get("datetime") or 0, reverse=True)
            for it in items[: self.max_items]:
                ident = it.get("id") if it.get("id") not in (None, "") else it.get("url")
                if not ident:
                    continue  # kimliksiz kayıt tekrar kontrolüne giremez
                records.append(RawRecord(self.name, str(ident), fetched_at, {
                    "id": it.get("id"), "symbol": symbol, "datetime": it.get("datetime"), "headline": it.get("headline"),
                    "url": it.get("url"), "source": it.get("source"), "related": it.get("related"), "category": it.get("category"),
                }))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        headline = (p.get("headline") or "").strip()
        url = (p.get("url") or "").strip()
        if not headline:
            self.skip_reasons[raw.provider_id] = "başlık yok"
            return None
        if not re.match(r"^https?://", url):
            self.skip_reasons[raw.provider_id] = "geçerli URL yok"
            return None
        ts = p.get("datetime")
        if not isinstance(ts, (int, float)) or isinstance(ts, bool) or ts <= 0:
            self.skip_reasons[raw.provider_id] = "yayın zamanı yok/geçersiz (uydurulmadı)"
            return None
        try:
            published = datetime.fromtimestamp(ts, UTC).replace(tzinfo=None)
        except (OverflowError, OSError, ValueError):
            self.skip_reasons[raw.provider_id] = "yayın zamanı yok/geçersiz (uydurulmadı)"
            return None
        if self.api_key and (self.api_key in url or re.search(r"[?&](token|api_?key)=", url, re.I)):
            self.skip_reasons[raw.provider_id] = "URL anahtar/token içeriyor: saklanmadı"  # sır sızıntısı önlemi
            return None
        related = {x.strip().upper() for x in re.split(r"[,\s]+", p.get("related") or "") if x.strip()}
        if p.get("symbol") not in related:
            self.skip_reasons[raw.provider_id] = "şirket eşleşmesi belirsiz: `related` listesinde sorgulanan sembol yok"
            return None
        # Canlı gözlem (2026-10-15): `related=NVDA` olan haberlerin çoğunda başlık şirketi anmıyor (Apple, AMD, genel piyasa).
        # `related` tek başına KANIT DEĞİLDİR: şirket yalnızca başlıkta adı geçiyorsa bağlanır.
        in_title = {c.ticker for c in match_companies(headline)}
        watched = sorted(related & in_title & set(WATCHLIST))
        if p.get("symbol") not in watched:
            self.skip_reasons[raw.provider_id] = "şirket eşleşmesi belirsiz: başlık sorgulanan şirketi anmıyor (`related` yetersiz)"
            return None
        if len(watched) > MAX_RELATED:
            self.skip_reasons[raw.provider_id] = f"şirket eşleşmesi belirsiz: {len(watched)} izlenen şirket anılıyor (genel özet/derleme)"
            return None
        companies = [WATCHLIST[t] for t in watched]
        first = WATCHLIST[p["symbol"]]
        publisher = p.get("source") or "bilinmiyor"
        cls = classify_source(headline, publisher, "news_aggregated")
        return ArticleCandidate(
            url=url, publisher=publisher, title=headline, published_at=published, event_date=None,
            source_type="news_aggregated", category=first.category, event_type=cls.event_type,
            companies=tuple(c.name for c in companies), sectors=(first.sector,), countries=(first.country,),
            tickers=((first.ticker, "finnhub_symbol"),),  # the requested symbol only; other names came from the title
            provider=self.name, external_id=raw.provider_id, published_at_estimated=False, kind=cls.kind,
            score_inputs=provisional_inputs_for_title(cls.event_type, True, headline) if cls.kind == "event" else {},
            classification_note=cls.note,
        )


def build(settings, http_factory) -> FinnhubAdapter:
    key = settings.finnhub_api_key
    http = http_factory(headers={"X-Finnhub-Token": key}, min_interval=1.1, secrets=(key,)) if (http_factory and key) else None
    return FinnhubAdapter(key, parse_tickers(settings.finnhub_tickers), http, settings.finnhub_max_items)

