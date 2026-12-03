"""EIA Open Data v2 adaptörü (resmî enerji verisi; haber DEĞİL, veri noktası).

Kaynak dokümanı (doğrulandı): https://www.eia.gov/opendata/documentation.php
  - temel URL https://api.eia.gov/v2/, `/data` ile veri; anahtar `api_key` sorgu parametresi (zorunlu),
  - `data[]`, `facets[...][]`, `frequency`, `sort[0][column|direction]`, `length`, `offset`; JSON en fazla 5000 satır.
CANLI DOĞRULAMA (2026-10-12, kontrollü 3 istek): `petroleum/stoc/wstk` rotası GEÇERLİ (haftalık, `YYYY-MM-DD`,
facet'ler duoarea/product/process/series, veri kolonu `value`); `WCESTUS1` seri listesinde VAR ("U.S. Ending Stocks
excluding SPR of Crude Oil (Thousand Barrels)"); satır alanları period, duoarea, area-name, product, product-name,
process, process-name, series, series-description, value (metin), units ("MBBL"). Yanıtta `request` nesnesi API
ANAHTARINI geri yansıtır (resmî dokümanda da yazar): yanıt gövdesi asla loglanmaz/saklanmaz, ham kayda yalnızca
seçilmiş satır alanları girer. Yanıtta dokümanda adı geçmeyen üst düzey `warnings` anahtarı da görüldü; içeriği
`provider_notes`'a (maskelenerek) alınır ve başarısızlık sayılmaz.
Yalnızca bu şekilde DOĞRULANMIŞ seriler (`verified=True`) varsayılan olarak çekilir; diğerleri `ALL_SERIES`'te
doğrulanmamış olarak durur.

Tarihler: `period` = verinin ait olduğu hafta (olay tarihi). API yayın zamanı vermez; bu yüzden
published_at = alınma zamanı ve `published_at_estimated=True` işaretlenir.
Değişim (bir önceki dönem değerine göre) bu uygulama tarafından HESAPLANIR; kaynak kolonu değildir ve claim'de
belirtilir. Satırlar API'nin döndürdüğü sıraya GÜVENİLMEDEN `period`'a göre sıralanır.

KAYIT TÜRÜ (M2.6): EIA sayısal verisi tek başına bir piyasa olayı değildir -> kind="indicator" (enerji göstergesi).
Göstergeler olay listesine girmez; `kind=indicator` ile listelenir. Otomatik "olaya terfi" kuralı yoktur:
beklentiye göre sürpriz ölçmek için konsensüs verisi gerekir (kapsam dışı).
"""
from dataclasses import dataclass
from datetime import UTC, datetime, time
from decimal import Decimal, InvalidOperation

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .errors import ProviderError, QuotaExceeded, RateLimited
from ..indicators import ObservationInput
from .http import HttpClient, scrub

BASE = "https://api.eia.gov/v2"


@dataclass(frozen=True)
class Series:
    key: str  # iç ad
    route: str
    series_id: str
    frequency: str
    title_tr: str
    unit_hint: str  # YALNIZCA dokümantasyon; kayıt birimi her zaman kaynak yanıtındaki `units`'tir (uydurulmaz)
    page: str  # herkese açık bilgi sayfası (kayıt URL'si olarak kullanılır)
    verified: bool = False  # rota + seri kimliği canlı yanıtla doğrulandı mı
    official_name: str = ""  # EIA'nın seri adı (doğrulanmışsa; kaynak metni)


ALL_SERIES = [
    Series("crude_stocks", "petroleum/stoc/wstk", "WCESTUS1", "weekly",
           "ABD ham petrol stokları (SPR hariç)", "MBBL = bin varil", "https://www.eia.gov/petroleum/supply/weekly/",
           verified=True, official_name="U.S. Ending Stocks excluding SPR of Crude Oil (Thousand Barrels)"),
    # M10.14 (2026-12-03): the three below were verified live (series facet list + 3 data rows each; weekly,
    # YYYY-MM-DD, units MBBL / BCF). Official names are copied from the API's series-description.
    Series("gasoline_stocks", "petroleum/stoc/wstk", "WGTSTUS1", "weekly",
           "ABD toplam benzin stokları", "MBBL = bin varil", "https://www.eia.gov/petroleum/supply/weekly/",
           verified=True, official_name="U.S. Ending Stocks of Total Gasoline (Thousand Barrels)"),
    Series("distillate_stocks", "petroleum/stoc/wstk", "WDISTUS1", "weekly",
           "ABD distilat yakıt stokları", "MBBL = bin varil", "https://www.eia.gov/petroleum/supply/weekly/",
           verified=True, official_name="U.S. Ending Stocks of Distillate Fuel Oil (Thousand Barrels)"),
    Series("natgas_storage", "natural-gas/stor/wkly", "NW2_EPG0_SWO_R48_BCF", "weekly",
           "ABD (Alt 48) doğal gaz depolama", "BCF = milyar fit küp", "https://ir.eia.gov/ngs/ngs.html",
           verified=True, official_name="Weekly Lower 48 States Natural Gas Working Underground Storage (Billion Cubic Feet)"),
]
SERIES = [s for s in ALL_SERIES if s.verified]
# Unit codes as EIA returns them (read from live responses); explanation only, values are never converted.
UNIT_EXPLAINED = {"MBBL": "bin varil", "BCF": "milyar fit küp"}
FETCH_ROWS = 6  # son 6 dönem; ilk N tanesi pencereye göre emisyon, kalanı değişim hesabı için
EXPECTED_DATE_FORMAT = "YYYY-MM-DD"


def reference_for(s: "Series") -> str:
    """Resmî API referansı (ANAHTARSIZ; çağırmak için api_key gerekir). Dönem ayrıca `period` alanında tutulur."""
    return f"{BASE}/{s.route}/data/?frequency={s.frequency}&data[0]=value&facets[series][]={s.series_id}"


def _num(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


ROW_CAP = 5000
_ROW_CAP_NOTE = "5000 rows"


def _note_parts(notes) -> list[str]:
    """`warnings` bir liste/sözlük/metin olabilir; her notu okunur ayrı bir metne çevirir."""
    if not notes:
        return []
    items = notes if isinstance(notes, list) else [notes]
    parts = []
    for n in items:
        if isinstance(n, dict):
            parts.append(": ".join(str(n[k]) for k in ("warning", "description") if n.get(k)))
        else:
            parts.append(str(n))
    return [x for x in parts if x]


def _dec(v) -> Decimal | None:
    """Kaynak metnini hassasiyet kaybı olmadan ondalığa çevirir (float yuvarlama artefaktı yok)."""
    try:
        d = Decimal(str(v).strip())
        return d if d.is_finite() else None
    except (InvalidOperation, ValueError):
        return None


def _period(v) -> datetime | None:
    try:
        return datetime.combine(datetime.strptime(str(v), "%Y-%m-%d").date(), time.min)
    except ValueError:
        return None


class EiaAdapter(SourceAdapter):
    name = "eia"
    display_name = "EIA Open Data"
    terms_url = "https://www.eia.gov/opendata/"
    config_hint = "EIA_API_KEY ayarlanmadı. Ücretsiz anahtar: https://www.eia.gov/opendata/"

    def __init__(self, api_key: str | None, http: HttpClient | None, series: list[Series] | None = None,
                 now=lambda: datetime.now(UTC).replace(tzinfo=None), rows: int = FETCH_ROWS):
        super().__init__()
        self.api_key, self.http, self.series, self._now = api_key, http, series or SERIES, now
        self.rows = max(2, min(int(rows), 50))  # istek başına satır; üst sınır nezaket için

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _check_error(self, body: dict) -> None:
        err = body.get("error") if isinstance(body, dict) else None
        if err:
            text = str(err).lower()
            if "limit" in text or "exceed" in text or "too many" in text:
                raise RateLimited("EIA: istek sınırı aşıldı (anahtar geçici olarak askıya alınmış olabilir)")
            raise ProviderError("EIA: API hata döndürdü")

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        self.attempted = len(self.series)  # birim = seri
        records: list[RawRecord] = []
        for s in self.series:
            params = {
                "api_key": self.api_key, "frequency": s.frequency, "data[0]": "value",
                "facets[series][]": s.series_id, "sort[0][column]": "period",
                "sort[0][direction]": "desc", "length": self.rows,
            }
            try:
                body = self.http.get_json(f"{BASE}/{s.route}/data/", params)
                self._check_error(body)
            except (RateLimited, QuotaExceeded):
                raise
            except ProviderError as exc:  # bir serinin hatası diğerlerini durdurmaz
                self.failed += 1
                self.warnings.append(f"{s.series_id}: {exc}")
                continue
            resp = (body or {}).get("response") or {}
            raw_rows = resp.get("data") or []
            # EIA her yanıta "5000 satır sınırı" uyarısını ekliyor (3 satır istesek de, canlı gözlem). Satır sayısı
            # sınıra yaklaşmadıkça bu uyarı geçerli değildir ve kaydedilmez; diğer notlar bilgilendirme olarak saklanır.
            for note in _note_parts((body or {}).get("warnings") or (body or {}).get("warning") or resp.get("warning")):
                if _ROW_CAP_NOTE in note and len(raw_rows) < ROW_CAP:
                    continue
                self.provider_notes.append(scrub(note)[:300])  # başarısızlık değil; anahtar benzeri değerler maskelenir
            fmt, freq = resp.get("dateFormat"), resp.get("frequency")
            if (fmt and fmt != EXPECTED_DATE_FORMAT) or (freq and freq != s.frequency):
                self.failed += 1
                self.warnings.append(f"{s.series_id}: beklenmeyen tarih biçimi/frekans (dateFormat={fmt}, frequency={freq})")
                continue
            # Geçerli dönemli satırlar, API sırasından bağımsız olarak yeniden eskiye sıralanır
            rows = sorted((r for r in raw_rows if _period(r.get("period")) is not None),
                          key=lambda r: _period(r["period"]), reverse=True)
            cutoff = window.since.replace(hour=0, minute=0, second=0, microsecond=0)
            for row in rows:  # revizyon gözlemi: pencereden bağımsız, geçerli dönemli TÜM satırlar (değeri olmayanlar dahil)
                v = row.get("value")
                self.observations.append(ObservationInput(
                    provider=self.name, series_id=s.series_id, period=_period(row["period"]),
                    value_text=None if v is None else str(v), units=row.get("units"),
                    description=row.get("series-description"), source_ref=reference_for(s)))
            for i, row in enumerate(rows):
                if _period(row["period"]) < cutoff:
                    continue
                # Önceki dönem: sayısal değeri olan bir sonraki (daha eski) satır
                prev_row = next((r for r in rows[i + 1:] if _num(r.get("value")) is not None), None)
                records.append(RawRecord(self.name, f"{s.series_id}:{row.get('period')}", fetched_at, {
                    "series_key": s.key, "series_id": s.series_id, "period": row.get("period"),
                    "value": row.get("value"), "units": row.get("units"),
                    "prev_value": str(prev_row.get("value")) if prev_row else None,
                    "prev_units": prev_row.get("units") if prev_row else None,
                    "prev_period": prev_row.get("period") if prev_row else None,
                    "description": row.get("series-description"),
                }))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        spec = next((s for s in self.series if s.series_id == p.get("series_id")), None)
        period, value = _period(p.get("period")), _dec(p.get("value"))
        if spec is None or period is None or value is None:
            self.skip_reasons[raw.provider_id] = "eksik/geçersiz alan (seri, dönem veya sayısal değer)"
            return None
        units = (p.get("units") or "").strip() or None  # kaynak birimi; yoksa UYDURULMAZ
        name = p.get("description") or spec.official_name or spec.series_id
        claim = f"Kaynak seri: {spec.series_id} — {name}. {p['period']} dönemi değeri: {p.get('value')} "
        claim += f"{units}." if units else "(birim kaynak yanıtında belirtilmemiş)."
        if units in UNIT_EXPLAINED:
            claim += f" ({units} = {UNIT_EXPLAINED[units]}; kaynak birimi korundu, birim dönüşümü yapılmadı.)"
        prev = _dec(p.get("prev_value"))
        if prev is not None and units and p.get("prev_units") == units:
            diff = value - prev
            claim += (f" Değişim = {p['period']} değeri − {p.get('prev_period')} değeri = {value} − {prev} = {diff:+} {units}"
                      " (uygulama tarafından hesaplandı, kaynak alanı değildir).")
        return ArticleCandidate(
            url=spec.page,
            publisher="U.S. Energy Information Administration (EIA)",
            title=f"EIA göstergesi: {spec.title_tr} — {p['period']}",
            published_at=raw.fetched_at,  # SAKLAMA değeri; kaynak yayın zamanı vermez -> API bunu "yayın tarihi" diye sunmaz
            event_date=period,
            source_type="official_data",
            category="us_energy",
            event_type="energy_data",
            companies=(),
            sectors=("Enerji",),
            countries=("ABD",),
            claim=claim,
            summary=claim,
            provider=self.name,
            external_id=raw.provider_id,
            url_is_identity=False,
            published_at_estimated=True,
            kind="indicator",
            score_inputs={},
        )


def build(settings, http_factory) -> EiaAdapter:
    key = settings.eia_api_key
    http = http_factory(secrets=(key,) if key else (), min_interval=1.0) if http_factory else None
    return EiaAdapter(key, http, rows=getattr(settings, "eia_fetch_rows", FETCH_ROWS))

