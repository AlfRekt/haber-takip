import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { EVENT_DATE_MISSING_HINT, eventDateMissing } from './labels'
import type { EventDetail } from './types'

// M10.9: news sources give no separate event date. All data below is fictional DEMO fixture data.
const detail = (basis: EventDetail['event_date_basis'], kind = 'event'): EventDetail => ({
  id: 9, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: '', kind,
  event_date: '2026-11-20T10:00:00', event_date_precision: 'datetime', event_date_basis: basis, published_at: '2026-11-20T10:00:00',
  companies: [], sectors: [], countries: [], importance_score: 30, verification_status: 'single_source', source_count: 1, is_demo: true,
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe', sources: [],
})

function setup(d: EventDetail) {
  window.location.hash = '#/event/9'
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) => {
    if (url === '/api/events/9') return { ok: true, status: 200, json: async () => d }
    if (url.startsWith('/api/events/9/analysis')) return { ok: false, status: 404, json: async () => ({ detail: 'yok' }) }
    return { ok: true, status: 200, json: async () => [] }
  }))
  render(<App />)
}

afterEach(() => {
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Olay tarihi dayanağı (M10.9)', () => {
  it('yalnız olay kayıtlarında ve yayın/ilk görülme dayanağında "kaynakta yok"', () => {
    expect(eventDateMissing('publication')).toBe(true)
    expect(eventDateMissing('first_seen', 'event')).toBe(true)
    expect(eventDateMissing('event')).toBe(false)
    expect(eventDateMissing('publication', 'document')).toBe(false)
    expect(eventDateMissing(undefined)).toBe(false) // eski API yanıtı: tarih gösterilmeye devam eder
  })

  it('haber olayında yayın zamanı olay tarihi gibi gösterilmez', async () => {
    setup(detail('publication'))
    const el = await screen.findByTestId('event-date')
    expect(el).toHaveTextContent('Olay tarihi: kaynakta yok')
    expect(el.querySelector('[title]')).toHaveAttribute('title', EVENT_DATE_MISSING_HINT)
  })

  it('kaynak ayrı olay tarihi verdiyse tarih gösterilir', async () => {
    setup(detail('event'))
    const el = await screen.findByTestId('event-date')
    expect(el).toHaveTextContent('Olay tarihi:')
    expect(el).not.toHaveTextContent('kaynakta yok')
  })
})
