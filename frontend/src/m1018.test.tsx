import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventAnalysis, EventDetail } from './types'

// M10.18: iddia düzeyi doğrulama — her olgu ve kaynak iddiası kendi durumunu gösterir.
const detail: EventDetail = {
  id: 7, title: 'Chip export rule', summary: 'özet', category: 'us_tech', event_type: 'regulatory',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: [], sectors: [], countries: [],
  importance_score: 50, verification_status: 'corroborated', source_count: 2, is_demo: false, kind: 'event',
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'olay gerekçesi',
  sources: [],
}

const reason1 = 'Yalnız bu ifadenin atıf yaptığı 2 kaynağa göre: 2 bağımsız orijinal kaynak aynı olayı bildiriyor.'
const reason2 = 'Yalnız bu ifadenin atıf yaptığı 1 kaynağa göre: tek kaynak.'
const analysis = (withStatus: boolean): EventAnalysis => ({
  meta: { analysis_id: 1, event_id: 7, provider: 'mock', model: 'm', is_demo: true, schema_version: '4', prompt_version: 'p',
    input_hash: 'abcdef0123456789', source_ids: [1, 2], support_level: 'adequate', support_reason: '',
    created_at: '2026-10-15T10:00:00', cached: true, stale: false, dropped_statements: 0, excluded_sources: [] },
  sources: [
    { ref: 'S1', source_id: 1, url: 'https://a.example/1', publisher: 'Reuters', source_type: 'news', title: 't1', published_at: '2026-10-12T14:30:00' },
    { ref: 'S2', source_id: 2, url: 'https://b.example/2', publisher: 'AP', source_type: 'news', title: 't2', published_at: '2026-10-12T14:30:00' },
  ],
  content: {
    facts: [{ text: 'İki kaynak kuralı bildirdi.', source_refs: ['S1', 'S2'],
      ...(withStatus ? { verification: { status: 'corroborated', reason: reason1, cited: 2, independent_sources: 2, scope: 'claim', text_check: 'consistent', missing: [], text_basis: 'title' } } : {}) }],
    source_claims: [{ text: 'Kural yarın yürürlüğe giriyor.', attributed_to: 'AP', source_refs: ['S2'], verified: false,
      ...(withStatus ? { verification: { status: 'unverified', reason: reason2, cited: 1, independent_sources: 1, scope: 'claim', text_check: 'numbers_missing', missing: ['45'], text_basis: 'title' } } : {}) }],
    interpretations: [], counterarguments: [], unknowns: [], watch_items: [],
  },
  disclaimer: 'Bu analiz yatırım tavsiyesi değildir.',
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
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('iddia düzeyi doğrulama (M10.18)', () => {
  it('her olgu ve iddia, yalnız atıf yaptığı kaynaklara göre kendi durumunu ve gerekçesini gösterir', async () => {
    setup(analysis(true))
    const facts = await screen.findByTestId('analysis-facts')
    expect(within(facts).getByText('Bağımsız kaynaklarla teyit edildi')).toBeInTheDocument()
    expect(facts).toHaveTextContent(reason1)
    const claims = screen.getByTestId('analysis-claims')
    expect(within(claims).getByText('Doğrulanmadı')).toBeInTheDocument()
    // M10.19: metin kontrolü rozeti — atıf yapılan kaynakta olmayan sayı uyarı olarak görünür
    expect(within(claims).getByTestId('claim-text-check')).toHaveTextContent('Metin: sayı kaynakta yok')
    expect(within(facts).getByTestId('claim-text-check')).toHaveTextContent('Metin: uyumsuzluk yok')
    expect(claims).toHaveTextContent(reason2)
    expect(claims).not.toHaveTextContent('doğrulanmadı')  // eski küçük harfli sabit rozet yok; ifade düzeyi durum var
    expect(screen.getAllByTestId('claim-status')).toHaveLength(2)
  })

  it('alan yoksa (eski yanıt) eski rozete düşer ve olgularda durum göstermez', async () => {
    setup(analysis(false))
    const claims = await screen.findByTestId('analysis-claims')
    expect(claims).toHaveTextContent('doğrulanmadı')
    expect(screen.queryByTestId('claim-status')).toBeNull()
    expect(screen.queryByTestId('claim-text-check')).toBeNull()
  })
})
