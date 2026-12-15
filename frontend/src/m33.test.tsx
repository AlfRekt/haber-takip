import { fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { DemoBanner } from './components'
import type { EventAnalysis, EventDetail } from './types'

const detail: EventDetail = {
  id: 5, title: 'NVIDIA unveils new RTX chip', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: ['NVIDIA Corp.'], sectors: [], countries: [],
  importance_score: 35, verification_status: 'single_source', source_count: 1, is_demo: false, kind: 'event',
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  sources: [{ id: 1, url: 'https://nvidianews.example/x', publisher: 'NVIDIA Newsroom', published_at: '2026-10-12T14:30:00',
    ingested_at: '2026-10-12T15:00:00', source_type: 'company_pr', wire_origin: null, claim: null, contradicts: false, is_demo: false }],
}

const analysis = (over: Partial<EventAnalysis['meta']> = {}): EventAnalysis => ({
  meta: { analysis_id: 1, event_id: 5, provider: 'mock', model: 'mock-template-1', is_demo: true, schema_version: '1', prompt_version: 'mock-1',
    input_hash: 'abcdef0123456789', source_ids: [1], support_level: 'limited', support_reason: 'Bağımsız kaynak sayısı: 0.',
    created_at: '2026-10-15T10:00:00', cached: false, stale: false, dropped_statements: 2, excluded_sources: ['Yahoo (finnhub): şartlar net değil'], ...over },
  sources: [{ ref: 'S1', source_id: 1, url: 'https://nvidianews.example/x', publisher: 'NVIDIA Newsroom', source_type: 'company_pr',
    title: 'NVIDIA unveils new RTX chip', published_at: '2026-10-12T14:30:00' }],
  content: {
    facts: [{ text: 'NVIDIA Newsroom kaydı yayımladı.', source_refs: ['S1'] }],
    source_claims: [{ text: 'Başlığa göre: «NVIDIA unveils new RTX chip»', attributed_to: 'NVIDIA Newsroom', source_refs: ['S1'], verified: false }],
    interpretations: [
      { kind: 'why_it_matters', text: '[ŞABLON] Konu: Ürün ve teknoloji.', basis_refs: ['S1'], confidence: 'low' },
      { kind: 'scenario_positive', text: '[ŞABLON] Olumlu senaryo.', basis_refs: ['S1'], confidence: 'low' },
      { kind: 'scenario_negative', text: '[ŞABLON] Olumsuz senaryo.', basis_refs: ['S1'], confidence: 'low' },
      { kind: 'inference', text: 'Şirket pazar payını korumak istiyor olabilir.', basis_refs: ['S1'], confidence: 'low' },
    ],
    counterarguments: [{ text: 'Tek kaynak kümesi.', source_refs: ['S1'] }],
    unknowns: [{ question: 'Olay bağımsız kaynaklarla teyit edildi mi?', reason: 'Bağımsız kaynak yok.' }],
    watch_items: ['Bağımsız bir haber kaynağında teyit'],
  },
  disclaimer: 'Bu analiz yatırım tavsiyesi değildir.',
})

function setup(opts: { existing?: EventAnalysis | null; post?: EventAnalysis | { status: number; detail: string } }) {
  window.location.hash = '#/event/5'
  const calls: string[] = []
  const fn = vi.fn().mockImplementation(async (url: string, init?: RequestInit) => {
    calls.push(`${init?.method ?? 'GET'} ${url}`)
    if (url.startsWith('/api/events/5/analysis')) {
      if (init?.method === 'POST') {
        const p = opts.post
        if (p && 'status' in p) return { ok: false, status: p.status, json: async () => ({ detail: p.detail }) }
        return { ok: true, status: 200, json: async () => p }
      }
      return opts.existing ? { ok: true, status: 200, json: async () => opts.existing } : { ok: false, status: 404, json: async () => ({ detail: 'yok' }) }
    }
    if (url === '/api/events/5') return { ok: true, status: 200, json: async () => detail }
    return { ok: true, status: 200, json: async () => [] }
  })
  vi.stubGlobal('fetch', fn)
  render(<App />)
  return calls
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('olay analizi (M3.3, mock)', () => {
  it('analiz yokken otomatik ÜRETMEZ; yalnızca GET atar ve DEMO etiketli düğme gösterir', async () => {
    const calls = setup({ existing: null })
    expect(await screen.findByRole('button', { name: /Mock analiz oluştur \(DEMO\)/ })).toBeInTheDocument()
    expect(calls.some((c) => c.startsWith('POST'))).toBe(false)
  })

  it('düğmeye basınca üretir; DEMO etiketi, banner ve tüm bölümler görünür', async () => {
    const calls = setup({ existing: null, post: analysis() })
    fireEvent.click(await screen.findByRole('button', { name: /Mock analiz oluştur/ }))
    const banner = await screen.findByTestId('analysis-demo-banner')
    expect(banner).toHaveTextContent('gerçek bir yapay zekâ üretmedi')
    expect(calls).toContain('POST /api/events/5/analysis?provider=mock')
    const sec = screen.getByTestId('analysis-section')
    expect(within(sec).getAllByText('DEMO').length).toBeGreaterThan(0)
    expect(within(screen.getByTestId('analysis-facts')).getByText(/kaydı yayımladı/)).toBeInTheDocument()
    expect(screen.getByTestId('analysis-claims')).toHaveTextContent('doğrulanmadı')
    expect(screen.getByTestId('analysis-scenario_positive')).toHaveTextContent('[ŞABLON] Olumlu senaryo.')
    expect(screen.getByTestId('analysis-scenario_negative')).toBeInTheDocument()
    // M10.55: marked AI inference has its own heading inside the AI section, not among facts/claims
    const inf = screen.getByTestId('analysis-inference')
    expect(inf).toHaveTextContent('Yapay zekâ çıkarımı (kaynakta yazmıyor)')
    expect(screen.getByTestId('analysis-facts')).not.toHaveTextContent('pazar payını')
    expect(screen.getByTestId('analysis-counter')).toHaveTextContent('Tek kaynak kümesi.')
    expect(screen.getByTestId('analysis-unknowns')).toHaveTextContent('teyit edildi mi?')
  })

  it('her ifade kaynak bağlantısı taşır ve kaynak listesi aynı URL\'ye gider', async () => {
    setup({ existing: analysis() })
    const facts = await screen.findByTestId('analysis-facts')
    const link = within(facts).getByRole('link', { name: '[S1]' })
    expect(link).toHaveAttribute('href', 'https://nvidianews.example/x')
    expect(link).toHaveAttribute('rel', expect.stringContaining('noreferrer'))
    expect(within(screen.getByTestId('analysis-sources')).getByRole('link', { name: 'NVIDIA Newsroom' })).toHaveAttribute('href', 'https://nvidianews.example/x')
    expect(within(screen.getByTestId('analysis-claims')).getByRole('link', { name: '[S1]' })).toBeInTheDocument()
  })

  it('meta: sağlayıcı/sürüm/destek düzeyi, çıkarılan ifade sayısı ve politika nedeniyle hariç kaynaklar görünür', async () => {
    setup({ existing: analysis() })
    const meta = await screen.findByTestId('analysis-meta')
    expect(meta).toHaveTextContent('mock/mock-template-1')
    expect(meta).toHaveTextContent('Sınırlı (bağımsız teyit yok)')
    expect(meta).toHaveTextContent('çıkarılan ifade: 2')
    expect(screen.getByTestId('analysis-excluded')).toHaveTextContent('Yahoo (finnhub)')
  })

  it('bayat analiz uyarısı gösterilir', async () => {
    setup({ existing: analysis({ stale: true }) })
    expect(await screen.findByTestId('analysis-stale')).toHaveTextContent('kaynakları değişti')
  })

  it('sunucu reddederse (kaynak yok / politika) nedeni gösterir, analiz uydurmaz', async () => {
    setup({ existing: null, post: { status: 422, detail: 'Analiz için kullanılabilir kaynak yok (Finnhub).' } })
    fireEvent.click(await screen.findByRole('button', { name: /Mock analiz oluştur/ }))
    expect(await screen.findByTestId('analysis-error')).toHaveTextContent('kullanılabilir kaynak yok')
    expect(screen.queryByTestId('analysis-demo-banner')).toBeNull()
  })

  it('belge/gösterge kayıtlarında analiz bölümü yoktur', async () => {
    window.location.hash = '#/event/5'
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) => ({
      ok: true, status: 200, json: async () => (url === '/api/events/5' ? { ...detail, kind: 'document' } : []),
    })))
    render(<App />)
    await screen.findByText('NVIDIA unveils new RTX chip')
    expect(screen.queryByTestId('analysis-section')).toBeNull()
  })
})

describe('gerçek sağlayıcı ile DEMO ayrımı (M3.4, sahte yanıt)', () => {
  it('is_demo=false: DEMO rozeti/bandı YOK; yapay zekâ rozeti, sağlayıcı ve gönderilen veri açıklaması var', async () => {
    setup({ existing: analysis({ is_demo: false, external: true, provider: 'saglayici-x', model: 'model-1' }) })
    expect(await screen.findByTestId('analysis-real-banner')).toHaveTextContent('saglayici-x/model-1')
    expect(screen.getByTestId('analysis-real-banner')).toHaveTextContent('haber gövdesi gönderilmedi')
    expect(screen.getByTestId('analysis-ai-badge')).toHaveTextContent('Yapay zekâ: saglayici-x')
    expect(screen.queryByTestId('analysis-demo-banner')).toBeNull()
    expect(within(screen.getByTestId('analysis-section')).queryByText('DEMO')).toBeNull()
  })

  it('mock: DEMO bandı var, gerçek-sağlayıcı bandı yok', async () => {
    setup({ existing: analysis() })
    expect(await screen.findByTestId('analysis-demo-banner')).toBeInTheDocument()
    expect(screen.queryByTestId('analysis-real-banner')).toBeNull()
  })

  it('kota hatası (429) mesajı gösterilir, analiz uydurulmaz', async () => {
    setup({ existing: null, post: { status: 429, detail: 'AI sağlayıcı hatası (quota): kota aşıldı' } })
    fireEvent.click(await screen.findByRole('button', { name: /Mock analiz oluştur/ }))
    expect(await screen.findByTestId('analysis-error')).toHaveTextContent('quota')
    expect(screen.queryByTestId('analysis-real-banner')).toBeNull()
  })
})

describe('bant türleri ve "Bu analiz hakkında" sırası (M8.2)', () => {
  const order = () => Array.from(screen.getByTestId('analysis-about').children).map((el) => el.getAttribute('data-testid'))

  it('DEMO bandı banner-demo; uyarılar banner-warn; sıra DEMO → gövde yok → güncel değil', async () => {
    setup({ existing: analysis({ stale: true }) })
    expect(await screen.findByTestId('analysis-demo-banner')).toHaveClass('banner-demo')
    expect(screen.getByTestId('analysis-title-only')).toHaveClass('banner-warn')
    expect(screen.getByTestId('analysis-stale')).toHaveClass('banner-warn')
    expect(order()).toEqual(['analysis-demo-banner', 'analysis-title-only', 'analysis-stale'])
  })

  it('gerçek sağlayıcı: YZ uyarısı banner-ai ve ilk sırada; DEMO sınıfı yok', async () => {
    setup({ existing: analysis({ is_demo: false, external: true, stale: true }) })
    expect(await screen.findByTestId('analysis-real-banner')).toHaveClass('banner-ai')
    expect(order()).toEqual(['analysis-real-banner', 'analysis-title-only', 'analysis-stale'])
    expect(screen.getByTestId('analysis-about').querySelector('.banner-demo')).toBeNull()
  })

  it('Yorum bölümü ayrı sicilde, "Yorum" etiketi tag-interp; olgu etiketi nötr', async () => {
    setup({ existing: analysis() })
    const interp = await screen.findByText('Yorum · yapay zekâ tahmini · doğrulanmamış')
    expect(interp).toHaveClass('tag-interp')
    expect(interp.closest('.reg-interp')).toContainElement(screen.getByTestId('analysis-scenario_positive'))
    expect(screen.getByText('Kaynaktan okunan olgu')).not.toHaveClass('tag-interp')
    expect(screen.getByTestId('analysis-facts').closest('.reg-fact')).not.toBeNull()
    expect(screen.getByTestId('analysis-claims').closest('.reg-claim')).not.toBeNull()
  })

  it('genel DEMO bandı banner-demo sınıfında', () => {
    render(<DemoBanner />)
    expect(screen.getByRole('note')).toHaveClass('banner', 'banner-demo')
  })
})
