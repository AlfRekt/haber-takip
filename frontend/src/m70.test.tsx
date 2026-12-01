import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { EMPTY_FILTERS, filtersToQuery } from './api'
import App from './App'
import EventDetail from './EventDetail'
import { summaryRepeatsTitle } from './labels'
import type { EventSummary, WeeklyReport } from './types'

const ev = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'Örnek olay başlığı', summary: '  örnek OLAY   başlığı ', category: 'macro', event_type: 'x',
  event_date: '2026-03-14T00:00:00', published_at: '2026-03-14T00:00:00', companies: [], sectors: [], countries: [],
  importance_score: 80, verification_status: 'corroborated', source_count: 2, is_demo: false, ...over,
})

const report = (over: Partial<WeeklyReport> = {}): WeeklyReport => ({
  is_demo: false, generated_at: '2026-03-15T00:00:00', executive_summary: '1 olay izleniyor.', events: [ev()],
  available_companies: [], filters_applied: false, period_start: '2026-03-09', period_end: '2026-03-15', period_default: true,
  top_events: [{ id: 1, title: 'Örnek olay başlığı', category: 'macro', importance_score: 80, verification_status: 'corroborated' }],
  category_counts: { macro: 1 },
  verification_counts: { confirmed_by_primary_source: 0, corroborated: 1, single_source: 0, disputed: 0, unverified: 0 },
  ...over,
})

const ok = (body: WeeklyReport) => ({ ok: true, json: async () => body })

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('M7.0 yardımcılar', () => {
  it('Veri filtresi üç açık seçenek + varsayılan, Tüm tarihler period=all', () => {
    const q = (p: Partial<typeof EMPTY_FILTERS>) => new URLSearchParams(filtersToQuery({ ...EMPTY_FILTERS, ...p }))
    expect(q({ data: 'live' }).get('demo')).toBe('false')
    expect(q({ data: 'demo' }).get('demo')).toBe('true')
    expect(q({ data: 'all' }).get('demo')).toBe('all')
    expect(q({}).has('demo')).toBe(false)
    expect(q({ allDates: true }).get('period')).toBe('all')
    expect(q({ allDates: true, dateFrom: '2026-01-01' }).has('period')).toBe(false) // açık tarih ezer
  })

  it('başlık=özet karşılaştırması boşluk/büyük-küçük harf normalleştirir', () => {
    expect(summaryRepeatsTitle('Başlık A', ' başlık   a ')).toBe(true)
    expect(summaryRepeatsTitle('Başlık A', 'Farklı özet')).toBe(false)
  })
})

describe('M7.0 rapor ekranı', () => {
  it('dönemi başlıkta gösterir; önceki/sonraki hafta 7 gün kaydırır, geleceğe geçmez', async () => {
    const fetchMock = vi.fn().mockImplementation(async (url: string) =>
      url.includes('date_from=2026-03-02')
        ? ok(report({ period_start: '2026-03-02', period_end: '2026-03-08', period_default: false, filters_applied: true }))
        : ok(report()),
    )
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    expect(await screen.findByTestId('period')).toHaveTextContent(/9 Mar 2026.*15 Mar 2026/)
    expect(screen.getByText('Sonraki hafta')).toBeDisabled()
    fireEvent.click(screen.getByText('Önceki hafta'))
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly?date_from=2026-03-02&date_to=2026-03-08'))
    await waitFor(() => expect(screen.getByText('Sonraki hafta')).toBeEnabled())
    fireEvent.click(screen.getByText('Sonraki hafta')) // bitiş bugüne ulaşır → varsayılan haftaya döner
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly'))
  })

  it('"Tüm tarihler" period=all ister', async () => {
    const fetchMock = vi.fn().mockImplementation(async (url: string) =>
      ok(url.includes('period=all') ? report({ period_start: null, period_end: null, period_default: false, filters_applied: true }) : report()),
    )
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    await screen.findByTestId('period')
    fireEvent.click(screen.getByText('Tüm tarihler'))
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly?period=all'))
    await waitFor(() => expect(screen.getByTestId('period')).toHaveTextContent('Dönem: Tüm tarihler'))
    expect(screen.getByText('Önceki hafta')).toBeDisabled()
  })

  it('Veri filtresinde "Hepsi" seçeneği demo=all ister', async () => {
    const fetchMock = vi.fn().mockResolvedValue(ok(report()))
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    await screen.findByTestId('period')
    const select = screen.getByLabelText('Veri')
    expect([...select.querySelectorAll('option')].map((o) => o.value)).toEqual(['', 'live', 'demo', 'all'])
    fireEvent.change(select, { target: { value: 'all' } })
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly?demo=all'))
  })

  it('başlıkla aynı özeti kartta tekrar göstermez; farklı özeti gösterir', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok(report({
      events: [ev(), ev({ id: 2, title: 'İkinci', summary: 'Ayrı bir kaynak özeti' })],
    }))))
    render(<App />)
    await screen.findByText('Ayrı bir kaynak özeti')
    expect(screen.queryByText(/örnek OLAY/)).toBeNull()
  })

  it('detayda başlıkla aynı özet tekrar edilmez, yerine metin uydurulmaz', async () => {
    const d = { ...ev(), why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe', related_suggestions: [], sources: [] }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => d }))
    render(<EventDetail id={1} />)
    expect(await screen.findByText('Kaynak başlıktan ayrı bir özet vermiyor.')).toBeInTheDocument()
    expect(screen.queryByText(/örnek OLAY/)).toBeNull()
  })

  it('özet bölümünde öne çıkanlar detaya bağlanır, sayımlar listelenir, tahmin notu kalır', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok(report())))
    render(<App />)
    const top = await screen.findByTestId('top-events')
    expect(top.querySelector('a')).toHaveAttribute('href', '#/event/1')
    expect(top).toHaveTextContent('80/100')
    expect(screen.getByTestId('category-counts')).toHaveTextContent(/Makro\s*1/)
    expect(screen.getByTestId('verification-counts')).toHaveTextContent(/Bağımsız kaynaklarla teyit edildi\s*1/)
    expect(screen.getByText(/fiyat tahmini değildir/)).toBeInTheDocument()
  })

  it('DEMO görünürken uyarı bandı kalır', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok(report({
      is_demo: true, executive_summary: 'DEMO VERİSİ — gerçek haber değildir. 1 olay', events: [ev({ is_demo: true })],
    }))))
    render(<App />)
    expect(await screen.findByRole('note')).toHaveTextContent('DEMO VERİSİ')
    expect(screen.getByText(/^DEMO VERİSİ —/)).toBeInTheDocument()
  })
})

describe('M8.3: haftalık rapor düzeni', () => {
  const follows = (a: Element, b: Element) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0

  it('sıra DEMO bandı → dönem → filtreler (açık) → yönetici özeti → olaylar', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok(report({ is_demo: true, events: [ev({ is_demo: true })] }))))
    render(<App />)
    const period = await screen.findByTestId('period')
    const order = [
      screen.getByRole('note'),
      period,
      screen.getByRole('form', { name: 'Filtreler' }),
      screen.getByRole('heading', { name: 'Yönetici özeti' }),
      document.querySelector('.card')!,
    ]
    order.slice(1).forEach((el, i) => expect(follows(order[i], el)).toBe(true))
    expect(screen.getByLabelText('Başlangıç')).toBeVisible() // filtreler katlanmaz
    expect(document.querySelector('.filters details')).toBeNull()
  })

  it('kart başlığında puanın erişilebilir adı tahmin olmadığını söyler; doğrulama rozeti başlık satırında', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(ok(report())))
    render(<App />)
    await screen.findByTestId('top-events')
    const head = document.querySelector<HTMLElement>('.card .card-head')!
    expect(within(head).getByRole('img', { name: 'Önem puanı 80/100 (Yüksek), fiyat tahmini değil' })).toHaveTextContent('80')
    expect(head.querySelector('.v-corroborated')).not.toBeNull()
    expect(document.querySelector('.card .card-tags .v-corroborated')).toBeNull()
    const meta = document.querySelector('.card dl.meta-list')!
    expect([...meta.querySelectorAll('dt')].map((d) => d.textContent)).toEqual([
      'Olay tarihi:', 'Yayın:', 'Kaynak sayısı:', 'Kaynağın son alınma zamanı:',
    ])
    expect(meta).toHaveTextContent('Kaynak sayısı: 2')
  })
})
