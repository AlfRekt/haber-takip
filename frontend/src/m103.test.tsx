import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventAnalysis, EventDetail } from './types'

// M10.3: short publisher excerpt given to the local model. All data below is fictional DEMO fixture data.
const detail: EventDetail = {
  id: 8, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-11-20T10:00:00', published_at: '2026-11-20T10:00:00', companies: ['Örnek Corp.'], sectors: [], countries: [],
  importance_score: 50, verification_status: 'single_source', source_count: 1, is_demo: true, kind: 'event',
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  sources: [{ id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', published_at: '2026-11-20T10:00:00',
    ingested_at: '2026-11-20T11:00:00', source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: true }],
}

const analysis = (excerpt: string | null, excerpt_available: boolean): EventAnalysis => ({
  meta: { analysis_id: 1, event_id: 8, provider: 'ollama', model: 'qwen3:8b', is_demo: false, schema_version: '4', prompt_version: 'ollama-11/ctx4096',
    input_hash: 'abcdef0123456789', source_ids: [1], support_level: 'limited', support_reason: 'Tek kaynak.',
    created_at: '2026-11-21T10:00:00', cached: true, stale: false, dropped_statements: 0, excluded_sources: [], body_available: false, excerpt_available },
  sources: [{ ref: 'S1', source_id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', source_type: 'news_aggregated',
    title: 'DEMO başlık', published_at: '2026-11-20T10:00:00', excerpt }],
  content: { facts: [], source_claims: [], interpretations: [], counterarguments: [], unknowns: [], watch_items: [], prediction: { items: [], unknown: 'yok' } },
  disclaimer: 'Yatırım tavsiyesi değildir.',
})

function setup(a: EventAnalysis) {
  window.location.hash = '#/event/8'
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) => {
    if (url.startsWith('/api/events/8/analysis')) return { ok: true, status: 200, json: async () => a }
    if (url === '/api/events/8') return { ok: true, status: 200, json: async () => detail }
    return { ok: true, status: 200, json: async () => [] }
  }))
  render(<App />)
}

afterEach(() => {
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Yayıncı özeti (M10.3)', () => {
  it('özet varsa kaynak altında gösterilir ve uyarı bandı özeti anar', async () => {
    setup(analysis('DEMO yayıncı özeti: kısa metin.', true))
    expect(await screen.findByTestId('source-excerpt')).toHaveTextContent('Yayıncı özeti (kısaltılmış, modele verildi): DEMO yayıncı özeti: kısa metin.')
    const banner = screen.getByTestId('analysis-title-only')
    expect(banner).toHaveTextContent('yayıncının kısa özetine (en çok 280 karakter)')
    expect(banner).toHaveTextContent('Özet tam metin değildir')
  })

  it('özet yoksa eski başlık-yalnız bandı kalır, özet satırı çıkmaz', async () => {
    setup(analysis(null, false))
    const banner = await screen.findByTestId('analysis-title-only')
    expect(banner).toHaveTextContent('yalnızca kaynak başlıklarına ve üst verisine dayanır')
    expect(screen.queryByTestId('source-excerpt')).toBeNull()
  })
})

describe('Yapay zekâ bandı (M10.6b)', () => {
  it('özet modele verildiyse yerel model bandı bunu söyler', async () => {
    setup(analysis('DEMO özet.', true))
    expect(await screen.findByTestId('analysis-real-banner')).toHaveTextContent('bazı kaynaklarda yayıncının kısa özeti modele verildi')
  })

  it('özet yoksa "yalnızca başlık, yayıncı, tür ve tarih" metni', async () => {
    setup(analysis(null, false))
    expect(await screen.findByTestId('analysis-real-banner')).toHaveTextContent('yalnızca başlık, yayıncı, tür ve tarih modele verildi')
  })
})
