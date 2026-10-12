import type { EventDetail, WeeklyReport } from './types'

export interface Filters {
  dateFrom: string
  dateTo: string
  company: string
  level: string
  category: string
}

export const EMPTY_FILTERS: Filters = { dateFrom: '', dateTo: '', company: '', level: '', category: '' }

export function filtersToQuery(f: Filters): string {
  const p = new URLSearchParams()
  if (f.dateFrom) p.set('date_from', f.dateFrom)
  if (f.dateTo) p.set('date_to', f.dateTo)
  if (f.company) p.set('company', f.company)
  if (f.level) p.set('level', f.level)
  if (f.category) p.set('category', f.category)
  return p.toString()
}

export function validateFilters(f: Filters): string | null {
  if (f.dateFrom && f.dateTo && f.dateFrom > f.dateTo) {
    return 'Başlangıç tarihi bitiş tarihinden sonra olamaz.'
  }
  return null
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(path)
  if (!res.ok) {
    let detail = ''
    try {
      const body = await res.json()
      if (typeof body?.detail === 'string') detail = body.detail
    } catch {
      /* gövde JSON değil */
    }
    throw new Error(detail || `API hatası ${res.status}`)
  }
  return res.json() as Promise<T>
}

export const fetchWeeklyReport = (query = '') =>
  get<WeeklyReport>(`/api/report/weekly${query ? `?${query}` : ''}`)
export const fetchEvent = (id: number) => get<EventDetail>(`/api/events/${id}`)
