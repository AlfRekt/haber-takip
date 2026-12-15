import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventAnalysis, EventDetail } from './types'

// M10.53: empty interpretation / prediction sections explain themselves. All data below is fictional DEMO fixture data.
const detail: EventDetail = {
  id: 7, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: 'us_china_tension',
  event_date: '2026-11-20T10:00:00', published_at: '2026-11-20T10:00:00', companies: ['Örnek Corp.'], sectors: [], countries: [],
  importance_score: 50, verification_status: 'single_source', source_count: 1, is_demo: true, kind: 'event',
  why_it_matters: '', market_impact: 'Etki belirsiz.', score_factors: [], verification_reason: 'gerekçe',
  sources: [{ id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', published_at: '2026-11-20T10:00:00',
    ingested_at: '2026-11-20T11:00:00', source_type: 'news', wire_origin: null, claim: null, contradicts: false, is_demo: true }],
}

type Unknowns = EventAnalysis['content']['unknowns']
const analysis = (unknowns: Unknowns): EventAnalysis => ({
  meta: { analysis_id: 1, event_id: 7, provider: 'mock', model: 'mock-template-1', is_demo: true, schema_version: '4', prompt_version: 'mock-1',
    input_hash: 'abcdef0123456789', source_ids: [1], support_level: 'limited', support_reason: 'Tek kaynak.',
    created_at: '2026-11-21T10:00:00', cached: true, stale: false, dropped_statements: 0, excluded_sources: [] },
  sources: [{ ref: 'S1', source_id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', source_type: 'news', title: 'DEMO başlık', published_at: '2026-11-20T10:00:00' }],
  content: {
    facts: [], source_claims: [], interpretations: [], counterarguments: [], unknowns, watch_items: [],
    prediction: { items: [], unknown: 'Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi' },
  },
  disclaimer: 'Yatırım tavsiyesi değildir.',
})

const guard = (layer: string, reason: string) => ({ question: `X: «metin»`, reason, origin: 'guard', layer })

function setup(a: EventAnalysis) {
  window.location.hash = '#/event/7'
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) => {
    if (url.startsWith('/api/events/7/analysis')) return { ok: true, status: 200, json: async () => a }
    if (url === '/api/events/7') return { ok: true, status: 200, json: async () => detail }
    return { ok: true, status: 200, json: async () => [] }
  }))
  render(<App />)
}

afterEach(() => {
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Boş bölüm durum mesajı (M10.53)', () => {
  it('korumalar çıkardıysa sayı ve tekilleştirilmiş nedenler', async () => {
    setup(analysis([
      guard('interpretations', 'Dil denetimi: olası olarak.'), guard('interpretations', 'Dil denetimi: olası olarak.'),
      guard('prediction', 'kaynakta olmayan özel isim (Reserve)'), guard('watch_items', 'izleme nedeni'),
    ]))
    const interp = await screen.findByTestId('interp-empty-status')
    expect(interp).toHaveTextContent('Model 2 yorum üretti; korumalar hepsini çıkardı')
    expect(within(interp).getAllByRole('listitem')).toHaveLength(1)
    const pred = screen.getByTestId('prediction-empty-status')
    expect(pred).toHaveTextContent('Model 1 tahmin üretti; korumalar bunu çıkardı')
    expect(pred).toHaveTextContent('Reserve')
    expect(pred).not.toHaveTextContent('izleme nedeni')
    expect(screen.getByTestId('prediction-unknown')).toBeInTheDocument()
  })

  it('kayıt yoksa modelin üretmediği ve nedenin kaydedilmediği söylenir', async () => {
    setup(analysis([{ question: 'Yapay zekâ yorumu var mı?', reason: 'özet', origin: 'guard' }]))
    expect(await screen.findByTestId('interp-empty-status')).toHaveTextContent('yorum üretmemiş görünüyor')
    expect(screen.getByTestId('interp-empty-status')).toHaveTextContent('nedeni kaydedilmemiş')
    expect(screen.getByTestId('prediction-empty-status')).toHaveAttribute('data-removed', '0')
  })
})
