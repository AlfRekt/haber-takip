from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    title: str | None = None
    publisher: str
    # None: kaynak gerçek yayın zamanını vermiyor (EIA) veya saklanan zaman yayın değil (GDELT ilk görülme)
    published_at: datetime | None = None
    first_seen_at: datetime | None = None
    ingested_at: datetime
    source_type: str
    wire_origin: str | None
    claim: str | None
    contradicts: bool
    is_demo: bool
    provider: str | None = None
    published_at_estimated: bool = False  # True: published_at gerçek yayın zamanı değil (alınma/ilk görülme)


class RevisionOut(BaseModel):
    seq: int  # 0 = ilk alınan değer
    detected_at: datetime  # TESPİT zamanı; kaynağın revizyon yayın tarihi DEĞİLDİR
    value: str  # kaynak metni
    units: str | None
    previous_value: str | None
    previous_units: str | None
    change_kind: str  # initial | value | unit | value_and_unit
    difference: str | None  # TÜRETİLMİŞ (yeni − eski); yalnızca birim aynıysa
    data_quality: str  # ok | unit_changed


class RecentRevisionOut(BaseModel):
    """M10.25: son günlerde TESPİT edilen gösterge revizyonu (bildirim bandı için)."""

    event_id: int | None  # gösterge kaydı (varsa)
    provider: str
    series_id: str
    series_title: str
    period: datetime  # veri dönemi
    detected_at: datetime  # TESPİT zamanı; kaynağın revizyon yayın tarihi DEĞİLDİR
    previous_value: str | None
    value: str
    previous_units: str | None
    units: str | None
    change_kind: str  # value | unit | value_and_unit
    difference: str | None  # TÜRETİLMİŞ (yeni − eski); yalnızca birim aynıysa
    data_quality: str
    is_demo: bool = False


class DerivedChange(BaseModel):
    """Uygulamanın hesapladığı haftalık değişim (kaynak alanı DEĞİL); iki dönemin GÜNCEL değerleriyle."""

    value: str
    units: str
    vs_period: datetime
    formula: str


class ObservationOut(BaseModel):
    series_id: str
    period: datetime
    units: str | None  # güncel kaynak birimi
    current_value: str  # güncel kaynak değeri (metin)
    first_value: str  # ilk alınan değer (metin)
    first_units: str | None
    first_seen_at: datetime
    last_checked_at: datetime
    last_changed_at: datetime | None
    data_quality: str  # ok | unit_changed
    last_check_issue: str | None  # unit_missing | invalid_value | None
    revision_count: int  # ilk değer hariç
    source_ref: str | None  # resmî API referansı (anahtarsız)
    revisions: list[RevisionOut]
    derived_weekly_change: DerivedChange | None = None


class ScoreFactor(BaseModel):
    key: str
    label: str
    weight: float
    value: float
    points: float


class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    summary: str
    category: str
    event_type: str
    event_date: datetime
    # "date": kaynakta yalnızca tarih var (saat gösterme); "datetime": zaman damgası var
    event_date_precision: str = "datetime"
    # M10.9: `event_date` neye dayanıyor? "event" = kaynak ayrı bir olay tarihi verdi (ör. SEC 8-K rapor tarihi);
    # "publication" = kaynakta olay tarihi yok, bir kaynağın yayın zamanı kullanıldı; "first_seen" = yayın zamanı da yok,
    # ilk görülme/alınma zamanı kullanıldı; "period" = gösterge veri dönemi. Saklanan veriden türetilir (şema değişmedi).
    event_date_basis: str = "event"
    # En erken GERÇEK yayın zamanı; hiçbir kaynak yayın zamanı vermiyorsa None (alınma zamanı yayın sayılmaz)
    published_at: datetime | None = None
    # M4: olaya bağlı kaynakların `ingested_at` değerlerinin EN YENİSİ ("Kaynağın son alınma zamanı"). Yayın tarihi DEĞİLDİR, olay tarihi DEĞİLDİR;
    # kaynakta alınma zamanı yoksa (kaynak yok) None — tahmin edilmez.
    source_last_ingested_at: datetime | None = None
    companies: list[str]
    sectors: list[str]
    countries: list[str]
    importance_score: float
    verification_status: str
    source_count: int
    is_demo: bool
    kind: str = "event"  # event | document | indicator
    revision_count: int = 0  # M2.7: gösterge değeri kaç kez revize edildi (ilk alınan hariç)
    topic: str = "unclassified"  # M3.2: konu kodu (olay türünden türetilir; kategori ≠ önem puanı)
    topic_label: str = "Sınıflandırılmamış"


class EventDetail(EventSummary):
    why_it_matters: str
    market_impact: str
    score_factors: list[ScoreFactor]
    verification_reason: str
    # "document": kayıt resmî belgenin kendisi | "claim": haber iddiaları (belge varlığı iddiayı doğrulamaz)
    verification_scope: str = "claim"
    has_primary_document: bool = False
    observation: ObservationOut | None = None  # M2.7: gösterge gözlemi + revizyon geçmişi
    classification_note: str | None = None  # M3.2: sınıflandırma gerekçesi (veya sınıflandırılmama nedeni)
    related_suggestions: list["RelatedSuggestion"] = []  # M3.2: ilişkilendirme ÖNERİLERİ (birleştirilmedi)
    redirected_from: int | None = None  # M7.3: requested id was merged into this event
    sources: list[SourceOut]


class RelatedSuggestion(BaseModel):
    event_id: int
    title: str
    source_types: list[str]
    reasons: list[str]


class ReportHighlight(BaseModel):
    id: int
    title: str
    category: str
    importance_score: float
    verification_status: str


class ContinuingEvent(EventSummary):
    sources_in_period: int  # M10.49: pencere içinde gerçek yayın zamanı olan kaynak sayısı
    last_source_published_at: datetime  # bu kaynakların en yenisi (UTC)


class WeeklyReport(BaseModel):
    is_demo: bool
    generated_at: datetime
    executive_summary: str
    events: list[EventSummary]
    available_companies: list[str] = []  # M2: filtre seçenekleri (filtreden bağımsız)
    filters_applied: bool = False  # M2
    # M7.0: kullanılan olay tarihi aralığı (UTC, iki uç dahil); None = sınırsız. period_default: parametre verilmedi → son 7 gün
    period_start: date | None = None
    period_end: date | None = None
    period_default: bool = False
    # M7.0: kural tabanlı yapılandırılmış özet (AI yok, tahmin yok)
    top_events: list[ReportHighlight] = []
    category_counts: dict[str, int] = {}
    verification_counts: dict[str, int] = {}
    # M10.49: olay tarihi pencereden önce (en fazla CONTINUING_MAX_DAYS gün) ama pencere içinde gerçek yayın zamanlı kaynağı olan
    # olaylar. `events`, sayımlar ve öne çıkanlar bunları İÇERMEZ (ayrı bölüm); olay tarihi, puan ve doğrulama değişmez.
    continuing_events: list[ContinuingEvent] = []


class MergeSuggestionOut(BaseModel):
    id: int
    event_id: int
    other_event_id: int
    reasons: list[str]
    created_at: datetime
    status: str = "pending"  # M10.10


class ReviewEvent(EventSummary):
    """M10.10: birleştirme incelemesinde bir taraf: olay özeti + kaynakları (karar için gereken her şey)."""
    sources: list[SourceOut]


class MergeReviewItem(BaseModel):
    """M10.10: bekleyen bir birleştirme önerisi. `into` = korunacak (daha eski) olay, `other` = içine taşınacak olay."""
    id: int
    reasons: list[str]
    created_at: datetime
    into: ReviewEvent
    other: ReviewEvent
    # Birleşirse ne olur (aynı `verify` kuralıyla, yazmadan hesaplanır). Aynı ajans/kopya haberler bağımsız teyit sayılmaz.
    merged_verification_status: str
    merged_verification_reason: str
    merged_source_count: int
    # M10.11: kayıtlı gerekçedeki benzerlik öneri anındaki eski kurallarla hesaplandı (birebir aynı başlıklarda 0.05 görüldü);
    # bu değer GÜNCEL başlıklarla yeniden hesaplanır. Yalnız bilgidir: hiçbir öneriyi otomatik seçmez/reddetmez.
    current_title_similarity: float = 0.0
    status: str = "pending"
    # Birbirine öneriyle bağlı olaylar kümesi (aynı liste içindeki çiftlerden bağlantılı bileşen; anahtar = en küçük olay kimliği).
    cluster: int = 0
    cluster_event_ids: list[int] = []


class BatchRejectIn(BaseModel):
    """M10.11: YALNIZ kullanıcının tek tek seçtiği öneri kimlikleri; ölçüt/eşik kabul edilmez."""
    ids: list[int]


class MergeDecisionOut(BaseModel):
    suggestion_id: int
    decision: str  # merged | rejected | reopened
    into_event_id: int | None = None
    from_event_id: int | None = None


class RunOut(BaseModel):
    status: str
    started_at: datetime
    finished_at: datetime
    fetched: int
    new_raw: int
    attached: int
    new_events: int
    duplicates: int
    skipped: int
    message: str


class UnitStatus(BaseModel):
    """M10.13: one feed of a multi-feed source, from its latest attempt. Times are collection times (UTC)."""

    key: str
    status: str  # ok | error | empty
    items: int  # items parsed in the latest attempt (not new records)
    message: str
    consecutive_problems: int  # latest attempts in a row where this feed was error/empty (0 = healthy now)
    last_ok_at: datetime | None  # last attempt where this feed parsed items; None = not within the recorded history


class SourceStatus(BaseModel):
    """Anahtar/kimlik bilgisi İÇERMEZ; yalnızca yapılandırılmış olup olmadığı."""

    name: str
    display_name: str
    configured: bool
    config_hint: str | None  # yalnızca yapılandırılmamışsa
    terms_url: str
    min_run_interval_minutes: int
    last_run: RunOut | None
    # M4.2 güncellik (kural: app/ingestion/schedule.py). Zamanlar UTC; son TOPLAMA zamanıdır, yayın tarihi değildir.
    freshness: str  # fresh | stale | never_run | failing | disabled
    stale_after_hours: int | None  # None: bu kaynak için bayatlık uyarısı yok
    last_success_at: datetime | None
    last_error_at: datetime | None
    last_error_message: str | None  # runner'da maskelenmiş; anahtar içermez
    units: list[UnitStatus] | None = None  # M10.13: per-feed state (only sources that record units)


class CongressTradeOut(BaseModel):
    """M5.4: one disclosed trade row. Raw document values; no score, no estimated amount, no aggregation."""
    id: int
    chamber: str
    member_name: str  # raw index name parts joined; never merged or corrected
    state_district: str | None
    asset_name_raw: str
    ticker: str | None  # only if written in the document
    asset_type_code: str | None
    transaction_type_raw: str
    transaction_type: str
    transaction_date: date | None  # date of the trade
    notified_date: date | None  # date the filer was notified of the trade (document column)
    filed_date: date | None  # date the report was filed with the Clerk (index); separate from the trade date
    amount_range_label: str  # verbatim disclosed range label
    owner_code_raw: str | None
    owner: str
    owner_inferred: bool  # True: owner column empty in the document -> "self" is an assumption
    subholding_of_raw: str | None  # M10.41a: verbatim "Subholding Of" account; same trade in two accounts = two rows
    description_raw: str | None
    source_doc_id: str
    document_url: str  # official PDF
    retrieved_at: datetime  # index data written
    parsed_at: datetime | None  # PDF downloaded and parsed
    parse_status: str
    parser_version: str | None


class CongressTradePage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[CongressTradeOut]
    notice: str


class EventCongressTradeOut(CongressTradeOut):
    """M5.5: a trade whose document ticker equals one of the event's tickers. The match is the only link: it implies no
    causality, timing or information advantage and does not feed the event's score, verification or sources."""
    match: str = "ticker"
    matched_ticker: str


class EventCongressTradePage(BaseModel):
    event_id: int
    event_tickers: list[str]  # see ticker_basis
    # "event_tickers": stored Event.tickers (M5.6, adapter structured data); "watchlist_canonical_name": M5.5 fallback,
    # exact equality with the watchlist's canonical company name
    ticker_basis: str
    ticker_sources: list[dict] = []  # stored {ticker, basis} entries when ticker_basis == "event_tickers"
    no_ticker_reason: str | None  # why event_tickers is empty; None when it is not
    total: int
    limit: int
    offset: int
    items: list[EventCongressTradeOut]
    notice: str


class CongressReviewPage(BaseModel):
    """M10.34: elle kontrol listesi sayfalı (geçmiş yıllarla 3 binden fazla belge; hepsini birden çizmek sayfayı kilitliyordu)."""
    total: int
    limit: int
    offset: int
    items: list["CongressReviewItem"]


class CongressReviewItem(BaseModel):
    """A filing that needs a human: scanned/partly unparseable (`needs_manual_review`) or not downloadable (`failing`)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    chamber: str
    member_name: str
    state_district: str | None
    source_doc_id: str
    filed_date: date | None
    document_url: str
    document_format: str
    parse_status: str
    parse_notes: str | None
    download_attempts: int
    parsed_at: datetime | None
    trade_rows: int  # rows stored from this document (partial parse keeps clean rows)


# ---- M10.26: insan değerlendirmesi (altın küme) ----
class ReviewSource(BaseModel):
    ref: str
    title: str | None
    url: str | None
    publisher: str | None
    excerpt: str | None = None


class ReviewItem(BaseModel):
    analysis_id: int
    event_id: int
    event_title: str
    model: str
    prompt_version: str
    created_at: datetime
    layer: str  # interpretation | watch_item | prediction | guard_removed
    index: int
    text: str
    evidence: str | None = None  # modelin kaynaktan alıntısı (yorumlarda)
    refs: list[str] = []
    guard_reason: str | None = None  # guard_removed: korumanın çıkarma gerekçesi
    truncated: bool = False  # guard_removed: kayıtta yalnız ilk 120 karakter var
    sources: list[ReviewSource]
    label: str | None = None
    note: str | None = None


class LabelIn(BaseModel):
    analysis_id: int
    layer: str
    index: int
    text: str  # istemcinin gördüğü metin; sunucudaki öğeyle aynı olmalı
    label: str
    note: str | None = None


class LabelOut(BaseModel):
    analysis_id: int
    layer: str
    index: int
    label: str
    note: str | None
    labeled_at: datetime


class ReviewSummary(BaseModel):
    total_items: int
    labeled: int
    by_layer: dict[str, dict[str, int]]  # katman -> etiket -> adet (etiketsiz: "unlabeled")


class PredictionOutcomeOut(BaseModel):
    """M10.30: bir AI tahmininin fiyatla karşılaştırılması. Fiyatlar Alpaca IEX düzeltilmiş günlük kapanışlarıdır."""

    analysis_id: int
    item_index: int
    event_id: int
    event_title: str
    entity: str
    ticker: str | None
    direction: str
    horizon: str
    predicted_at: datetime
    due_date: date
    status: str  # pending | resolved | untrackable | no_data
    reason: str
    baseline_date: date | None
    end_date: date | None
    return_pct: float | None
    benchmark_return_pct: float | None
    hit: bool | None
    excess_hit: bool | None
    price_source: str
    checked_at: datetime | None


class HorizonSummary(BaseModel):
    resolved: int
    hits: int
    excess_hits: int


class PredictionTrackingOut(BaseModel):
    items: list[PredictionOutcomeOut]
    total: int
    pending: int
    resolved: int
    untrackable: int
    no_data: int
    hits: int
    excess_hits: int
    by_horizon: dict[str, HorizonSummary]
    benchmark: str
    last_checked_at: datetime | None


class CongressMovedTradeOut(CongressTradeOut):
    """M10.31: bildirilen işlem + işlemden sonraki fiyat hareketi (varsa). KÂR DEĞİLDİR: tutar hesaba katılmaz."""
    base_date: date | None = None
    end_date: date | None = None
    return_pct: float | None = None  # hisse
    benchmark_return_pct: float | None = None  # SPY
    relative_pct: float | None = None  # hisse − SPY
    score_pct: float | None = None  # alışta relative, satışta −relative


class CongressTopMember(BaseModel):
    rank: int
    member_name: str
    chamber: str
    state_district: str | None
    scored_trades: int
    total_trades: int
    avg_score_pct: float
    hit_rate: float
    trades: list[CongressMovedTradeOut]  # bildirim tarihi en yeni önce


class CongressTopMembersOut(BaseModel):
    members: list[CongressTopMember]
    horizon_days: int
    min_trades: int
    benchmark: str
    eligible_members: int
    period_from: date | None  # puanlanan işlemlerin işlem tarihi aralığı
    period_to: date | None
    price_rows: int
    prices_fetched_at: datetime | None
    notice: str
    method: str
