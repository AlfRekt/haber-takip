"""Resmî duyuru akışları (RSS/Atom) için yapılandırılabilir kayıt defteri ve adaptör (M3.0 + M3.1).

KAYNAK TÜRLERİ (karıştırılmaz):
  - `regulator`  : düzenleyici kurum duyuruları (SEC, Federal Reserve). Birincil kaynak; "resmî belge mevcut".
  - `company_pr` : ŞİRKETİN KENDİ basın/IR/haber odası duyurusu (NVIDIA, AMD, Microsoft, Google, Apple). Bu yalnızca
                   şirketin kendi açıklamasıdır; BAĞIMSIZ EDİTORYAL HABER DEĞİLDİR ve doğrulama yükseltmez
                   (`single_source`, "şirketin kendi açıklaması").

NEDEN BU KAYNAKLAR: ücretsiz anahtarla gerçek haber arayışında Alpha Vantage NEWS_SENTIMENT premium kapılı çıktı,
GDELT üç denemede de 429 verdi. Resmî akışlar anahtarsız, tarihli ve bağlantılıdır.

Kayıt defteri (`FEEDS`): yalnızca URL'si resmî sayfalardan/canlı yanıtla DOĞRULANMIŞ akışlar. HTML duyuru sayfaları
(Alphabet IR, Amazon IR) için RSS bulunamadığından otomatik HTML kazıma YAPILMAZ (bkz. docs/DATA_SOURCES.md).

Saklanan: başlık, bağlantı, yayın zamanı, kaynak kimliği (guid). Duyuru METNİ saklanmaz.
Yayın zamanı yoksa UYDURULMAZ (`published_at_estimated=True`). Atom akışlarında yalnızca `updated` varsa bu bir
GÜNCELLEME zamanıdır, yayın tarihi değildir: kayıt tahmini işaretlenir ve gerçek değer `claim`'de açıklanır.
Şirket akışlarında şirket başlıktan DEĞİL akışın sahibinden gelir; başlıkta genel bir marka kelimesinin geçmesi
şirket eşleştirmesi için kullanılmaz. Başlık sınıflandırması `classify.py` (kural tabanlı; emin değilse açık).
"""
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .classify import Classification, classify_source
from .errors import ProviderError, RateLimited
from .http import HttpClient
from .regulator_kind import apply_kind, note_for, regulator_kind
from .watchlist import WATCHLIST, match_companies, provisional_inputs_for_title

MAX_BYTES = 2_000_000  # beklenmedik büyük yanıtlara karşı sınır


@dataclass(frozen=True)
class Feed:
    key: str
    url: str
    publisher: str
    category: str  # events.category (şirket akışlarında şirketin kategorisi kullanılır)
    client: str  # "sec" (tanımlayıcı User-Agent gerekli) | "generic"
    score_overrides: dict = field(default_factory=dict)  # KULLANILMIYOR (M3.2): puan akıştan/kategoriden değil sinyallerden gelir
    company: str | None = None  # izleme listesi ticker'ı: şirket AKIŞIN SAHİBİDİR
    source_type: str = "regulator"  # regulator | company_pr
    crawl_delay: float = 0.0  # robots.txt Crawl-delay (sn): aynı sunucuya art arda istekte beklenir
    classify: bool = True  # başlık sınıflandırması uygula (tüm akışlar; M3.2)


FEEDS = [
    # ---------- düzenleyici kurumlar (M3.0) ----------
    Feed("sec_press", "https://www.sec.gov/news/pressreleases.rss", "U.S. Securities and Exchange Commission (SEC)",
         "regulation", "sec", {"regulatory_impact": 0.4, "market_spread": 0.3}),
    Feed("fed_monetary", "https://www.federalreserve.gov/feeds/press_monetary.xml", "Board of Governors of the Federal Reserve System",
         "macro", "generic", {"regulatory_impact": 0.3, "market_spread": 0.8, "financial_magnitude": 0.5}),
    Feed("fed_enforcement", "https://www.federalreserve.gov/feeds/press_enforcement.xml", "Board of Governors of the Federal Reserve System",
         "regulation", "generic", {"regulatory_impact": 0.6, "market_spread": 0.3}),
    # ---------- şirketlerin kendi akışları (M3.1; canlı doğrulandı 2026-10-13) ----------
    Feed("nvidia_newsroom", "https://nvidianews.nvidia.com/releases.xml", "NVIDIA Newsroom (şirket açıklamaları)",
         "us_tech", "generic", company="NVDA", source_type="company_pr", classify=True),
    Feed("amd_ir", "https://ir.amd.com/news-events/press-releases/rss", "AMD Investor Relations (şirket basın bültenleri)",
         "us_tech", "generic", company="AMD", source_type="company_pr", classify=True),
    Feed("microsoft_source", "https://news.microsoft.com/source/feed/", "Microsoft Source (şirket haber sitesi)",
         "us_tech", "generic", company="MSFT", source_type="company_pr", crawl_delay=10.0, classify=True),
    Feed("google_blog", "https://blog.google/rss/", "Google blog (şirket blogu; Alphabet yatırımcı duyurusu DEĞİL)",
         "us_tech", "generic", company="GOOGL", source_type="company_pr", classify=True),
    Feed("apple_newsroom", "https://www.apple.com/newsroom/rss-feed.rss", "Apple Newsroom (şirket açıklamaları)",
         "us_tech", "generic", company="AAPL", source_type="company_pr", classify=True),
]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _text(el) -> str | None:
    if el is None or el.text is None:
        return None
    s = " ".join(el.text.split())
    return s or None


def _child(parent, name: str):
    for c in parent:
        if _local(c.tag) == name:
            return c
    return None


def _first(parent, names):
    """İlk bulunan alt öğe. NOT: ElementTree'de çocuğu olmayan öğe `False` sayılır; `or` ile zincirlemeyin."""
    for n in names:
        el = _child(parent, n)
        if el is not None:
            return el
    return None


def parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    v = value.strip()
    try:
        dt = parsedate_to_datetime(v)  # RFC 822/2822 (RSS); iki haneli yıl ("12 Oct 26") dahil
    except (TypeError, ValueError, IndexError):
        try:
            dt = datetime.fromisoformat(v.replace("Z", "+00:00"))  # ISO 8601 (Atom)
        except ValueError:
            return None
    return dt.astimezone(UTC).replace(tzinfo=None) if dt.tzinfo else dt


def parse_feed(xml_text: str) -> list[dict]:
    """RSS 2.0 `item` veya Atom `entry` öğelerini ham sözlüklere çevirir. Güvenli: DOCTYPE/ENTITY reddedilir.
    `date_kind`: "published" (pubDate/published) | "updated" (yalnızca Atom `updated`: yayın tarihi DEĞİL) | None."""
    head = xml_text[:4096].upper()
    if "<!DOCTYPE" in head or "<!ENTITY" in xml_text.upper():
        raise ProviderError("Akış DOCTYPE/ENTITY içeriyor; güvenlik nedeniyle reddedildi")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        raise ProviderError("Geçersiz XML yanıtı") from None
    items = [e for e in root.iter() if _local(e.tag) in ("item", "entry")]
    out = []
    for it in items:
        link_el = _child(it, "link")
        link = None
        if link_el is not None:
            link = link_el.get("href") or _text(link_el)  # Atom: href; RSS: metin
        if link is None:  # Atom: rel="alternate" bağlantısı birden çok <link> arasında olabilir
            for c in it:
                if _local(c.tag) == "link" and c.get("href") and c.get("rel", "alternate") == "alternate":
                    link = c.get("href")
                    break
        pub_el = _first(it, ("pubDate", "published"))
        upd_el = _first(it, ("updated",))
        date_el, kind = (pub_el, "published") if pub_el is not None else ((upd_el, "updated") if upd_el is not None else (None, None))
        guid_el = _first(it, ("guid", "id"))
        out.append({"title": _text(_child(it, "title")), "link": (link or "").strip() or None,
                    "guid": _text(guid_el), "pub_date": _text(date_el) if date_el is not None else None,
                    "date_kind": kind if (date_el is not None and _text(date_el)) else None,
                    "creator": _text(_child(it, "creator"))})  # M10.29: dc:creator (yazar); metin/özet okunmaz
    return out


class OfficialRssAdapter(SourceAdapter):
    name = "official_rss"
    display_name = "Resmî duyuru akışları (SEC, Federal Reserve, şirket IR/basın odaları)"
    terms_url = "https://www.sec.gov/about/privacy-information"
    config_hint = "OFFICIAL_RSS_ENABLED=true ile açılır (varsayılan kapalı). SEC akışı için ayrıca SEC_USER_AGENT gerekir."

    def __init__(self, enabled: bool, clients: dict[str, HttpClient | None], feeds: list[Feed] | None = None,
                 max_items: int = 10, now=lambda: datetime.now(UTC).replace(tzinfo=None),
                 sleep=time.sleep, clock=time.monotonic):
        super().__init__()
        self.enabled, self.clients, self.feeds = enabled, clients, feeds if feeds is not None else FEEDS
        self.max_items, self._now = max(1, min(int(max_items), 50)), now
        self._sleep, self._clock = sleep, clock
        self._last_request: dict[str, float] = {}  # sunucu -> son istek zamanı (Crawl-delay için)

    def is_configured(self) -> bool:
        return self.enabled

    def _respect_crawl_delay(self, feed: Feed) -> None:
        host = urlsplit(feed.url).netloc
        if feed.crawl_delay and host in self._last_request:
            wait = feed.crawl_delay - (self._clock() - self._last_request[host])
            if wait > 0:
                self._sleep(wait)
        self._last_request[host] = self._clock()

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        self.attempted = len(self.feeds)  # birim = akış
        records: list[RawRecord] = []
        cutoff = window.since.replace(hour=0, minute=0, second=0, microsecond=0)
        for feed in self.feeds:
            client = self.clients.get(feed.client)
            if client is None:
                self.failed += 1
                msg = "gerekli istemci/kimlik yok (SEC akışı için SEC_USER_AGENT)"
                self.warnings.append(f"{feed.key}: {msg}")
                self.unit_results.append({"key": feed.key, "status": "error", "items": 0, "message": msg})
                continue
            try:
                self._respect_crawl_delay(feed)
                resp = client.get(feed.url)
                if len(resp.content) > MAX_BYTES:
                    raise ProviderError(f"{feed.key}: yanıt çok büyük")
                items = parse_feed(resp.text)
            except RateLimited:
                raise
            except ProviderError as exc:  # bir akışın hatası diğerlerini durdurmaz
                self.failed += 1
                self.warnings.append(f"{feed.key}: {exc}")
                self.unit_results.append({"key": feed.key, "status": "error", "items": 0, "message": str(exc)[:200]})
                continue
            if not items:
                # M10.13: HTTP OK but nothing parsed. Usually a format/URL change, so it counts as a failed unit
                # (the run becomes "partial") instead of passing silently.
                self.failed += 1
                msg = "akış boş döndü (hiç kayıt okunamadı; biçim veya adres değişmiş olabilir)"
                self.warnings.append(f"{feed.key}: {msg}")
                self.unit_results.append({"key": feed.key, "status": "empty", "items": 0, "message": msg})
                continue
            self.unit_results.append({"key": feed.key, "status": "ok", "items": len(items), "message": ""})
            dated = [(parse_date(i["pub_date"]), i) for i in items]
            # En yeni önce; tarihi olmayanlar sona. (Akış sırasına güvenilmez.)
            dated.sort(key=lambda p: p[0] or datetime.min, reverse=True)
            for pub, i in dated[: self.max_items]:
                if pub is not None and pub < cutoff:
                    continue
                ident = i["guid"] or i["link"]
                if not ident:
                    continue  # kimliksiz kayıt tekrar kontrolüne giremez
                records.append(RawRecord(self.name, f"{feed.key}:{ident}", fetched_at, {
                    "feed": feed.key, "title": i["title"], "link": i["link"], "guid": i["guid"],
                    "pub_date": i["pub_date"], "date_kind": i["date_kind"],
                }))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        feed = next((f for f in self.feeds if f.key == p.get("feed")), None)
        if feed is None:
            self.skip_reasons[raw.provider_id] = "bilinmeyen akış"
            return None
        title, link = p.get("title"), p.get("link")
        if not title:
            self.skip_reasons[raw.provider_id] = "başlık yok"
            return None
        if not link or not re.match(r"^https?://", link):
            self.skip_reasons[raw.provider_id] = "geçerli URL yok"
            return None
        parsed = parse_date(p.get("pub_date"))
        updated_only = p.get("date_kind") == "updated" and parsed is not None
        # Yayın zamanı yok/bozuk veya yalnızca "updated": UYDURMA; saklanan değer yayın tarihi olarak SUNULMAZ.
        estimated = parsed is None or updated_only
        published = parsed if parsed is not None else raw.fetched_at
        claim = None
        if updated_only:
            claim = (f"Kaynak akışı yalnızca güncelleme zamanı (updated) veriyor: {p['pub_date']}; "
                     "yayın tarihi akışta yok.")

        # M10.62: classify_source = classify_title + (company_pr) blog kanalı kuralı; regulator için classify_title ile aynı
        cls = classify_source(title, feed.publisher, feed.source_type, link) if feed.classify else Classification("", "event", "unclassified", "sınıflandırma kapalı")

        if feed.company:  # şirketin kendi akışı: şirket akışın sahibidir
            comp = WATCHLIST[feed.company]
            inputs = provisional_inputs_for_title(cls.event_type, True, title) if cls.kind == "event" else {}
            return ArticleCandidate(
                url=link, publisher=feed.publisher, title=title, published_at=published, event_date=None,
                source_type=feed.source_type, category=comp.category, event_type=cls.event_type,
                companies=(comp.name,), sectors=(comp.sector,), countries=(comp.country,),
                tickers=((comp.ticker, "company_feed_owner"),),
                claim=claim, provider=self.name, external_id=raw.provider_id,
                published_at_estimated=estimated, kind=cls.kind, score_inputs=inputs, classification_note=cls.note,
            )

        companies = match_companies(title)  # düzenleyici duyurularında: yalnızca tek ve tam kelime eşleşmesi
        company = companies[0] if len(companies) == 1 else None
        inputs = provisional_inputs_for_title(cls.event_type, company is not None, title) if cls.kind == "event" else {}
        note = cls.note
        if feed.source_type == "regulator" and cls.kind == "event":  # M10.24: duyuru türü (yaptırım, sona erme, tutanak, karar…)
            rk = regulator_kind(title)
            inputs = apply_kind(inputs, rk)
            note = (" ".join(x for x in (note, note_for(rk)) if x) or None) and " ".join(x for x in (note, note_for(rk)) if x)[:400]
        return ArticleCandidate(
            url=link, publisher=feed.publisher, title=title, published_at=published, event_date=None,
            source_type=feed.source_type, category=feed.category, event_type=cls.event_type,
            companies=(company.name,) if company else (), sectors=(company.sector,) if company else (),
            countries=("ABD",), claim=claim, provider=self.name, external_id=raw.provider_id,
            published_at_estimated=estimated, kind=cls.kind, score_inputs=inputs, classification_note=note,
        )


def build(settings, http_factory) -> OfficialRssAdapter:
    clients: dict[str, HttpClient | None] = {}
    if http_factory:
        ua = settings.sec_user_agent
        if ua and "@" in ua:  # SEC: tanımlayıcı User-Agent (ad + e-posta) şart; diğer sitelere GÖNDERİLMEZ
            clients["sec"] = http_factory(headers={"User-Agent": ua}, min_interval=0.3, secrets=(ua,))
        clients["generic"] = http_factory(headers={"User-Agent": "HaberTakip/0.1 (kisisel arastirma; resmi RSS)"},
                                          min_interval=1.0)
    keys = {k.strip() for k in getattr(settings, "official_rss_feed_keys", "").split(",") if k.strip()}
    feeds = [f for f in FEEDS if not keys or f.key in keys]
    return OfficialRssAdapter(settings.official_rss_enabled, clients, feeds=feeds, max_items=settings.official_rss_max_items)
