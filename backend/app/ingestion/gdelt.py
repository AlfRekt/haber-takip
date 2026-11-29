"""GDELT DOC 2.0 adaptörü (genel haber KEŞFİ; doğrulama kaynağı değil).

Doğrulanan (GDELT blog/about sayfaları): anahtarsız; uç nokta https://api.gdeltproject.org/api/v2/doc/doc;
mode=ArtList, format=JSON, maxrecords ≤ 250, startdatetime/enddatetime YYYYMMDDHHMMSS ve son 3 ay;
veri serbest kullanılabilir, GDELT'e atıf gerekir.
DOĞRULANAMADI: hız limiti (dokümanda yok). Muhafazakâr davranış: tek sorgu, 6 sn aralık, varsayılan KAPALI.
GDELT hata/limit durumlarında düz metin döndürebilir; JSON olmayan yanıt hata sayılır.

`seendate` GDELT'in sayfayı İLK GÖRDÜĞÜ andır, yayın zamanı değildir → published_at_estimated=True.
ŞİRKET EŞLEŞMESİ (M2.6, muhafazakâr): başlıkta takma ad TAM KELİME olarak geçmeli ve izleme listesinden
YALNIZCA BİR şirket geçmeli. Hiç geçmiyorsa ya da birden fazla geçiyorsa eşleşme belirsizdir: kayıt ham olarak
saklanır ama olaya bağlanmaz (yanlış şirkete bağlama riski alınmaz). Başlıkta ad geçmesi haberin o şirket
hakkında olduğunu kanıtlamaz; bu yüzden olaylar `single_source` kalır ve otomatik birleştirilmez.
"""
from datetime import UTC, datetime

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .errors import ProviderError, RateLimited
from .http import HttpClient
from .classify import classify_title
from .watchlist import WATCHLIST, match_companies, provisional_inputs_for_title

URL = "https://api.gdeltproject.org/api/v2/doc/doc"
FMT = "%Y%m%d%H%M%S"


def build_query() -> str:
    names = " OR ".join(f'"{a}"' for c in WATCHLIST.values() for a in c.aliases)
    return f"({names}) sourcelang:english"


def _seen(v: str | None) -> datetime | None:
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y%m%dT%H%M%S"):
        try:
            return datetime.strptime(v or "", fmt)
        except ValueError:
            continue
    return None


class GdeltAdapter(SourceAdapter):
    name = "gdelt"
    display_name = "GDELT (haber keşfi)"
    terms_url = "https://www.gdeltproject.org/about.html"
    config_hint = "GDELT_ENABLED=true ile açılır (varsayılan kapalı; hız limiti dokümante edilmemiş)."

    def __init__(self, enabled: bool, http: HttpClient | None, max_records: int = 25,
                 now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.enabled, self.http, self.max_records, self._now = enabled, http, min(max_records, 250), now

    def is_configured(self) -> bool:
        return self.enabled

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        params = {
            "query": build_query(), "mode": "ArtList", "format": "JSON", "maxrecords": self.max_records,
            "sort": "DateDesc", "startdatetime": window.since.strftime(FMT), "enddatetime": window.until.strftime(FMT),
        }
        resp = self.http.get(URL, params)
        text = resp.text.strip()
        try:
            body = resp.json()
        except ValueError:
            if "limit" in text[:200].lower():
                raise RateLimited("GDELT: istek sınırı uyarısı döndü") from None
            raise ProviderError("GDELT: yanıt JSON değil") from None
        records = []
        for art in (body or {}).get("articles") or []:
            if art.get("url"):
                records.append(RawRecord(self.name, art["url"], fetched_at, art))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        seen, title, url = _seen(p.get("seendate")), p.get("title"), p.get("url")
        if not (seen and title and url):
            self.skip_reasons[raw.provider_id] = "eksik alan (başlık/URL/seendate)"
            return None
        companies = match_companies(title)
        if len(companies) != 1:
            self.skip_reasons[raw.provider_id] = (
                "şirket eşleşmesi belirsiz: başlıkta izleme listesinden şirket yok" if not companies
                else "şirket eşleşmesi belirsiz: başlıkta birden fazla izlenen şirket var")
            return None
        first = companies[0]
        cls = classify_title(title)
        return ArticleCandidate(
            url=url,
            publisher=p.get("domain") or "bilinmiyor",
            title=title,
            published_at=seen,
            event_date=None,
            source_type="news",
            category=first.category,
            event_type=cls.event_type,
            kind=cls.kind,
            classification_note=cls.note,
            companies=tuple(c.name for c in companies),
            sectors=(first.sector,),
            countries=(first.country,),
            provider=self.name,
            external_id=url,
            published_at_estimated=True,
            score_inputs=provisional_inputs_for_title(cls.event_type, True, title) if cls.kind == "event" else {},
        )


def build(settings, http_factory) -> GdeltAdapter:
    http = http_factory(min_interval=6.0) if http_factory else None
    return GdeltAdapter(settings.gdelt_enabled, http, settings.gdelt_max_records)
