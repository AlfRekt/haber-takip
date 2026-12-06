"""M10.29: NPR bölüm RSS akışları — özgün muhabirlik yapan editoryal kaynak (kurul kararı 2026-12-06: "kanka npr kullanalım").

ŞARTLAR (npr.org Terms of Use, "Updated: September 10, 2025"; ayrıntı docs/DATA_SOURCES.md "M10.28"):
  - "Content Feeds" (başlık, kısa metin, bağlantı) KİŞİSEL site/uygulamada gösterilebilir, alıntılanabilir, bağlanabilir.
  - Kişisel, ticari olmayan kullanım; içerik DEĞİŞTİRİLMEZ (başlık olduğu gibi saklanır); "NPR" atfı.
  - İçerikle LLM/ML/YZ sistemi kurmak veya eğitmek yasak → harici YZ'ye gönderim YASAK (`permissions.py`); yerel model yorumu
    kurul kararıyla kişisel kullanımda kabul edildi. Uygulama başka kullanıcılara açılırsa NPR'den yazılı izin gerekir.

AKIŞLAR: yalnız npr.org bölüm sayfalarındaki `<link rel="alternate" type="application/rss+xml">` ile DOĞRULANMIŞ adresler
(2026-12-06). World (1004) kapsam dışı (piyasa dışı haber ağırlıklı).

SAKLANAN: başlık, bağlantı, yayın zamanı, guid, yazar (dc:creator). Akıştaki özet/tam metin (description, content:encoded)
ham kayda bile GİRMEZ. Yayın zamanı yoksa kayıt UYDURULMAZ (atlanır).

KAYNAK TÜRÜ `news` (tek yayıncı, özgün muhabirlik): NPR tek kökendir. Yazarı Associated Press olan haber ajans kopyasıdır
(`wire_origin="AP"`) ve AP kökenli diğer kopyalarla birlikte TEK kaynak sayılır.

GÜRÜLTÜ SÜZGECİ: genel yayıncı akışlarında piyasa dışı haber çoktur. Kayıt olaya ancak (a) izlenen bir şirketi anıyorsa veya
(b) başlık kuralı bir olay türü buluyorsa dönüşür; aksi halde yalnız ham kayıt kalır (gerekçeyle atlanır).
"""
import re
from dataclasses import dataclass
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .classify import classify_source
from .errors import ProviderError, RateLimited
from .http import HttpClient
from .official_rss import MAX_BYTES, parse_date, parse_feed
from .watchlist import match_companies, provisional_inputs_for_title

PUBLISHER = "NPR"
MAX_RELATED = 3  # bundan çok izlenen şirket anan başlık genel özet/derlemedir


@dataclass(frozen=True)
class NprFeed:
    key: str
    url: str
    category: str  # izlenen şirket yoksa olay kategorisi


FEEDS = [
    NprFeed("npr_business", "https://feeds.npr.org/1006/rss.xml", "macro"),
    NprFeed("npr_technology", "https://feeds.npr.org/1019/rss.xml", "us_tech"),
    NprFeed("npr_economy", "https://feeds.npr.org/1017/rss.xml", "macro"),
    NprFeed("npr_energy", "https://feeds.npr.org/1131/rss.xml", "us_energy"),
]

_AP = re.compile(r"\bassociated press\b|^\s*AP\s*$", re.I)


def wire_origin_for(creator: str | None) -> str | None:
    return "AP" if creator and _AP.search(creator) else None


class NprRssAdapter(SourceAdapter):
    name = "npr"
    display_name = "NPR bölüm akışları (Business, Technology, Economy, Energy)"
    terms_url = "https://www.npr.org/about-npr/179876898/terms-of-use"
    config_hint = "NPR_ENABLED=true ile açılır (varsayılan kapalı). Kişisel, ticari olmayan kullanım; harici YZ'ye gönderilmez."

    def __init__(self, enabled: bool, http: HttpClient | None, feeds: list[NprFeed] | None = None, max_items: int = 10,
                 now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.enabled, self.http, self.feeds = bool(enabled), http, feeds if feeds is not None else FEEDS
        self.max_items, self._now = max(1, min(int(max_items), 25)), now

    def is_configured(self) -> bool:
        return self.enabled

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        self.attempted = len(self.feeds)  # birim = akış
        cutoff = window.since.replace(hour=0, minute=0, second=0, microsecond=0)
        records: list[RawRecord] = []
        seen: set[str] = set()  # aynı haber birden çok bölüm akışında olabilir: tek ham kayıt
        for feed in self.feeds:
            if self.http is None:
                self.failed += 1
                self.unit_results.append({"key": feed.key, "status": "error", "items": 0, "message": "HTTP istemcisi yok"})
                continue
            try:
                resp = self.http.get(feed.url)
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
                self.failed += 1
                msg = "akış boş döndü (hiç kayıt okunamadı; biçim veya adres değişmiş olabilir)"
                self.warnings.append(f"{feed.key}: {msg}")
                self.unit_results.append({"key": feed.key, "status": "empty", "items": 0, "message": msg})
                continue
            self.unit_results.append({"key": feed.key, "status": "ok", "items": len(items), "message": ""})
            dated = sorted(((parse_date(i["pub_date"]), i) for i in items), key=lambda p: p[0] or datetime.min, reverse=True)
            for pub, i in dated[: self.max_items]:
                if pub is not None and pub < cutoff:
                    continue
                ident = i["guid"] or i["link"]
                if not ident or ident in seen:
                    continue
                seen.add(ident)
                records.append(RawRecord(self.name, ident, fetched_at, {
                    "feed": feed.key, "title": i["title"], "link": i["link"], "guid": i["guid"],
                    "pub_date": i["pub_date"], "creator": i.get("creator"),
                }))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        feed = next((f for f in self.feeds if f.key == p.get("feed")), None)
        title = (p.get("title") or "").strip()
        link = (p.get("link") or "").strip()
        if feed is None:
            self.skip_reasons[raw.provider_id] = "bilinmeyen akış"
            return None
        if not title:
            self.skip_reasons[raw.provider_id] = "başlık yok"
            return None
        if not re.match(r"^https://(www\.)?npr\.org/", link):
            self.skip_reasons[raw.provider_id] = "geçerli npr.org bağlantısı yok"
            return None
        published = parse_date(p.get("pub_date"))
        if published is None:
            self.skip_reasons[raw.provider_id] = "yayın zamanı yok/geçersiz (uydurulmadı)"
            return None
        named = match_companies(title)
        if len(named) > MAX_RELATED:
            self.skip_reasons[raw.provider_id] = f"şirket eşleşmesi belirsiz: {len(named)} izlenen şirket anılıyor (genel özet/derleme)"
            return None
        cls = classify_source(title, PUBLISHER, "news")
        if not named and cls.kind == "event" and not cls.event_type:
            self.skip_reasons[raw.provider_id] = "piyasa ilgisi belirsiz: izlenen şirket anılmıyor ve başlık kuralı eşleşmedi"
            return None
        first = named[0] if named else None
        return ArticleCandidate(
            url=link, publisher=PUBLISHER, title=title, published_at=published, event_date=None,
            source_type="news", category=first.category if first else feed.category, event_type=cls.event_type,
            companies=tuple(c.name for c in named), sectors=tuple(dict.fromkeys(c.sector for c in named)),
            countries=tuple(dict.fromkeys(c.country for c in named)), wire_origin=wire_origin_for(p.get("creator")),
            provider=self.name, external_id=raw.provider_id, published_at_estimated=False, kind=cls.kind,
            score_inputs=provisional_inputs_for_title(cls.event_type, first is not None, title) if cls.kind == "event" else {},
            classification_note=cls.note,
        )


def build(settings, http_factory) -> NprRssAdapter:
    enabled = bool(getattr(settings, "npr_enabled", False))
    keys = {k.strip() for k in getattr(settings, "npr_feed_keys", "").split(",") if k.strip()}
    feeds = [f for f in FEEDS if not keys or f.key in keys]
    http = (http_factory(headers={"User-Agent": "HaberTakip/0.1 (kisisel arastirma; NPR RSS)"}, min_interval=2.0)
            if (http_factory and enabled) else None)
    return NprRssAdapter(enabled, http, feeds=feeds, max_items=getattr(settings, "npr_max_items", 10))
