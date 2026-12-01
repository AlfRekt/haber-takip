import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventDetail, EventSummary } from './types'

// M8.5: states, nav current page, folded related-record reasons, no " · " joiners. Fictional DEMO-style fixtures.
const summary = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: 'product_tech',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: ['Örnek A.Ş.'], sectors: ['Yarı iletken'],
  countries: ['ABD'], importance_score: 35, verification_status: 'single_source', source_count: 1, is_demo: true, kind: 'event',
  topic: 'product_tech', topic_label: 'Ürün ve teknoloji', ...over,
})

const detail = (over: Partial<EventDetail> = {}): EventDetail => ({
  ...summary(), why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  related_suggestions: [],
  sources: [{ id: 1, url: 'https://news.example/a', publisher: 'Örnek Yayıncı', published_at: '2026-10-12T14:30:00', ingested_at: '2026-10-12T15:00:00',
    source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: true, provider: 'demo' }],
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

describe('M8.5 durumlar ve gezinme', () => {
  it('yükleniyor durumu role=status ile duyurulur', () => {
    vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})))
    window.location.hash = '#/event/1'
    render(<App />)
    expect(screen.getByRole('status')).toHaveTextContent('Yükleniyor…')
  })

  it('olay detayı hatası role=alert ile gösterilir', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 500, json: async () => ({}) }))
    window.location.hash = '#/event/1'
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Olay yüklenemedi')
  })

  it('nav etkin sayfayı aria-current ile işaretler; olay detayında hiçbiri etkin değil', () => {
    vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})))
    window.location.hash = '#/congress'
    const { unmount } = render(<App />)
    const nav = screen.getByRole('navigation', { name: 'Bölümler' })
    expect(within(nav).getByRole('link', { name: 'Kongre İşlemleri' })).toHaveAttribute('aria-current', 'page')
    expect(within(nav).getByRole('link', { name: 'Haftalık rapor' })).not.toHaveAttribute('aria-current')
    expect(nav.textContent).not.toContain('·')
    unmount()
    window.location.hash = '#/event/1'
    render(<App />)
    expect(screen.getByRole('navigation', { name: 'Bölümler' }).querySelector('[aria-current]')).toBeNull()
  })
})

describe('M8.5 olay detayı biçimi', () => {
  it('tek dönüş bağlantısı, orta noktasız meta, katlanmış öneri gerekçesi', async () => {
    window.location.hash = '#/event/1'
    const d = detail({ related_suggestions: [{ event_id: 7, title: 'DEMO ilişkili kayıt', source_types: ['company_pr'],
      reasons: ['Ortak varlık', 'Başlık benzerliği düşük'] }] })
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': d, '/api/sources/status': [] }))
    render(<App />)
    const sec = await screen.findByTestId('related-suggestions')
    const article = sec.closest('article')!
    // one in-page return link plus no arrow glyph
    expect(within(article).getAllByRole('link', { name: 'Haftalık rapora dön' })).toHaveLength(1)
    expect(article.textContent).not.toContain('←')
    // reasons folded, text unchanged; first line keeps title and source type
    const details = sec.querySelector('details')!
    expect(details.open).toBe(false)
    expect(within(details).getByText('Ortak varlık; Başlık benzerliği düşük')).toBeInTheDocument()
    expect(within(sec).getByText(/Şirket açıklaması/).closest('details')).toBeNull()
    // meta items are separate elements, not joined with a middle dot
    const companies = screen.getByText('Şirketler: Örnek A.Ş.')
    expect(companies.parentElement).toHaveClass('inline-list')
    expect(companies.parentElement!.textContent).not.toContain('·')
  })
})
