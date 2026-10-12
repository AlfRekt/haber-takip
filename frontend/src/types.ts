export type VerificationStatus =
  | 'confirmed_by_primary_source'
  | 'corroborated'
  | 'single_source'
  | 'disputed'
  | 'unverified'

export interface EventSummary {
  id: number
  title: string
  summary: string
  category: string
  event_type: string
  event_date: string
  published_at: string
  companies: string[]
  sectors: string[]
  countries: string[]
  importance_score: number
  verification_status: VerificationStatus
  source_count: number
  is_demo: boolean
}

export interface Source {
  id: number
  url: string
  title?: string | null
  publisher: string
  published_at: string
  ingested_at: string
  source_type: string
  wire_origin: string | null
  claim: string | null
  contradicts: boolean
  is_demo: boolean
}

export interface ScoreFactor {
  key: string
  label: string
  weight: number
  value: number
  points: number
}

export interface EventDetail extends EventSummary {
  why_it_matters: string
  market_impact: string
  score_factors: ScoreFactor[]
  verification_reason: string
  sources: Source[]
}

export interface WeeklyReport {
  is_demo: boolean
  generated_at: string
  executive_summary: string
  events: EventSummary[]
  available_companies?: string[]
  filters_applied?: boolean
}
