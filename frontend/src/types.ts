export type VerificationStatus =
  | 'confirmed_by_primary_source'
  | 'corroborated'
  | 'single_source'
  | 'disputed'
  | 'unverified'

/** M10.18: bir ifadenin YALNIZ atıf yaptığı kaynaklardan hesaplanan durum (okuma anında; eski yanıtlarda yok). */
export interface ClaimVerification {
  status: VerificationStatus
  reason: string
  cited: number
  independent_sources: number
  scope: string
  /** M10.19: atıf yapılan kaynağın saklanan metnine karşı sayı/ad kontrolü */
  text_check?: 'consistent' | 'names_missing' | 'numbers_missing' | 'no_text' | 'not_run'
  missing?: string[]
  text_basis?: string
}

export interface EventSummary {
  id: number
  title: string
  summary: string
  category: string
  event_type: string
  event_date: string
  // 'date': kaynakta yalnızca tarih var (saat gösterme)
  event_date_precision?: 'date' | 'datetime'
  // M10.9: what event_date is based on (publication/first_seen = the source gave no separate event date)
  event_date_basis?: 'event' | 'publication' | 'first_seen' | 'period'
  // null: hiçbir kaynak gerçek yayın zamanı vermiyor
  published_at: string | null
  // M4: bağlı kaynakların en yeni `ingested_at` değeri ("Kaynağın son alınma zamanı"); yayın/olay tarihi DEĞİL; yoksa null (tahmin edilmez)
  source_last_ingested_at?: string | null
  companies: string[]
  sectors: string[]
  countries: string[]
  importance_score: number
  verification_status: VerificationStatus
  source_count: number
  is_demo: boolean
  kind?: 'event' | 'document' | 'indicator' | string
  topic?: string // M3.2: konu kodu (olay türünden türetilir; önem puanı DEĞİLDİR)
  topic_label?: string
  revision_count?: number // gösterge değeri kaç kez revize edildi (ilk alınan hariç)
}

export interface Source {
  id: number
  url: string
  title?: string | null
  publisher: string
  published_at: string | null
  first_seen_at?: string | null
  ingested_at: string
  source_type: string
  wire_origin: string | null
  claim: string | null
  contradicts: boolean
  is_demo: boolean
  provider?: string | null
  published_at_estimated?: boolean
}

export interface ScoreFactor {
  key: string
  label: string
  weight: number
  value: number
  points: number
}

export interface RelatedSuggestion {
  event_id: number
  title: string
  source_types: string[]
  reasons: string[]
}

export interface EventDetail extends EventSummary {
  classification_note?: string | null // sınıflandırma gerekçesi / sınıflandırılmama nedeni
  related_suggestions?: RelatedSuggestion[] // birleştirilmedi; yalnızca öneri
  why_it_matters: string
  market_impact: string
  score_factors: ScoreFactor[]
  verification_reason: string
  verification_scope?: 'document' | 'claim' | string
  has_primary_document?: boolean
  observation?: Observation | null
  sources: Source[]
  redirected_from?: number | null // M7.3: istenen kayıt bu olayla birleştirildi
}

// M10.10: birleştirme incelemesi. `into` korunacak (daha eski) olay, `other` içine taşınacak olay.
export interface ReviewEvent extends EventSummary {
  sources: Source[]
}

export interface MergeReviewItem {
  id: number
  reasons: string[]
  created_at: string
  into: ReviewEvent
  other: ReviewEvent
  merged_verification_status: VerificationStatus
  merged_verification_reason: string
  merged_source_count: number
  // M10.11: recomputed with current titles (information only, never preselects); connected component of linked events
  current_title_similarity?: number
  status?: 'pending' | 'rejected'
  cluster?: number
  cluster_event_ids?: number[]
}

export interface MergeDecision {
  suggestion_id: number
  decision: 'merged' | 'rejected' | 'reopened'
  into_event_id: number | null
  from_event_id: number | null
}

export interface WeeklyReport {
  is_demo: boolean
  generated_at: string
  executive_summary: string
  events: EventSummary[]
  available_companies?: string[]
  filters_applied?: boolean
  // M7.0: kullanılan olay tarihi aralığı (UTC, uçlar dahil); null = sınırsız
  period_start?: string | null
  period_end?: string | null
  period_default?: boolean
  top_events?: ReportHighlight[]
  category_counts?: Record<string, number>
  verification_counts?: Partial<Record<VerificationStatus, number>>
  // M10.49: older events (event date ≤7 days before the period) with a real-published source inside it; not in counts/top_events
  continuing_events?: ContinuingEvent[]
}

export interface ContinuingEvent extends EventSummary {
  sources_in_period: number
  last_source_published_at: string
}

export interface ReportHighlight {
  id: number
  title: string
  category: string
  importance_score: number
  verification_status: VerificationStatus
}

export interface SourceRun {
  status: string
  finished_at: string
  fetched: number
  new_events: number
  attached: number
  duplicates: number
  skipped: number
  message: string
}

// M10.13: one feed of a multi-feed source (official_rss), from its latest collection attempt.
export interface UnitStatus {
  key: string
  status: 'ok' | 'error' | 'empty' | string
  items: number // items read in the latest attempt (not new records)
  message: string
  consecutive_problems: number // latest attempts in a row with error/empty (0 = healthy now)
  last_ok_at: string | null // collection time, not publication time; null = not in recorded history
}

export interface SourceStatus {
  name: string
  display_name: string
  configured: boolean
  config_hint: string | null
  terms_url: string
  min_run_interval_minutes: number
  last_run: SourceRun | null
  // M4.2: zamanlar verinin sisteme son ALINMA zamanıdır (UTC), haber yayım tarihi değildir.
  freshness: 'fresh' | 'stale' | 'never_run' | 'failing' | 'disabled'
  stale_after_hours: number | null
  last_success_at: string | null
  last_error_at: string | null
  last_error_message: string | null
  units?: UnitStatus[] | null
}

export interface Revision {
  seq: number // 0 = ilk alınan değer
  detected_at: string // tespit zamanı; yayın tarihi DEĞİL
  value: string
  units: string | null
  previous_value: string | null
  previous_units: string | null
  change_kind: 'initial' | 'value' | 'unit' | 'value_and_unit' | string
  difference: string | null // türetilmiş (yeni − eski); yalnızca birim aynıysa
  data_quality: string
}

export interface DerivedChange {
  value: string
  units: string
  vs_period: string
  formula: string
}

export interface Observation {
  series_id: string
  period: string
  units: string | null
  current_value: string
  first_value: string
  first_units: string | null
  first_seen_at: string
  last_checked_at: string
  last_changed_at: string | null
  data_quality: 'ok' | 'unit_changed' | string
  last_check_issue: 'unit_missing' | 'invalid_value' | null | string
  revision_count: number
  source_ref: string | null
  revisions: Revision[]
  derived_weekly_change: DerivedChange | null
}

// ---- M3.3 olay analizi ----
export interface AnalysisSourceRef {
  ref: string // "S1"
  source_id: number
  url: string
  publisher: string
  source_type: string
  title: string | null
  published_at: string | null
  contradicts?: boolean // bu kaynak diğer kaynaklarla çelişiyor
  excerpt?: string | null // M10.3: yayıncının kısa özeti (≤280 karakter), yalnız yerel modele verildi
}

export interface AnalysisMeta {
  analysis_id: number | null
  event_id: number
  provider: string
  model: string
  is_demo: boolean
  external?: boolean // true: kaynak üst verisi bu sağlayıcıya (3. taraf) gönderildi
  schema_version: string
  prompt_version: string
  input_hash: string
  source_ids: number[]
  support_level: 'insufficient' | 'limited' | 'adequate'
  support_reason: string
  created_at: string
  cached: boolean
  stale: boolean
  dropped_statements: number
  excluded_sources: string[]
  duration_seconds?: number | null // sağlayıcı çağrısının süresi
  body_available?: boolean // M3.8: haber gövdesi yok; analiz yalnızca başlık + üst veriye dayanır
  excerpt_available?: boolean // M10.3: en az bir kaynağın kısa yayıncı özeti modele verildi
}

export type InterpretationKind = 'why_it_matters' | 'affected' | 'mechanism' | 'scenario_positive' | 'scenario_negative' | 'inference'

export type PredictionDirection = 'up' | 'down'

export interface PredictionItem {
  ticker_or_entity: string
  direction: PredictionDirection
  horizon: string
  rationale: string
  evidence_refs: string[]
  strongest_counter: string
  generic?: boolean
}

export interface EventAnalysis {
  meta: AnalysisMeta
  sources: AnalysisSourceRef[]
  content: {
    facts: { text: string; source_refs: string[]; verification?: ClaimVerification | null }[]
    source_claims: { text: string; attributed_to: string; source_refs: string[]; verified: boolean; verification?: ClaimVerification | null }[]
    interpretations: { kind: InterpretationKind; text: string; basis_refs: string[]; confidence: 'low' | 'medium'; ungrounded_terms?: string[]; evidence?: string; evidence_ref?: string; speculative?: boolean; generic?: boolean }[]
    counterarguments: { text: string; source_refs: string[]; ungrounded_terms?: string[]; basis?: string }[]
    // M10.53: `layer` = section a guard record belongs to (interpretations | prediction | watch_items | …)
    unknowns: { question: string; reason: string; origin?: string; layer?: string }[]
    watch_items: string[]
    // M10.0 (schema 4): AI direction call. Missing/null = cached analysis from an older schema.
    prediction?: { items: PredictionItem[]; unknown: string } | null
  }
  disclaimer: string
}

export interface ProviderInfo {
  name: string
  label: string
  model: string
  is_demo: boolean
  external: boolean
  default: boolean
  available: boolean
  detail: string | null
}

// M5.4: ABD Kongresi bildirimleri (salt okunur). Tutar etiketi belgedeki gibidir; tahmini tutar/puan yoktur.
export interface CongressTrade {
  id: number
  chamber: string
  member_name: string
  state_district: string | null
  asset_name_raw: string
  ticker: string | null
  asset_type_code: string | null
  transaction_type_raw: string
  transaction_type: string
  transaction_date: string | null // işlem tarihi (YYYY-MM-DD)
  notified_date: string | null // üyenin işlemden haberdar olduğu tarih (belge sütunu)
  filed_date: string | null // bildirimin dosyalandığı tarih (indeks)
  amount_range_label: string
  owner_code_raw: string | null
  owner: string
  owner_inferred: boolean
  description_raw: string | null
  subholding_of_raw: string | null // belgedeki "Subholding Of" hesabı, aynen
  source_doc_id: string
  document_url: string
  retrieved_at: string
  parsed_at: string | null
  parse_status: string
  parser_version: string | null
}

export interface CongressTradePage {
  total: number
  limit: number
  offset: number
  items: CongressTrade[]
  notice: string
}

// M5.5: olaya YALNIZCA belgede yazan sembolün tam eşleşmesiyle bağlanan bildirimler. Nedensellik/zamanlama/sinyal değildir.
export interface EventCongressTrade extends CongressTrade {
  match: 'ticker'
  matched_ticker: string
}

export interface EventCongressTradePage {
  event_id: number
  event_tickers: string[]
  ticker_basis: string
  ticker_sources?: { ticker: string; basis: string }[]  // M5.6: stored per-ticker source
  no_ticker_reason: string | null
  total: number
  limit: number
  offset: number
  items: EventCongressTrade[]
  notice: string
}

// M10.34: elle kontrol listesi sayfalı
export interface CongressReviewPage {
  total: number
  limit: number
  offset: number
  items: CongressReviewItem[]
}

export interface CongressReviewItem {
  id: number
  chamber: string
  member_name: string
  state_district: string | null
  source_doc_id: string
  filed_date: string | null
  document_url: string
  document_format: string
  parse_status: string
  parse_notes: string | null
  download_attempts: number
  parsed_at: string | null
  trade_rows: number
}

// M10.25: son günlerde TESPİT edilen gösterge revizyonu (haftalık rapordaki bildirim bandı)
export interface RecentRevision {
  event_id: number | null
  provider: string
  series_id: string
  series_title: string
  period: string
  detected_at: string // tespit zamanı; kaynağın yayın tarihi DEĞİL
  previous_value: string | null
  value: string
  previous_units: string | null
  units: string | null
  change_kind: string
  difference: string | null // türetilmiş (yeni − eski); yalnızca birim aynıysa
  data_quality: string
  is_demo: boolean
}

// M10.26: insan değerlendirmesi (altın küme)
export interface HumanReviewSource {
  ref: string
  title: string | null
  url: string | null
  publisher: string | null
  excerpt?: string | null
}

export type HumanLabelValue = 'supported' | 'unsupported' | 'bad_language' | 'undecided'

export interface HumanReviewItem {
  analysis_id: number
  event_id: number
  event_title: string
  model: string
  prompt_version: string
  created_at: string
  layer: 'interpretation' | 'watch_item' | 'prediction' | 'guard_removed' | string
  index: number
  text: string
  evidence?: string | null
  refs: string[]
  guard_reason?: string | null
  truncated?: boolean // guard_removed: kayıtta yalnız ilk 120 karakter var
  sources: HumanReviewSource[]
  label: HumanLabelValue | null
  note: string | null
}

export interface HumanLabelOut {
  analysis_id: number
  layer: string
  index: number
  label: HumanLabelValue
  note: string | null
  labeled_at: string
}

// M10.30: tahmin takibi (fiyatlar Alpaca IEX düzeltilmiş günlük kapanış; yalnız yerel veritabanında)
export type PredictionStatus = 'pending' | 'resolved' | 'untrackable' | 'no_data'
export interface PredictionOutcome {
  analysis_id: number
  item_index: number
  event_id: number
  event_title: string
  entity: string
  ticker: string | null
  direction: 'up' | 'down' | string
  horizon: string
  predicted_at: string
  due_date: string
  status: PredictionStatus
  reason: string
  baseline_date: string | null
  end_date: string | null
  return_pct: number | null
  benchmark_return_pct: number | null
  hit: boolean | null
  excess_hit: boolean | null
  price_source: string
  checked_at: string | null
}
export interface PredictionTracking {
  items: PredictionOutcome[]
  total: number
  pending: number
  resolved: number
  untrackable: number
  no_data: number
  hits: number
  excess_hits: number
  by_horizon: Record<string, { resolved: number; hits: number; excess_hits: number }>
  benchmark: string
  last_checked_at: string | null
}

// M10.31: işlem sonrası fiyat hareketi (KÂR DEĞİL; tutar kullanılmaz)
export interface CongressMovedTrade extends CongressTrade {
  base_date?: string | null
  end_date?: string | null
  return_pct?: number | null
  benchmark_return_pct?: number | null
  relative_pct?: number | null
  score_pct?: number | null
}
export interface CongressTopMember {
  rank: number
  member_name: string
  chamber: string
  state_district: string | null
  scored_trades: number
  total_trades: number
  avg_score_pct: number
  hit_rate: number
  trades: CongressMovedTrade[]
}
export interface CongressTopMembers {
  members: CongressTopMember[]
  horizon_days: number
  min_trades: number
  benchmark: string
  eligible_members: number
  period_from: string | null
  period_to: string | null
  price_rows: number
  prices_fetched_at: string | null
  notice: string
  method: string
}
