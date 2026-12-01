import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventAnalysis, EventDetail, ProviderInfo } from './types'

const detail: EventDetail = {
  id: 5, title: 'Introducing Apple Home Collection', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: ['Apple Inc.'], sectors: [], countries: [],
  importance_score: 35, verification_status: 'single_source', source_count: 1, is_demo: false, kind: 'event',
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  sources: [{ id: 1, url: 'https://apple.example/x', publisher: 'Apple Newsroom', published_at: null, ingested_at: '2026-10-12T15:00:00',
    source_type: 'company_pr', wire_origin: null, claim: null, contradicts: false, is_demo: false }],
}

const MOCK: ProviderInfo = { name: 'mock', label: 'Mock sağlayıcı (DEMO)', model: 'mock-template-1', is_demo: true, external: false, default: true, available: true, detail: null }
const OLLAMA: ProviderInfo = { name: 'ollama', label: 'Yerel model: qwen3:8b', model: 'qwen3:8b', is_demo: false, external: false, default: false, available: true, detail: null }

const local = (over: Partial<EventAnalysis['meta']> = {}, content: Partial<EventAnalysis['content']> = {}): EventAnalysis => ({
  meta: { analysis_id: 2, event_id: 5, provider: 'ollama', model: 'qwen3:8b', is_demo: false, external: false, schema_version: '1',
    prompt_version: 'ollama-1/ctx4096', input_hash: 'abcdef0123456789', source_ids: [1], support_level: 'limited', support_reason: 'Bağımsız kaynak sayısı: 0.',
    created_at: '2026-10-15T10:00:00', cached: false, stale: false, dropped_statements: 2, excluded_sources: [], duration_seconds: 7.4, ...over },
  sources: [{ ref: 'S1', source_id: 1, url: 'https://apple.example/x', publisher: 'Apple Newsroom', source_type: 'company_pr', title: 'Introducing Apple Home Collection', published_at: null }],
  content: {
    facts: [{ text: 'Apple Newsroom bir kayıt yayımladı.', source_refs: ['S1'] }],
    source_claims: [{ text: 'Başlığa göre yeni bir ürün serisi duyuruldu.', attributed_to: 'Apple Newsroom', source_refs: ['S1'], verified: false }],
    interpretations: [{ kind: 'why_it_matters', text: 'Duyuru Samsung ile rekabeti etkileyebilir.', basis_refs: ['S1'], confidence: 'low', ungrounded_terms: ['Samsung'] }],
    counterarguments: [{ text: 'Tek kaynak.', source_refs: ['S1'], ungrounded_terms: [] }],
    unknowns: [{ question: 'Kaynakta olmayan sayı içeren yorum: «…»', reason: 'Çıkarıldı.' }],
    watch_items: ['Bağımsız teyit'], ...content,
  },
  disclaimer: 'Bu analiz yatırım tavsiyesi değildir.',
})

interface Opts {
  providers?: ProviderInfo[] | 'fail'
  existing?: Record<string, EventAnalysis | null>
  post?: Record<string, EventAnalysis | { status: number; detail: string }>
  delayPost?: boolean
}

function setup(o: Opts = {}) {
  window.location.hash = '#/event/5'
  const calls: string[] = []
  let release: (() => void) | undefined
  const fn = vi.fn().mockImplementation(async (url: string, init?: RequestInit) => {
    const method = init?.method ?? 'GET'
    calls.push(`${method} ${url}`)
    if (url === '/api/analysis/providers') {
      return o.providers === 'fail' ? { ok: false, status: 500, json: async () => ({}) } : { ok: true, status: 200, json: async () => o.providers ?? [MOCK, OLLAMA] }
    }
    const m = url.match(/^\/api\/events\/5\/analysis\?provider=(\w+)$/)
    if (m) {
      const prov = m[1]
      if (method === 'POST') {
        if (o.delayPost) await new Promise<void>((r) => { release = r })
        const p = o.post?.[prov]
        if (p && 'status' in p) return { ok: false, status: p.status, json: async () => ({ detail: p.detail }) }
        return { ok: true, status: 200, json: async () => p }
      }
      const ex = o.existing?.[prov]
      return ex ? { ok: true, status: 200, json: async () => ex } : { ok: false, status: 404, json: async () => ({ detail: 'yok' }) }
    }
    if (url === '/api/events/5') return { ok: true, status: 200, json: async () => detail }
    return { ok: true, status: 200, json: async () => [] }
  })
  vi.stubGlobal('fetch', fn)
  render(<App />)
  return { calls, release: () => release?.() }
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('yerel model entegrasyonu (M3.5, sahte yanıtlar)', () => {
  it('sayfa açılışında hiçbir analiz ÜRETİLMEZ: yalnızca sağlayıcı listesi ve kayıtlı analiz GET', async () => {
    const { calls } = setup()
    await screen.findByRole('button', { name: /Mock analiz oluştur \(DEMO\)/ })
    expect(calls.filter((c) => c.startsWith('POST'))).toEqual([])
    expect(calls).toContain('GET /api/analysis/providers')
    expect(calls).toContain('GET /api/events/5/analysis?provider=mock')
  })

  it('varsayılan mock (DEMO) korunur; sağlayıcı seçici iki sağlayıcıyı gösterir', async () => {
    setup()
    const picker = await screen.findByTestId('provider-picker')
    expect(within(picker).getByRole('button', { name: /Mock sağlayıcı \(DEMO\)/ })).toHaveAttribute('aria-pressed', 'true')
    expect(within(picker).getByRole('button', { name: /Yerel model: qwen3:8b/ })).toHaveAttribute('aria-pressed', 'false')
  })

  it('yerel modele geçince AYRI kayıtlı analiz sorulur; düğme model adını ve yerel çalıştığını söyler', async () => {
    const { calls } = setup()
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect(await screen.findByRole('button', { name: 'Yerel model: qwen3:8b ile analiz oluştur' })).toBeEnabled()
    expect(screen.getByTestId('analysis-section')).toHaveTextContent('veri bilgisayardan çıkmaz')
    expect(screen.getByTestId('analysis-section')).toHaveTextContent('doğrulanmış gerçek değildir')
    await waitFor(() => expect(calls).toContain('GET /api/events/5/analysis?provider=ollama'))
    expect(calls.filter((c) => c.startsWith('POST'))).toEqual([])
  })

  it('yüklenme durumu görünür, tekrar tıklama engellenir; bitince yerel model banner\'ı ve model adı gelir', async () => {
    const { calls, release } = setup({ post: { ollama: local() }, delayPost: true })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    const btn = await screen.findByRole('button', { name: 'Yerel model: qwen3:8b ile analiz oluştur' })
    fireEvent.click(btn)
    expect(await screen.findByTestId('analysis-loading')).toHaveTextContent('Yerel model çalışıyor')
    expect(screen.getByRole('button', { name: 'Üretiliyor…' })).toBeDisabled()
    expect(calls.filter((c) => c.startsWith('POST'))).toEqual(['POST /api/events/5/analysis?provider=ollama'])
    release()
    const banner = await screen.findByTestId('analysis-real-banner')
    expect(banner).toHaveTextContent('ollama/qwen3:8b')
    expect(banner).toHaveTextContent('Yerel model: veri bu bilgisayardan çıkmadı')
    expect(banner).toHaveTextContent('Model çıktısı doğrulanmış gerçek değildir')
    expect(screen.queryByTestId('analysis-demo-banner')).toBeNull()
    expect(screen.queryByTestId('analysis-loading')).toBeNull()
    expect(screen.getByTestId('analysis-ai-badge')).toHaveTextContent('Yapay zekâ: ollama')
    expect(within(screen.getByTestId('analysis-section')).queryByText('DEMO')).toBeNull()
    const meta = screen.getByTestId('analysis-meta')
    expect(meta).toHaveTextContent('ollama/qwen3:8b (yerel)')
    expect(meta).toHaveTextContent('(7.4 sn)')
    expect(meta).toHaveTextContent('çıkarılan ifade: 2')
  })

  it('kaynakta geçmeyen terimler işaretlenir; kaynak bağlantıları ve kaynak iddiası "doğrulanmadı" ayrı kalır', async () => {
    setup({ existing: { ollama: local() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    const t = await screen.findByTestId('ungrounded-terms')
    expect(t).toHaveTextContent('kaynakta geçmeyen terimler: Samsung')
    expect(screen.getByTestId('analysis-claims')).toHaveTextContent('doğrulanmadı')
    expect(within(screen.getByTestId('analysis-facts')).getByRole('link', { name: '[S1]' })).toHaveAttribute('href', 'https://apple.example/x')
    expect(screen.getByTestId('analysis-unknowns')).toHaveTextContent('Kaynakta olmayan sayı içeren yorum')
  })

  it('mock\'a dönünce DEMO davranışı aynen korunur', async () => {
    setup({ existing: { mock: { ...local({ provider: 'mock', model: 'mock-template-1', is_demo: true, prompt_version: 'mock-1' }) } } })
    expect(await screen.findByTestId('analysis-demo-banner')).toHaveTextContent('gerçek bir yapay zekâ üretmedi')
    expect(screen.queryByTestId('analysis-real-banner')).toBeNull()
  })

  it.each([
    [502, 'AI sağlayıcı hatası (unavailable): Ollama sunucusuna bağlanılamadı (http://127.0.0.1:11434).', 'bağlanılamadı'],
    [503, 'AI sağlayıcı hatası (model_not_found): Model \'qwen3:8b\' yerelde bulunamadı. Kurmak için: ollama pull qwen3:8b', 'ollama pull'],
    [502, 'AI sağlayıcı hatası (invalid_output): Model çıktısı geçerli JSON değil.', 'geçerli JSON değil'],
  ])('sağlayıcı hatası (%i) mesajı gösterilir, analiz uydurulmaz, yükleniyor durumu kalkar', async (status, detailMsg, needle) => {
    setup({ post: { ollama: { status, detail: detailMsg } } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    fireEvent.click(await screen.findByRole('button', { name: 'Yerel model: qwen3:8b ile analiz oluştur' }))
    expect(await screen.findByTestId('analysis-error')).toHaveTextContent(needle)
    expect(screen.queryByTestId('analysis-real-banner')).toBeNull()
    expect(screen.queryByTestId('analysis-loading')).toBeNull()
    expect(screen.getByRole('button', { name: 'Yerel model: qwen3:8b ile analiz oluştur' })).toBeEnabled()
  })

  it('model/sunucu kullanılamıyorsa düğme kapalıdır ve nedeni gösterilir', async () => {
    const down: ProviderInfo = { ...OLLAMA, available: false, detail: 'Ollama sunucusuna ulaşılamadı (http://127.0.0.1:11434). Sunucu çalışıyor mu?' }
    setup({ providers: [MOCK, down] })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect(await screen.findByTestId('provider-unavailable')).toHaveTextContent('ulaşılamadı')
    expect(screen.getByRole('button', { name: 'Yerel model: qwen3:8b ile analiz oluştur' })).toBeDisabled()
  })

  it('sağlayıcı listesi alınamazsa eski davranış: yalnızca mock (DEMO), seçici yok', async () => {
    setup({ providers: 'fail' })
    expect(await screen.findByRole('button', { name: /Mock analiz oluştur \(DEMO\)/ })).toBeInTheDocument()
    expect(screen.queryByTestId('provider-picker')).toBeNull()
  })
})

describe('M3.7: dayanak alıntısı, genel şablon, karşı argüman dayanağı, koruma kayıtları, çelişen kaynak', () => {
  const rich = (): EventAnalysis => {
    const a = local({}, {
      interpretations: [
        { kind: 'why_it_matters', text: 'Eğer S1 doğruysa, duyuru etkileyebilir.', basis_refs: ['S1'], confidence: 'low', evidence: 'a new lineup of smart home accessories', generic: false },
        { kind: 'mechanism', text: '[ŞABLON] Konu: Ürün.', basis_refs: ['S1'], confidence: 'low', generic: true },
      ],
      counterarguments: [
        { text: 'Kaynaklar ÇELİŞİYOR: ...', source_refs: ['S1'], basis: 'source_contradiction' },
        { text: 'Yalnızca başlık incelendi.', source_refs: ['S1'], basis: 'logical_limit' },
        { text: 'İncelenen kaynaklarda bu gelişmeye karşıt bir kanıt bulunamadı.', source_refs: ['S1'], basis: 'no_counter_evidence' },
      ],
      unknowns: [
        { question: 'Olayın içeriği nedir?', reason: 'İncelenen kaynaklarda yok.', origin: 'code' },
        { question: 'Dayanak bulunamadı: «Ken tutuklandı»', reason: 'çıkarıldı', origin: 'guard' },
      ],
    })
    a.sources = [{ ...a.sources[0], contradicts: true }]
    return a
  }

  it('yorumun doğrulanmış alıntısı gösterilir; şablon yorum "genel şablon — olaya özgü değil" etiketi taşır', async () => {
    setup({ existing: { ollama: rich() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect((await screen.findAllByTestId('evidence'))[0]).toHaveTextContent('«a new lineup of smart home accessories»')
    expect(screen.getAllByTestId('generic-badge')).toHaveLength(1)
    expect(screen.getByTestId('generic-badge')).toHaveTextContent('Genel şablon — olaya özgü değil')
  })

  it('karşı argümanlar dayanak türüyle etiketlenir', async () => {
    setup({ existing: { ollama: rich() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    const badges = (await screen.findAllByTestId('counter-basis')).map((b) => b.textContent)
    expect(badges).toEqual(['Kaynak çelişkisi', 'Mantıksal sınırlama', 'Karşıt kanıt yok'])
  })

  it('koruma tarafından çıkarılan ifade "Koruma çıkardı" rozetiyle ve "Dayanak bulunamadı" kaydıyla görünür; kodla üretilenlerde rozet yok', async () => {
    setup({ existing: { ollama: rich() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    const g = await screen.findAllByTestId('guard-removed')
    expect(g).toHaveLength(1)
    expect(screen.getByTestId('analysis-unknowns')).toHaveTextContent('Dayanak bulunamadı')
  })

  it('çelişen kaynak kaynak listesinde Çelişiyor rozetiyle gösterilir', async () => {
    setup({ existing: { ollama: rich() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect(await screen.findByTestId('source-contradicts')).toHaveTextContent('Çelişiyor')
  })
})

describe('M3.8: alıntının kaynağı, başlıktan çıkarım (spekülatif) uyarısı, gövde yok', () => {
  const withSpec = (): EventAnalysis => local({ body_available: false, schema_version: '2' }, {
    interpretations: [
      { kind: 'why_it_matters', text: 'Eğer S1 doğruysa, duyuru etkileyebilir.', basis_refs: ['S1'], confidence: 'low',
        evidence: 'a new lineup of smart home accessories', evidence_ref: 'S1', speculative: true },
    ],
  })

  it('model yorumu "Başlıktan çıkarım — spekülatif" rozeti taşır ve alıntının hangi kaynaktan geldiği yazılır', async () => {
    setup({ existing: { ollama: withSpec() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect(await screen.findByTestId('speculative-badge')).toHaveTextContent('Başlıktan çıkarım — spekülatif')
    expect(screen.getByTestId('evidence')).toHaveTextContent('Dayanak (S1 kaynağından alıntı): «a new lineup of smart home accessories»')
  })

  it('analiz paneli haber gövdesi olmadığını açıkça söyler', async () => {
    setup({ existing: { ollama: withSpec() } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    expect(await screen.findByTestId('analysis-title-only')).toHaveTextContent('Haber gövdesi yok')
  })

  it('şablon (generic) yorumda spekülatif rozeti çıkmaz: onu kod üretmiştir', async () => {
    const a = local({}, { interpretations: [{ kind: 'mechanism', text: '[ŞABLON] Konu: Ürün.', basis_refs: ['S1'], confidence: 'low', generic: true }] })
    setup({ existing: { ollama: a } })
    fireEvent.click(await screen.findByRole('button', { name: /Yerel model: qwen3:8b/ }))
    await screen.findByTestId('generic-badge')
    expect(screen.queryByTestId('speculative-badge')).toBeNull()
  })
})
