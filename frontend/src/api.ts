import type { CongressReviewPage, CongressTopMembers, CongressTradePage, EventCongressTradePage, EventAnalysis, EventDetail, MergeDecision, MergeReviewItem, HumanLabelOut, HumanLabelValue, HumanReviewItem, PredictionTracking, ProviderInfo, RecentRevision, SourceStatus, WeeklyReport } from './types'

export interface Filters {
  dateFrom: string
  dateTo: string
  company: string
  level: string
  category: string
  data: '' | 'live' | 'demo' | 'all' // '' = varsayılan: canlı veri varsa yalnız canlı (sunucu karar verir)
  kind: '' | 'document' | 'indicator' | 'all' // '' = varsayılan: yalnızca olaylar
  allDates: boolean // tarih yoksa: false = son 7 gün (sunucu varsayılanı), true = tüm tarihler
}

export const EMPTY_FILTERS: Filters = { dateFrom: '', dateTo: '', company: '', level: '', category: '', data: '', kind: '', allDates: false }

const DEMO_PARAM = { live: 'false', demo: 'true', all: 'all' } as const

export function filtersToQuery(f: Filters): string {
  const p = new URLSearchParams()
  if (f.dateFrom) p.set('date_from', f.dateFrom)
  if (f.dateTo) p.set('date_to', f.dateTo)
  if (f.allDates && !f.dateFrom && !f.dateTo) p.set('period', 'all')
  if (f.company) p.set('company', f.company)
  if (f.level) p.set('level', f.level)
  if (f.category) p.set('category', f.category)
  if (f.data) p.set('demo', DEMO_PARAM[f.data])
  if (f.kind) p.set('kind', f.kind)
  return p.toString()
}

export function validateFilters(f: Filters): string | null {
  if (f.dateFrom && f.dateTo && f.dateFrom > f.dateTo) {
    return 'Başlangıç tarihi bitiş tarihinden sonra olamaz.'
  }
  return null
}

// "Failed to fetch" means the backend could not be reached (not running / restarted). Say that plainly; nothing was written.
export const UNREACHABLE = 'Sunucuya ulaşılamadı (arka uç çalışmıyor olabilir). Hiçbir şey değişmedi; sunucu açıkken yeniden deneyin.'
async function call(path: string, init?: RequestInit): Promise<Response> {
  try {
    return await (init ? fetch(path, init) : fetch(path))
  } catch {
    throw new Error(UNREACHABLE)
  }
}

// Through the Vite dev proxy a stopped backend answers 502/503/504 instead of a network error.
function statusMessage(status: number): string {
  return [502, 503, 504].includes(status) ? UNREACHABLE : `API hatası ${status}`
}

async function get<T>(path: string): Promise<T> {
  const res = await call(path)
  if (!res.ok) {
    let detail = ''
    try {
      const body = await res.json()
      if (typeof body?.detail === 'string') detail = body.detail
    } catch {
      /* gövde JSON değil */
    }
    throw new Error(detail || statusMessage(res.status))
  }
  return res.json() as Promise<T>
}

export const fetchWeeklyReport = (query = '') =>
  get<WeeklyReport>(`/api/report/weekly${query ? `?${query}` : ''}`)
export const fetchSources = () => get<SourceStatus[]>('/api/sources/status')
export const fetchRecentRevisions = (days: number) => get<RecentRevision[]>(`/api/indicators/revisions?days=${days}`)
export const fetchEvent = (id: number) => get<EventDetail>(`/api/events/${id}`)
// M10.30: salt okunur; fiyatları komut satırı aracı yazar
export const fetchPredictionTracking = () => get<PredictionTracking>(`/api/predictions/outcomes`)

async function errorDetail(res: Response): Promise<string> {
  try {
    const body = await res.json()
    if (typeof body?.detail === 'string') return body.detail
  } catch {
    /* gövde JSON değil */
  }
  return statusMessage(res.status)
}

// Beklenmeyen yanıt biçimi arayüzü çökertmesin: şema temel alanları yoksa hata.
function asAnalysis(body: unknown): EventAnalysis {
  const b = body as Partial<EventAnalysis> | null
  if (!b || !b.meta || !b.content || !Array.isArray(b.sources)) throw new Error('Analiz yanıtı beklenen biçimde değil.')
  return b as EventAnalysis
}

// M10.10: birleştirme incelemesi. Liste hiçbir şey yazmaz; karar yalnız kullanıcı düğmeye basınca gönderilir.
export const fetchMergeReview = () => get<MergeReviewItem[]>('/api/grouping/review')

export async function decideMerge(id: number, decision: 'merge' | 'reject' | 'reopen'): Promise<MergeDecision> {
  const res = await call(`/api/grouping/suggestions/${id}/${decision}`, { method: 'POST' })
  if (!res.ok) throw new Error(await errorDetail(res))
  return res.json() as Promise<MergeDecision>
}

// M10.11: rejected (undoable) suggestions, and batch reject of EXPLICITLY selected ids only (all or nothing on the server).
export const fetchRejectedMerges = () => get<MergeReviewItem[]>('/api/grouping/rejected')

export async function rejectMerges(ids: number[]): Promise<MergeDecision[]> {
  const res = await call('/api/grouping/suggestions/reject-batch', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ids }),
  })
  if (!res.ok) throw new Error(await errorDetail(res))
  return res.json() as Promise<MergeDecision[]>
}

// Kayıtlı analiz; yoksa null (404). Sağlayıcı ÇAĞRILMAZ.
export async function fetchAnalysis(id: number, provider: string): Promise<EventAnalysis | null> {
  const res = await call(`/api/events/${id}/analysis?provider=${encodeURIComponent(provider)}`)
  if (res.status === 404) return null
  if (!res.ok) throw new Error(await errorDetail(res))
  return asAnalysis(await res.json())
}

// Kullanıcı eylemiyle üretir (aynı girdi için önbellekten döner). Sayfa açılışında otomatik çağrılmaz.
export async function createAnalysis(id: number, provider: string): Promise<EventAnalysis> {
  const res = await call(`/api/events/${id}/analysis?provider=${encodeURIComponent(provider)}`, { method: 'POST' })
  if (!res.ok) throw new Error(await errorDetail(res))
  return asAnalysis(await res.json())
}

// Kullanılabilir analiz sağlayıcıları (mock/DEMO ve yerel model). Analiz ÜRETMEZ.
export async function fetchProviders(): Promise<ProviderInfo[]> {
  const res = await call('/api/analysis/providers')
  if (!res.ok) throw new Error(await errorDetail(res))
  const body = await res.json()
  return Array.isArray(body) ? (body as ProviderInfo[]).filter((p) => p && typeof p.name === 'string') : []
}

// M5.4: Kongre işlemleri (salt okunur).
export interface CongressFilters {
  member: string
  ticker: string
  transactionType: string
  txFrom: string
  txTo: string
  filedFrom: string
  filedTo: string
}

export const EMPTY_CONGRESS_FILTERS: CongressFilters = { member: '', ticker: '', transactionType: '', txFrom: '', txTo: '', filedFrom: '', filedTo: '' }

export function congressQuery(f: CongressFilters, offset: number, limit: number): string {
  const p = new URLSearchParams()
  if (f.member.trim()) p.set('member', f.member.trim())
  if (f.ticker.trim()) p.set('ticker', f.ticker.trim())
  if (f.transactionType) p.set('transaction_type', f.transactionType)
  if (f.txFrom) p.set('tx_from', f.txFrom)
  if (f.txTo) p.set('tx_to', f.txTo)
  if (f.filedFrom) p.set('filed_from', f.filedFrom)
  if (f.filedTo) p.set('filed_to', f.filedTo)
  p.set('limit', String(limit))
  p.set('offset', String(offset))
  return p.toString()
}

export function validateCongressFilters(f: CongressFilters): string | null {
  if (f.txFrom && f.txTo && f.txFrom > f.txTo) return 'İşlem tarihi: başlangıç bitişten sonra olamaz.'
  if (f.filedFrom && f.filedTo && f.filedFrom > f.filedTo) return 'Bildirim tarihi: başlangıç bitişten sonra olamaz.'
  if (f.ticker.trim() && !/^[A-Za-z0-9.$-]+$/.test(f.ticker.trim())) return 'Sembol yalnızca harf, rakam, nokta, $ ve - içerebilir.'
  return null
}

export const fetchCongressTrades = (query: string) => get<CongressTradePage>(`/api/congress/trades?${query}`)
export const fetchCongressReview = (offset = 0, limit = 50) =>
  get<CongressReviewPage>(`/api/congress/review?limit=${limit}&offset=${offset}`)
// M10.31: işlem sonrası fiyat hareketine göre ilk üyeler (salt okunur; fiyatları komut satırı aracı yazar)
export const fetchCongressTopMembers = () => get<CongressTopMembers>('/api/congress/top-members')
export const fetchEventCongressTrades = (eventId: number, offset: number, limit: number) =>
  get<EventCongressTradePage>(`/api/congress/events/${eventId}/trades?limit=${limit}&offset=${offset}`)

// M10.26: insan değerlendirmesi. Listeleme hiçbir şey yazmaz; etiket yalnız kullanıcının tıklamasıyla yazılır.
export const fetchHumanReviewItems = () => get<HumanReviewItem[]>('/api/review/items')

export async function saveHumanLabel(item: HumanReviewItem, label: HumanLabelValue, note: string): Promise<HumanLabelOut> {
  const res = await call('/api/review/labels', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ analysis_id: item.analysis_id, layer: item.layer, index: item.index, text: item.text, label, note }),
  })
  if (!res.ok) throw new Error(await errorDetail(res))
  return res.json() as Promise<HumanLabelOut>
}
