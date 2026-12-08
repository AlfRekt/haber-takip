"""Veri modeli. Event (olay) ve SourceArticle (kaynak haber) ayrı tutulur.

Doğrulama durumu ve önem puanı veritabanında önbelleklenir ama
`verification.py` / `scoring.py` içindeki saf fonksiyonlarla hesaplanır;
böylece gerekçeleri açıklanabilir ve test edilebilir kalır.
"""
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)  # idempotent seed anahtarı
    title: Mapped[str] = mapped_column(String(300))
    summary: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(40), index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    event_date: Mapped[datetime] = mapped_column(DateTime)
    published_at: Mapped[datetime] = mapped_column(DateTime)  # en erken kaynak yayını
    companies: Mapped[list] = mapped_column(JSON, default=list)
    sectors: Mapped[list] = mapped_column(JSON, default=list)
    countries: Mapped[list] = mapped_column(JSON, default=list)
    why_it_matters: Mapped[str] = mapped_column(Text)
    market_impact: Mapped[str] = mapped_column(Text)  # olası etki; kesin tahmin değil
    score_inputs: Mapped[dict] = mapped_column(JSON, default=dict)
    importance_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    score_factors: Mapped[list] = mapped_column(JSON, default=list)
    verification_status: Mapped[str] = mapped_column(String(40), default="unverified")
    verification_reason: Mapped[str] = mapped_column(Text, default="")
    is_demo: Mapped[bool] = mapped_column(default=False)
    # M2.6: event | document | indicator. Liste/rapor varsayılanı yalnızca 'event'.
    kind: Mapped[str] = mapped_column(String(20), default="event")
    # M3.2: başlık sınıflandırmasının GEREKÇESİ (kural kimliği: açıklama | sınıflandırılmama nedeni); yoksa None
    classification_note: Mapped[str | None] = mapped_column(String(400), nullable=True)
    # M5.6: [{"ticker": "NVDA", "basis": "finnhub_symbol"}, ...] written only from an adapter's structured data
    # (request symbol, CIK->watchlist, feed owner), never from text; union of the event's sources, sorted.
    tickers: Mapped[list] = mapped_column(JSON, default=list)

    sources: Mapped[list["SourceArticle"]] = relationship(
        back_populates="event", cascade="all, delete-orphan", order_by="SourceArticle.published_at"
    )
    # M2.7: gösterge olaylarının (kind=indicator) seri/dönem gözlemi; yoksa None
    observation: Mapped["IndicatorObservation | None"] = relationship(back_populates="event", uselist=False)


class SourceArticle(Base):
    __tablename__ = "source_articles"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    url: Mapped[str] = mapped_column(String(1000), index=True)
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)  # M2: gruplama için makale başlığı
    publisher: Mapped[str] = mapped_column(String(200))
    published_at: Mapped[datetime] = mapped_column(DateTime)
    ingested_at: Mapped[datetime] = mapped_column(DateTime)
    source_type: Mapped[str] = mapped_column(String(40))  # primary_filing | company_pr | press_release_wire | regulator | wire | news | news_aggregated | official_data
    # Aynı ajans haberinin kopyalarını bağımsız saymamak için orijinal kaynak
    wire_origin: Mapped[str | None] = mapped_column(String(100), nullable=True)
    claim: Mapped[str | None] = mapped_column(Text, nullable=True)  # kaynağın öne sürdüğü iddia
    contradicts: Mapped[bool] = mapped_column(default=False)
    is_demo: Mapped[bool] = mapped_column(default=False)
    # M2.5: canlı kaynak izi
    provider: Mapped[str | None] = mapped_column(String(40), nullable=True)  # sec_edgar | eia | alpha_vantage | gdelt
    external_id: Mapped[str | None] = mapped_column(String(300), nullable=True)  # sağlayıcının kayıt kimliği
    # Sağlayıcı gerçek yayın zamanını vermiyorsa True (published_at yerine alınma/ilk görülme zamanı konur)
    published_at_estimated: Mapped[bool] = mapped_column(default=False)
    # False: URL tek başına kimlik değildir (ör. EIA'da tüm veri noktaları aynı sayfaya bağlanır)
    url_is_identity: Mapped[bool] = mapped_column(default=True)
    # M2.6: True ise bu kaynak olaya kural eşleşmesiyle (şirket/tür/tarih) sonradan eklenmiştir;
    # eşleşme, kaynağın diğer kaynakların iddialarını doğruladığı anlamına gelmez.
    attached_by_rule: Mapped[bool] = mapped_column(default=False)

    event: Mapped[Event] = relationship(back_populates="sources")


class MergeSuggestion(Base):
    """Otomatik birleştirilmeyen, belirsiz eşleşmeler (insan incelemesi için).

    (event_id, other_event_id) çifti tekildir; gruplama tekrar çalışınca çoğalmaz.
    """

    __tablename__ = "merge_suggestions"
    __table_args__ = (UniqueConstraint("event_id", "other_event_id", name="uq_merge_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)  # makalenin açtığı olay
    other_event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)  # olası eşleşme
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    # M10.10: insan kararı. "pending" | "rejected" (onaylanan öneri birleştirmeyle çözülür ve silinir; birleştirme event_merges'te
    # kayıtlıdır). Reddedilen öneri SİLİNMEZ: çift kayıtlı kaldığı için gruplama aynı öneriyi yeniden eklemez.
    status: Mapped[str] = mapped_column(String(20), default="pending", server_default="pending")
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class RawRecord(Base):
    """Sağlayıcıdan alınan HAM kayıt (normalize edilmemiş). (provider, provider_id) tekildir."""

    __tablename__ = "raw_records"
    __table_args__ = (UniqueConstraint("provider", "provider_id", name="uq_raw_provider_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(40), index=True)
    provider_id: Mapped[str] = mapped_column(String(300))
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
    payload: Mapped[dict] = mapped_column(JSON)
    normalized: Mapped[bool] = mapped_column(default=False)  # False: normalize edilemedi/atlandı
    note: Mapped[str | None] = mapped_column(String(300), nullable=True)


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(40), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime)
    finished_at: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(30))  # ok | disabled | skipped_recent | error | rate_limited | quota_exceeded | auth_error | unavailable
    fetched: Mapped[int] = mapped_column(default=0)
    new_raw: Mapped[int] = mapped_column(default=0)
    attached: Mapped[int] = mapped_column(default=0)
    new_events: Mapped[int] = mapped_column(default=0)
    duplicates: Mapped[int] = mapped_column(default=0)
    skipped: Mapped[int] = mapped_column(default=0)
    message: Mapped[str] = mapped_column(String(500), default="")
    # M10.13: per-unit result of multi-feed sources (official_rss): [{key, status: ok|error|empty, items, message}]
    units: Mapped[list | None] = mapped_column(JSON, nullable=True, default=None)


class IndicatorObservation(Base):
    """Bir göstergenin (seri) bir veri dönemindeki GÜNCEL değeri ve izleme bilgisi (M2.7).

    Kaynaktan geldiği biçimde saklanır: `value_text` kaynak metnidir (ör. "424134"), `units` kaynak birimidir.
    Geçmiş değerler `IndicatorRevision`'da durur; burası yalnızca "şu an kaynak ne diyor" özetidir.
    """

    __tablename__ = "indicator_observations"
    __table_args__ = (UniqueConstraint("provider", "series_id", "period", name="uq_observation_series_period"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(40), index=True)
    series_id: Mapped[str] = mapped_column(String(80))
    period: Mapped[datetime] = mapped_column(DateTime)  # veri dönemi (yalnızca tarih; UTC gece yarısı)
    value_text: Mapped[str] = mapped_column(String(60))  # güncel kaynak değeri (metin)
    units: Mapped[str | None] = mapped_column(String(40), nullable=True)
    description: Mapped[str | None] = mapped_column(String(300), nullable=True)  # kaynağın seri adı
    source_ref: Mapped[str | None] = mapped_column(String(400), nullable=True)  # resmî API referansı (ANAHTARSIZ)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime)  # değer uygulamaya ilk ne zaman ulaştı
    last_checked_at: Mapped[datetime] = mapped_column(DateTime)  # seri+dönem en son ne zaman başarıyla kontrol edildi
    last_changed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)  # son revizyon tespit zamanı
    # Kalıcı durum: "ok" | "unit_changed" (geçmişte birim değişti: eski/yeni değerler doğrudan karşılaştırılamaz)
    data_quality: Mapped[str] = mapped_column(String(30), default="ok")
    # Geçici sorun (son kontrolde): "unit_missing" | "invalid_value" | None
    last_check_issue: Mapped[str | None] = mapped_column(String(30), nullable=True)
    event_id: Mapped[int | None] = mapped_column(ForeignKey("events.id"), nullable=True, index=True)

    event: Mapped["Event | None"] = relationship(back_populates="observation")
    revisions: Mapped[list["IndicatorRevision"]] = relationship(
        back_populates="observation", cascade="all, delete-orphan", order_by="IndicatorRevision.seq"
    )


class IndicatorRevision(Base):
    """Bir gözlemin değer/birim geçmişi. seq=0 İLK alınan değerdir; sonrakiler revizyondur. Silinmez, ezilmez."""

    __tablename__ = "indicator_revisions"
    __table_args__ = (UniqueConstraint("observation_id", "seq", name="uq_revision_seq"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    observation_id: Mapped[int] = mapped_column(ForeignKey("indicator_observations.id"), index=True)
    seq: Mapped[int] = mapped_column()
    value_text: Mapped[str] = mapped_column(String(60))  # bu revizyondaki kaynak değeri (metin)
    units: Mapped[str | None] = mapped_column(String(40), nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime)  # TESPİT zamanı (kaynağın yayın tarihi DEĞİLDİR)
    previous_value_text: Mapped[str | None] = mapped_column(String(60), nullable=True)
    previous_units: Mapped[str | None] = mapped_column(String(40), nullable=True)
    change_kind: Mapped[str] = mapped_column(String(20))  # initial | value | unit | value_and_unit
    # TÜRETİLMİŞ (kaynak alanı değil): yeni − eski, yalnızca birim aynıysa; aksi hâlde None
    difference_text: Mapped[str | None] = mapped_column(String(60), nullable=True)
    data_quality: Mapped[str] = mapped_column(String(30), default="ok")  # ok | unit_changed

    observation: Mapped[IndicatorObservation] = relationship(back_populates="revisions")


class EventAnalysisRow(Base):
    """M3.3: önbellekli olay analizi. Anahtar: (event_id, input_hash); hash olay/kaynak içeriğini + sağlayıcı/model/sürümleri
    kapsar → kaynaklar veya sürüm değişirse YENİ satır oluşur, eski analiz geçmiş olarak korunur. Aynı girdi için model
    yeniden çağrılmaz."""
    __tablename__ = "event_analyses"
    __table_args__ = (UniqueConstraint("event_id", "input_hash", name="uq_event_analysis_input"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    input_hash: Mapped[str] = mapped_column(String(64))
    provider: Mapped[str] = mapped_column(String(40))
    model: Mapped[str] = mapped_column(String(80))
    prompt_version: Mapped[str] = mapped_column(String(40))
    schema_version: Mapped[str] = mapped_column(String(10))
    is_demo: Mapped[bool] = mapped_column(default=True)
    support_level: Mapped[str] = mapped_column(String(20))
    source_ids: Mapped[list] = mapped_column(JSON, default=list)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)  # {sources, content, support_reason, dropped_statements, excluded_sources}
    created_at: Mapped[datetime] = mapped_column(DateTime)


class CongressIndexFile(Base):
    """M5.2: conditional-request state of an official disclosure index file (e.g. House `2026FD.zip`)."""
    __tablename__ = "congress_index_files"
    __table_args__ = (UniqueConstraint("chamber", "index_file", name="uq_congress_index_file"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    chamber: Mapped[str] = mapped_column(String(10))
    index_file: Mapped[str] = mapped_column(String(40))
    etag: Mapped[str | None] = mapped_column(String(200))
    last_modified: Mapped[str | None] = mapped_column(String(64))  # raw HTTP header value
    content_sha256: Mapped[str] = mapped_column(String(64))
    fetched_at: Mapped[datetime] = mapped_column(DateTime)


class CongressFiling(Base):
    """M5.2: one official disclosure document (one `<Member>` row of the House index). Raw index fields are kept
    as-is; names are never merged or guessed. Not a portfolio, not a signal: filings are delayed and may be incomplete."""
    __tablename__ = "congress_filings"
    __table_args__ = (UniqueConstraint("chamber", "source_doc_id", name="uq_congress_filing_doc"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    chamber: Mapped[str] = mapped_column(String(10))  # house | senate
    source_doc_id: Mapped[str] = mapped_column(String(20))  # text: leading digit is meaningful
    filing_type_code: Mapped[str] = mapped_column(String(5))  # raw index code (P, C, X, ...)
    filing_type: Mapped[str] = mapped_column(String(20))  # only P -> ptr is verified
    member_prefix_raw: Mapped[str | None] = mapped_column(String(20))
    member_first_name: Mapped[str | None] = mapped_column(String(120))
    member_last_name: Mapped[str | None] = mapped_column(String(120))
    member_suffix: Mapped[str | None] = mapped_column(String(20))
    state_district: Mapped[str | None] = mapped_column(String(10))
    filing_year: Mapped[int] = mapped_column()
    filed_date: Mapped[date | None] = mapped_column(Date)  # index FilingDate; may be empty
    index_file: Mapped[str] = mapped_column(String(40))
    index_last_modified: Mapped[str | None] = mapped_column(String(64))
    document_url: Mapped[str] = mapped_column(String(300))
    document_format: Mapped[str] = mapped_column(String(20), default="unknown")  # electronic_pdf | scanned_pdf | unknown
    document_format_basis: Mapped[str | None] = mapped_column(String(30))  # text_layer | docid_prefix_hint | None
    parse_status: Mapped[str] = mapped_column(String(30), default="not_parsed")
    parse_notes: Mapped[str | None] = mapped_column(String(500))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime)  # last time index data for this row was written
    # M5.3: PDF processing state. The PDF itself is never stored; only its hash.
    content_sha256: Mapped[str | None] = mapped_column(String(64))
    parser_version: Mapped[str | None] = mapped_column(String(20))
    parsed_at: Mapped[datetime | None] = mapped_column(DateTime)
    # M5.4: consecutive failed PDF downloads; at the threshold parse_status becomes "failing" (not retried).
    download_attempts: Mapped[int] = mapped_column(default=0)


class CongressTrade(Base):
    """M5.2 schema, filled by M5.3 from electronic PTR PDFs only (never for scanned PDFs). Amount range is kept
    verbatim; no midpoint. Transaction and notification dates are separate and never derived from each other."""
    __tablename__ = "congress_trades"
    __table_args__ = (UniqueConstraint("filing_id", "row_index", name="uq_congress_trade_row"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    filing_id: Mapped[int] = mapped_column(ForeignKey("congress_filings.id"), index=True)
    row_index: Mapped[int] = mapped_column()
    owner_code_raw: Mapped[str | None] = mapped_column(String(10))
    owner: Mapped[str] = mapped_column(String(20), default="unknown")
    owner_inferred: Mapped[bool] = mapped_column(default=False)
    asset_name_raw: Mapped[str] = mapped_column(String(500))
    ticker: Mapped[str | None] = mapped_column(String(20))
    ticker_source: Mapped[str | None] = mapped_column(String(10))
    asset_type_code: Mapped[str | None] = mapped_column(String(10))
    transaction_type_raw: Mapped[str] = mapped_column(String(40))
    transaction_type: Mapped[str] = mapped_column(String(20))
    transaction_date: Mapped[date | None] = mapped_column(Date)
    notified_date: Mapped[date | None] = mapped_column(Date)
    amount_range_label: Mapped[str] = mapped_column(String(60))
    amount_min: Mapped[int | None] = mapped_column()
    amount_max: Mapped[int | None] = mapped_column()
    cap_gains_over_200_raw: Mapped[str | None] = mapped_column(String(20))
    subholding_of_raw: Mapped[str | None] = mapped_column(String(300))
    location_raw: Mapped[str | None] = mapped_column(String(60))
    description_raw: Mapped[str | None] = mapped_column(String(500))
    extraction_confidence: Mapped[str] = mapped_column(String(10))


class HumanLabel(Base):
    """M10.26: kullanıcının (insan değerlendirici) bir AI analiz öğesine verdiği etiket — bağımsız altın küme.

    Öğe kimliği (analysis_id, layer, item_index); `item_text` etiketlendiği andaki metnin kopyasıdır (analizler değişmez,
    ama yanlış öğeye etiket yazılmasın diye POST'ta karşılaştırılır). Soru: "Kaynak bu ifadeyi destekliyor mu?"
    """
    __tablename__ = "human_labels"
    __table_args__ = (UniqueConstraint("analysis_id", "layer", "item_index", name="uq_human_label_item"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("event_analyses.id"), index=True)
    layer: Mapped[str] = mapped_column(String(20))  # interpretation | watch_item | prediction | guard_removed
    item_index: Mapped[int] = mapped_column()
    item_text: Mapped[str] = mapped_column(String(1200))
    label: Mapped[str] = mapped_column(String(20))  # supported | unsupported | bad_language | undecided
    note: Mapped[str | None] = mapped_column(String(400), nullable=True)
    labeled_at: Mapped[datetime] = mapped_column(DateTime)


class PredictionOutcome(Base):
    """M10.30: bir AI tahmininin (analiz içindeki `prediction.items[i]`) sonradan fiyatla karşılaştırılması.

    Başlangıç fiyatı: tahmin GÜNÜNDEN ÖNCEKİ son işlem gününün kapanışı (tahmin anında bilinen fiyat). Bitiş: tahmin günü +
    ufuk (7/30/90 takvim günü) tarihinde veya öncesindeki son kapanış. Kıyas: aynı dönemde SPY. Fiyatlar Alpaca Market Data
    (IEX akışı, düzeltilmiş) — yalnız bu yerel veritabanında; Git'e ve harici YZ'ye girmez. Çözülen kayıt yeniden hesaplanmaz.
    """
    __tablename__ = "prediction_outcomes"
    __table_args__ = (UniqueConstraint("analysis_id", "item_index", name="uq_prediction_outcome_item"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("event_analyses.id"), index=True)
    item_index: Mapped[int] = mapped_column()
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    entity: Mapped[str] = mapped_column(String(100))  # modelin yazdığı varlık adı (olduğu gibi)
    ticker: Mapped[str | None] = mapped_column(String(10), nullable=True)  # izleme listesinden; yoksa izlenemez
    direction: Mapped[str] = mapped_column(String(4))  # up | down
    horizon: Mapped[str] = mapped_column(String(10))  # 1 hafta | 1 ay | 3 ay
    predicted_at: Mapped[datetime] = mapped_column(DateTime)  # analizin oluşturulma zamanı (UTC)
    due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20))  # pending | resolved | untrackable | no_data
    reason: Mapped[str] = mapped_column(String(300), default="")
    baseline_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    baseline_close: Mapped[float | None] = mapped_column(Float, nullable=True)
    benchmark_baseline_close: Mapped[float | None] = mapped_column(Float, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_close: Mapped[float | None] = mapped_column(Float, nullable=True)
    benchmark_end_close: Mapped[float | None] = mapped_column(Float, nullable=True)
    return_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    benchmark_return_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    hit: Mapped[bool | None] = mapped_column(nullable=True)  # yön tuttu mu (ham getiri)
    excess_hit: Mapped[bool | None] = mapped_column(nullable=True)  # yön SPY'ye göre tuttu mu
    price_source: Mapped[str] = mapped_column(String(60), default="")
    checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class DailyClose(Base):
    """M10.31: günlük kapanış fiyatı önbelleği (Alpaca Market Data, IEX akışı, düzeltilmiş). Yalnız bu yerel veritabanında;
    Git'e ve harici YZ'ye girmez. Kongre işlemlerinden sonraki fiyat hareketini hesaplamak için kullanılır."""
    __tablename__ = "daily_closes"
    __table_args__ = (UniqueConstraint("ticker", "day", name="uq_daily_close"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    day: Mapped[date] = mapped_column(Date)
    close: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(60))
    fetched_at: Mapped[datetime] = mapped_column(DateTime)
