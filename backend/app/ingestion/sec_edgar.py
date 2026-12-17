"""SEC EDGAR adaptörü (birincil kaynak: şirket bildirimleri).

Kullanılan uçlar (anahtarsız, tanımlayıcı User-Agent zorunlu, en fazla 10 istek/sn — SEC dokümanı):
  - https://www.sec.gov/files/company_tickers.json      (ticker -> CIK; SEC sayfasında listeli)
  - https://data.sec.gov/submissions/CIK##########.json (son bildirimler, sütunlu dizi)
Alan adları 2026-10-12'de NVDA için canlı yanıtla doğrulandı (SEC'in resmî sayfası alan adlarını saymıyor).

KAYIT TÜRLERİ (M2.6): bir SEC bildirimi bir haber olayı DEĞİLDİR; şirketin kendi açıklamasıdır.
  - 8-K, içeriği olan en az bir kalem taşıyorsa  -> kind="event"  (olay maddeleri korunur)
  - 8-K yalnızca 9.01 (ekler) taşıyorsa           -> kind="document"
  - 10-K / 10-Q / 6-K / 20-F                      -> kind="document" (rutin/genel belge; olay listesine girmez)
  - NT 10-K / NT 10-Q (Form 12b-25, M10.66)        -> kind="document", tür `late_filing_notice` (geç dosyalama bildirimi)
Belgeler kaynak kaydı olarak saklanır ve `kind=document` ile listelenir.

Tarihler: olay tarihi (8-K'de `reportDate`, yalnızca TARİH) ile yayın zamanı (`acceptanceDateTime`) ayrı tutulur.
Bildirim METNİ kopyalanmaz; yalnızca üst veri, kalem kodları/etiketleri ve bağlantı saklanır.
"""
from datetime import UTC, datetime, time

from ..grouping import ArticleCandidate
from .base import RawRecord, SourceAdapter, Window
from .errors import ProviderError, RateLimited
from .http import HttpClient
from .watchlist import WATCHLIST, parse_tickers, provisional_inputs

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
DEFAULT_FORMS = ("8-K", "10-K", "10-Q", "6-K", "20-F", "NT 10-K", "NT 10-Q")  # EDGAR form adı boşluklu, tam eşleşme

# 8-K kalem kodu -> Türkçe etiket. Etiketler bize aittir, SEC metni değildir.
ITEM_LABELS = {
    "1.01": "Önemli anlaşma", "1.02": "Önemli anlaşmanın sona ermesi", "1.03": "İflas/konkordato",
    "1.05": "Siber güvenlik olayı", "2.01": "Varlık edinimi veya elden çıkarma",
    "2.02": "Faaliyet sonuçları ve mali durum", "2.03": "Doğrudan finansal yükümlülük",
    "2.04": "Yükümlülüğü hızlandıran olaylar", "2.05": "Yeniden yapılanma/çıkış maliyetleri",
    "2.06": "Önemli değer düşüklüğü", "3.01": "Borsa kotu/listeleme bildirimi",
    "3.02": "Kayıt dışı hisse satışı", "3.03": "Hissedar haklarında önemli değişiklik",
    "4.01": "Bağımsız denetçi değişikliği", "4.02": "Önceki finansal tablolara güvenilmemesi",
    "5.01": "Kontrol değişikliği", "5.02": "Yönetici/yönetim kurulu değişikliği",
    "5.03": "Esas sözleşme değişikliği", "5.07": "Hissedar oylamasının sonuçları",
    "5.08": "Hissedar toplantısı/aday gösterimi", "7.01": "Düzenleme FD açıklaması",
    "8.01": "Diğer olaylar", "9.01": "Finansal tablolar ve ekler",
}
# Olay türü atanan kalemler; diğer geçerli kalemler "other_8k" olur.
ITEM_TYPE = {
    "1.01": "material_agreement", "1.02": "material_agreement", "1.03": "bankruptcy", "1.05": "cyber_incident",
    "2.01": "m_and_a", "2.02": "earnings", "2.05": "restructuring", "2.06": "impairment",
    "4.01": "auditor_change", "4.02": "non_reliance", "5.02": "management_change",
}
# Aynı bildirimde birden çok kalem varsa en önemlisi başlığı belirler
ITEM_PRIORITY = ["1.03", "4.02", "1.05", "2.01", "2.05", "2.06", "2.02", "1.01", "1.02", "4.01", "5.02",
                 "5.01", "3.01", "2.03", "2.04", "3.02", "3.03", "5.03", "5.07", "5.08", "7.01", "8.01"]


def item_label(code: str) -> str:
    return ITEM_LABELS.get(code, f"Kalem {code} (etiket tanımlı değil)")


def classify(form: str, items_csv: str) -> tuple[str, str, str]:
    """-> (olay_türü, başlık_etiketi, kind)"""
    if form.startswith("8-K"):
        items = [i.strip() for i in (items_csv or "").split(",") if i.strip()]
        if not items:
            return "other_8k", "Bildirim (kalem bilgisi alınamadı)", "event"
        substantive = [i for i in items if i != "9.01"]
        if not substantive:  # yalnızca 9.01: geçerli ama içerik taşımayan ek kalemi
            return "exhibits_only", f"Yalnızca ekler (Kalem 9.01: {ITEM_LABELS['9.01']})", "document"
        ordered = [c for c in ITEM_PRIORITY if c in substantive] + [c for c in substantive if c not in ITEM_PRIORITY]
        top = ordered[0]
        return ITEM_TYPE.get(top, "other_8k"), item_label(top), "event"
    if form == "10-K":
        return "periodic_report", "Yıllık rapor (10-K)", "document"
    if form == "10-Q":
        return "periodic_report", "Üç aylık rapor (10-Q)", "document"
    if form in ("NT 10-K", "NT 10-Q"):
        return "late_filing_notice", f"Geç dosyalama bildirimi ({form}, Form 12b-25)", "document"
    return "foreign_issuer_report", f"Yabancı ihraççı raporu ({form})", "document"


def _parse_acceptance(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt.astimezone(UTC).replace(tzinfo=None) if dt.tzinfo else dt


def _parse_date(value: str | None) -> datetime | None:
    try:
        return datetime.combine(datetime.strptime(value, "%Y-%m-%d").date(), time.min) if value else None
    except ValueError:
        return None


class SecEdgarAdapter(SourceAdapter):
    name = "sec_edgar"
    display_name = "SEC EDGAR"
    terms_url = "https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data"
    config_hint = "SEC_USER_AGENT ayarlanmadı (örn. 'Ad Soyad iletisim@ornek.com'). SEC tanımlayıcı User-Agent ister."

    def __init__(self, user_agent: str | None, tickers: list[str], http: HttpClient | None,
                 forms: tuple[str, ...] = DEFAULT_FORMS, now=lambda: datetime.now(UTC).replace(tzinfo=None)):
        super().__init__()
        self.user_agent, self.tickers, self.http, self.forms, self._now = user_agent, tickers, http, forms, now

    def is_configured(self) -> bool:
        return bool(self.user_agent and "@" in self.user_agent)

    def _resolve_ciks(self) -> dict[str, int]:
        data = self.http.get_json(TICKERS_URL)
        rows = data.values() if isinstance(data, dict) else data
        by_ticker = {}
        for r in rows:
            try:
                by_ticker[str(r["ticker"]).upper()] = int(r["cik_str"])
            except (KeyError, TypeError, ValueError):
                continue
        out = {}
        for t in self.tickers:
            if t in by_ticker:
                out[t] = by_ticker[t]
            else:
                self.failed += 1
                self.warnings.append(f"{t}: CIK bulunamadı")
        return out

    def fetch(self, window: Window) -> list[RawRecord]:
        fetched_at = self._now()
        self.attempted = len(self.tickers)  # birim = şirket
        records: list[RawRecord] = []
        for ticker, cik in self._resolve_ciks().items():
            try:
                data = self.http.get_json(SUBMISSIONS_URL.format(cik=cik))
            except RateLimited:
                raise
            except ProviderError as exc:  # tek şirketin hatası diğerlerini durdurmaz
                self.failed += 1
                self.warnings.append(f"{ticker}: {exc}")
                continue
            recent = (data.get("filings") or {}).get("recent") or {}
            forms = recent.get("form") or []
            for i, form in enumerate(forms):
                def col(name, i=i):
                    arr = recent.get(name) or []
                    return arr[i] if i < len(arr) else None

                filing_date = _parse_date(col("filingDate"))
                acc = col("accessionNumber")
                if form not in self.forms or not acc or filing_date is None or filing_date < window.since.replace(hour=0, minute=0, second=0, microsecond=0):
                    continue
                records.append(RawRecord(self.name, acc, fetched_at, {
                    "ticker": ticker, "cik": cik, "company": data.get("name"), "form": form,
                    "accession": acc, "filing_date": col("filingDate"), "report_date": col("reportDate"),
                    "acceptance": col("acceptanceDateTime"), "primary_doc": col("primaryDocument"),
                    "items": col("items") or "",
                }))
        return records

    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        p = raw.payload
        company = WATCHLIST.get(p.get("ticker"))
        if company is None or not p.get("form") or not p.get("accession"):
            return None
        published = _parse_acceptance(p.get("acceptance"))
        estimated = published is None
        if estimated:
            published = _parse_date(p.get("filing_date"))
            if published is None:
                return None
        event_type, label, kind = classify(p["form"], p.get("items", ""))
        report_date = _parse_date(p.get("report_date"))
        # 8-K'de reportDate olayın gerçekleştiği tarihtir (yalnızca tarih); belgelerde olay = yayın zamanı
        event_date = report_date if (p["form"].startswith("8-K") and report_date) else published
        acc_nodash = p["accession"].replace("-", "")
        doc = p.get("primary_doc") or f"{p['accession']}-index.htm"
        claim = f"Form {p['form']}"
        codes = [c.strip() for c in (p.get("items") or "").split(",") if c.strip()]
        if codes:
            claim += "; kalemler: " + ", ".join(f"{c} {item_label(c)}" for c in codes)
        if p.get("report_date") and event_type != "late_filing_notice":  # NT'de EDGAR reportDate = dosyalama günü, dönem sonu değil
            claim += f"; raporlanan tarih: {p['report_date']}"
        return ArticleCandidate(
            url=f"https://www.sec.gov/Archives/edgar/data/{p['cik']}/{acc_nodash}/{doc}",
            publisher="SEC EDGAR",
            title=f"{company.name}: {p['form']} — {label}",
            published_at=published,
            event_date=event_date,
            source_type="primary_filing",
            category=company.category,
            event_type=event_type,
            companies=(company.name,),
            tickers=((company.ticker, "sec_cik_watchlist"),),  # CIK resolved from this watchlist ticker
            sectors=(company.sector,),
            countries=(company.country,),
            claim=claim,
            provider=self.name,
            external_id=p["accession"],
            published_at_estimated=estimated,
            kind=kind,
            score_inputs=provisional_inputs(event_type) if kind == "event" else {},
        )


def build(settings, http_factory) -> SecEdgarAdapter:
    ua = settings.sec_user_agent
    http = http_factory(headers={"User-Agent": ua or "unconfigured"}, min_interval=0.2, secrets=(ua,) if ua else ()) \
        if http_factory else None
    return SecEdgarAdapter(ua, parse_tickers(settings.sec_tickers), http)
