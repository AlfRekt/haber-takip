import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventAnalysis, EventDetail } from './types'

// M10.0b: "Tahmin" section. All data below is fictional DEMO fixture data.
const detail: EventDetail = {
  id: 7, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: 'us_china_tension',
  event_date: '2026-11-20T10:00:00', published_at: '2026-11-20T10:00:00', companies: ['Örnek Corp.'], sectors: [], countries: [],
  importance_score: 50, verification_status: 'single_source', source_count: 1, is_demo: true, kind: 'event',
  why_it_matters: '', market_impact: 'Etki belirsiz.', score_factors: [], verification_reason: 'gerekçe',
  sources: [{ id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', published_at: '2026-11-20T10:00:00',
    ingested_at: '2026-11-20T11:00:00', source_type: 'news', wire_origin: null, claim: null, contradicts: false, is_demo: true }],
}

const analysis = (prediction: EventAnalysis['content']['prediction']): EventAnalysis => ({
  meta: { analysis_id: 1, event_id: 7, provider: 'mock', model: 'mock-template-1', is_demo: true, schema_version: '4', prompt_version: 'mock-1',
    input_hash: 'abcdef0123456789', source_ids: [1], support_level: 'limited', support_reason: 'Tek kaynak.',
    created_at: '2026-11-21T10:00:00', cached: true, stale: false, dropped_statements: 0, excluded_sources: [] },
  sources: [{ ref: 'S1', source_id: 1, url: 'https://demo.example/x', publisher: 'Demo Yayıncı', source_type: 'news', title: 'DEMO başlık', published_at: '2026-11-20T10:00:00' }],
  content: {
    facts: [], source_claims: [], interpretations: [], counterarguments: [], unknowns: [], watch_items: [],
    ...(prediction === undefined ? {} : { prediction }),
  },
  disclaimer: 'Yatırım tavsiyesi değildir.',
})

const item = (direction: 'up' | 'down', entity: string) => ({
  ticker_or_entity: entity, direction, horizon: '1 ay', rationale: '[ŞABLON] Gerekçe.', evidence_refs: ['S1'],
  strongest_counter: '[ŞABLON] Karşı argüman.', generic: true,
})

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

describe('Tahmin bölümü (M10.0b)', () => {
  it('yön rozetleri metin + ok + renk sınıfı; ufuk, atıf, karşı argüman ve etiket', async () => {
    setup(analysis({ items: [item('up', 'Örnek Corp.'), item('down', 'Başka AŞ')], unknown: '' }))
    const section = await screen.findByTestId('analysis-prediction')
    expect(within(section).getByText('Tahmin · yapay zekâ yorumu')).toHaveClass('tag-interp')
    expect(section).toHaveClass('reg-interp')
    const [up, down] = within(section).getAllByTestId('prediction-direction')
    expect(up).toHaveTextContent('↑ Yükseliş')
    expect(up).toHaveClass('dir-up')
    expect(down).toHaveTextContent('↓ Düşüş')
    expect(down).toHaveClass('dir-down')
    const first = within(section).getAllByTestId('prediction-item')[0]
    expect(first).toHaveTextContent('Örnek Corp.')
    expect(first).toHaveTextContent('Ufuk: 1 ay')
    expect(within(first).getByRole('link', { name: '[S1]' })).toHaveAttribute('href', 'https://demo.example/x')
    expect(first).toHaveTextContent('En güçlü karşı argüman: [ŞABLON] Karşı argüman.')
    expect(within(first).getByTestId('prediction-generic')).toBeInTheDocument()
  })

  it('tahmin yoksa backend bilinmeyen metni gösterilir', async () => {
    setup(analysis({ items: [], unknown: 'Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi' }))
    expect(await screen.findByTestId('prediction-unknown')).toHaveTextContent('Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi')
    expect(screen.queryByTestId('prediction-direction')).toBeNull()
  })

  it.each([null, undefined])('eski şemalı kayıt (prediction=%s) hatasız görünür', async (p) => {
    setup(analysis(p))
    expect(await screen.findByTestId('prediction-legacy')).toHaveTextContent('yön tahmini içermiyor')
    expect(screen.getByTestId('analysis-facts')).toBeInTheDocument()
  })

  it('olay detayındaki piyasa etkisi etiketi güncel', async () => {
    setup(analysis(null))
    expect(await screen.findByText('Yorum · doğrulanmamış')).toHaveClass('tag-interp')
    expect(screen.queryByText('Yorum · tahmin değil')).toBeNull()
  })
})
