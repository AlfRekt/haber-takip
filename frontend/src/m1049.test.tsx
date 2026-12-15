import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { ContinuingEvent, EventSummary, WeeklyReport } from './types'

const ev = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'Bu haftanın olayı', summary: 'Özet', category: 'macro', event_type: 'x',
  event_date: '2026-03-14T00:00:00', published_at: '2026-03-14T00:00:00', companies: [], sectors: [], countries: [],
  importance_score: 30, verification_status: 'single_source', source_count: 1, is_demo: false, ...over,
})

const carry: ContinuingEvent = {
  ...ev({ id: 826, title: 'Önceki haftanın olayı', event_date: '2026-03-08T17:45:33', event_date_precision: 'datetime', importance_score: 58 }),
  sources_in_period: 9, last_source_published_at: '2026-03-13T02:21:00',
}

const report = (over: Partial<WeeklyReport> = {}): WeeklyReport => ({
  is_demo: false, generated_at: '2026-03-15T00:00:00', executive_summary: '1 olay izleniyor.', events: [ev()],
  available_companies: [], filters_applied: false, period_start: '2026-03-09', period_end: '2026-03-15', period_default: true,
  top_events: [{ id: 1, title: 'Bu haftanın olayı', category: 'macro', importance_score: 30, verification_status: 'single_source' }],
  category_counts: { macro: 1 }, verification_counts: { single_source: 1 }, ...over,
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('M10.49 bu dönemde haberi süren önceki olaylar', () => {
  it('ayrı bölümde, olay tarihi ve dönemdeki kaynak sayısıyla gösterir; öne çıkanlara girmez', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => report({ continuing_events: [carry] }) }))
    render(<App />)
    const section = await screen.findByTestId('continuing-events')
    expect(within(section).getByText('Önceki haftanın olayı')).toBeTruthy()
    expect(within(section).getByTestId('continuing-badge').textContent).toBe('Olay tarihi 8 Mar 2026; bu dönemde 9 yeni kaynak')
    expect(within(screen.getByTestId('top-events')).queryByText('Önceki haftanın olayı')).toBeNull()
  })

  it('olay tarihi kaynakta yoksa etiket "İlk yayın" der (olay tarihi gibi sunulmaz)', async () => {
    const noDate: ContinuingEvent = { ...carry, event_date_basis: 'publication' }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => report({ continuing_events: [noDate] }) }))
    render(<App />)
    expect((await screen.findByTestId('continuing-badge')).textContent).toBe('İlk yayın 8 Mar 2026; bu dönemde 9 yeni kaynak')
  })

  it('liste boşsa bölüm görünmez', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => report() }))
    render(<App />)
    await screen.findByTestId('top-events')
    expect(screen.queryByTestId('continuing-events')).toBeNull()
  })
})
