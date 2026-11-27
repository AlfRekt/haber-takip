import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventDetail, EventSummary, WeeklyReport } from './types'

const summary = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'NVIDIA unveils new RTX chip', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: ['NVIDIA Corp.'], sectors: [],
  countries: [], importance_score: 35, verification_status: 'single_source', source_count: 1, is_demo: false, kind: 'event',
  topic: 'product_tech', topic_label: 'Ürün ve teknoloji', ...over,
})

const detail = (over: Partial<EventDetail> = {}): EventDetail => ({
  ...summary(), why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  classification_note: 'content.product_announced: belirli ürün adı',
  related_suggestions: [],
  sources: [{ id: 1, url: 'https://news.example/a', publisher: 'Yahoo', published_at: '2026-10-12T14:30:00', ingested_at: '2026-10-12T15:00:00',
    source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: false, provider: 'finnhub' }],
  ...over,
})

function mockFetch(routes: Record<string, unknown>) {
  return vi.fn().mockImplementation(async (url: string) => {
    const key = Object.keys(routes).find((k) => url.startsWith(k))
    return { ok: true, json: async () => (key ? routes[key] : []) }
  })
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('sınıflandırma ve ilişkili öneriler (M3.2)', () => {
  it('listede olaylarda konu rozeti görünür; belgelerde görünmez', async () => {
    const report: WeeklyReport = {
      is_demo: false, generated_at: '2026-10-13T00:00:00', executive_summary: 'Özet', available_companies: [], filters_applied: false,
      events: [summary({ id: 1, title: 'Olay' }), summary({ id: 2, title: 'Belge', kind: 'document', topic_label: 'Rutin etkinlik ve takvim' })],
    }
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report, '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText('Olay')
    expect(screen.getAllByTestId('topic-badge')).toHaveLength(1)
    expect(screen.getByTestId('topic-badge')).toHaveTextContent('Ürün ve teknoloji')
  })

  it('ayrıntıda sınıflandırma gerekçesi ve toplayıcı kaynak etiketi görünür', async () => {
    window.location.hash = '#/event/1'
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': detail(), '/api/sources/status': [] }))
    render(<App />)
    expect(await screen.findByTestId('classification-note')).toHaveTextContent('content.product_announced')
    expect(screen.getByText('Haber (toplayıcı üzerinden)')).toBeInTheDocument()
    expect(screen.queryByTestId('related-suggestions')).toBeNull()
  })

  it('ilişkili öneriler "birleştirilmedi" uyarısıyla ve bağlantıyla gösterilir', async () => {
    window.location.hash = '#/event/1'
    const d = detail({ related_suggestions: [{ event_id: 7, title: 'NVIDIA şirket duyurusu', source_types: ['company_pr'],
      reasons: ['Farklı kaynak ailesi: otomatik birleştirilmedi'] }] })
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': d, '/api/sources/status': [] }))
    render(<App />)
    const sec = await screen.findByTestId('related-suggestions')
    expect(within(sec).getByText(/birleştirilmedi/, { selector: '.tag' })).toBeInTheDocument()
    expect(within(sec).getByRole('link', { name: 'NVIDIA şirket duyurusu' })).toHaveAttribute('href', '#/event/7')
    expect(within(sec).getByText(/Şirket açıklaması/)).toBeInTheDocument()
  })
})
