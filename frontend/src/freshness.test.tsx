import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { LAST_INGESTED_LABEL, fmtDate, fmtLastIngested } from './labels'
import type { EventDetail, EventSummary, WeeklyReport } from './types'

// M4: "Kaynağın son alınma zamanı" — yayın tarihi ve olay tarihinden AYRI; değer yoksa boş (—), tahmini tarih üretilmez.
const summary = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'NVIDIA unveils new RTX chip', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-10-09T09:00:00', published_at: '2026-10-10T08:00:00', source_last_ingested_at: '2026-10-12T15:00:00',
  companies: ['NVIDIA Corp.'], sectors: [], countries: [], importance_score: 35, verification_status: 'single_source',
  source_count: 2, is_demo: false, kind: 'event', topic: 'product_tech', topic_label: 'Ürün ve teknoloji', ...over,
})

const detail = (over: Partial<EventDetail> = {}): EventDetail => ({
  ...summary(), why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe', related_suggestions: [],
  sources: [{ id: 1, url: 'https://news.example/a', publisher: 'Yahoo', published_at: '2026-10-10T08:00:00', ingested_at: '2026-10-11T10:00:00',
    source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: false },
  { id: 2, url: 'https://news.example/b', publisher: 'AP', published_at: '2026-10-10T09:00:00', ingested_at: '2026-10-12T15:00:00',
    source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: false }],
  ...over,
})

function mockFetch(routes: Record<string, unknown>) {
  return vi.fn().mockImplementation(async (url: string) => {
    const key = Object.keys(routes).find((k) => url.startsWith(k))
    return { ok: true, json: async () => (key ? routes[key] : []) }
  })
}

const report = (events: EventSummary[]): WeeklyReport => ({
  is_demo: false, generated_at: '2026-10-13T00:00:00', executive_summary: 'Özet', available_companies: [], filters_applied: false, events,
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('kaynağın son alınma zamanı (M4)', () => {
  it('etiket açıkça "Kaynağın son alınma zamanı"; biçimleyici boş değerde tahmin üretmez', () => {
    expect(LAST_INGESTED_LABEL).toBe('Kaynağın son alınma zamanı')
    expect(fmtLastIngested(null)).toBe('—')
    expect(fmtLastIngested(undefined)).toBe('—')
    expect(fmtLastIngested('2026-10-12T15:00:00')).toBe(fmtDate('2026-10-12T15:00:00'))
  })

  it('listede alınma zamanı yayın ve olay tarihinden ayrı gösterilir, onların yerine geçmez', async () => {
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([summary()]), '/api/sources/status': [] }))
    render(<App />)
    const el = await screen.findByTestId('last-ingested')
    expect(el.textContent).toBe(`${LAST_INGESTED_LABEL}: ${fmtDate('2026-10-12T15:00:00')}`)
    expect(el.textContent).not.toContain(fmtDate('2026-10-10T08:00:00')) // yayın tarihi
    expect(el.textContent).not.toContain(fmtDate('2026-10-09T09:00:00')) // olay tarihi
    // mevcut yayın ve olay tarihi satırı değişmedi
    expect(document.body.textContent).toContain(`Yayın: ${fmtDate('2026-10-10T08:00:00')}`)
  })

  it('listede alınma zamanı yoksa alan boş (—) kalır; yayın tarihi alınma zamanı yerine konmaz', async () => {
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([summary({ source_last_ingested_at: null })]), '/api/sources/status': [] }))
    render(<App />)
    const el = await screen.findByTestId('last-ingested')
    expect(el.textContent).toBe(`${LAST_INGESTED_LABEL}: —`)
    expect(el.textContent).not.toContain('2026')
  })

  it('eski API yanıtında alan hiç yoksa da (geriye dönük) boş gösterilir', async () => {
    const old = summary()
    delete (old as Partial<EventSummary>).source_last_ingested_at
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([old]), '/api/sources/status': [] }))
    render(<App />)
    expect((await screen.findByTestId('last-ingested')).textContent).toBe(`${LAST_INGESTED_LABEL}: —`)
  })

  it('ayrıntıda olay düzeyi alınma zamanı gösterilir; kaynak satırlarındaki "Sisteme alınma" korunur', async () => {
    window.location.hash = '#/event/1'
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': detail(), '/api/sources/status': [] }))
    render(<App />)
    const el = await screen.findByTestId('last-ingested')
    expect(el.textContent).toBe(`${LAST_INGESTED_LABEL}: ${fmtDate('2026-10-12T15:00:00')}`)
    expect(document.querySelector('.sources')!.textContent).toMatch(/Sisteme alınma/)
    expect(document.body.textContent).toContain(`İlk yayın: ${fmtDate('2026-10-10T08:00:00')}`)
  })

  it('ayrıntıda alınma zamanı yoksa alan boş (—) kalır', async () => {
    window.location.hash = '#/event/1'
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': detail({ source_last_ingested_at: null }), '/api/sources/status': [] }))
    render(<App />)
    expect((await screen.findByTestId('last-ingested')).textContent).toBe(`${LAST_INGESTED_LABEL}: —`)
  })
})
