import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { EMPTY_FILTERS, filtersToQuery } from './api'
import App from './App'
import { VERIFICATION_HINTS, VERIFICATION_LABELS, fmtEventDate, fmtPublished } from './labels'
import type { EventDetail, EventSummary, WeeklyReport } from './types'

const base: EventSummary = {
  id: 1, title: 'Örnek kayıt', summary: 'özet', category: 'us_energy', event_type: 'energy_data',
  event_date: '2026-10-02T00:00:00', event_date_precision: 'date', published_at: null, companies: [], sectors: [],
  countries: [], importance_score: 0, verification_status: 'confirmed_by_primary_source', source_count: 1,
  is_demo: false, kind: 'indicator',
}

const report = (events: EventSummary[]): WeeklyReport => ({
  is_demo: false, generated_at: '2026-10-12T00:00:00', executive_summary: 'Özet metni', events,
  available_companies: [], filters_applied: false,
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

describe('tarih gösterimi (P0-4)', () => {
  it('yalnızca-tarih değerlerinde sahte saat göstermez', () => {
    const s = fmtEventDate('2026-08-26T00:00:00', 'date')
    expect(s).not.toMatch(/\d{1,2}:\d{2}/)
    expect(s).toMatch(/26/)
  })

  it('zaman damgalı değerlerde saati gösterir', () => {
    expect(fmtEventDate('2026-08-27T00:21:19', 'datetime')).toMatch(/\d{1,2}:\d{2}/)
    expect(fmtEventDate('2026-08-27T00:21:19')).toMatch(/\d{1,2}:\d{2}/)
  })

  it('yayın tarihi yoksa bunu açıkça söyler', () => {
    expect(fmtPublished(null)).toBe('Yayın tarihi mevcut değil')
    expect(fmtPublished(undefined)).toBe('Yayın tarihi mevcut değil')
    expect(fmtPublished('2026-08-27T00:21:19')).toMatch(/\d{1,2}:\d{2}/)
  })
})

describe('doğrulama etiketi (P0-3)', () => {
  it('"doğrulandı" demez; belge varlığını söyler ve açıklama içerir', () => {
    expect(VERIFICATION_LABELS.confirmed_by_primary_source).toBe('Resmî belge/veri mevcut')
    expect(VERIFICATION_LABELS.confirmed_by_primary_source).not.toMatch(/doğrulandı/i)
    expect(VERIFICATION_HINTS.confirmed_by_primary_source).toMatch(/doğrulamaz/)
  })
})

describe('kayıt türü (P0-5)', () => {
  it('kayıt türü seçimi API sorgusuna yansır', () => {
    expect(filtersToQuery(EMPTY_FILTERS)).toBe('')
    expect(filtersToQuery({ ...EMPTY_FILTERS, kind: 'document' })).toBe('kind=document')
    expect(filtersToQuery({ ...EMPTY_FILTERS, kind: 'all', data: 'live' })).toBe('demo=false&kind=all')
  })

  it('arayüzde gösterge kartı: puan yok, "olay değil" rozeti, yayın tarihi mevcut değil, sahte saat yok', async () => {
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([base]), '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText('Örnek kayıt')
    expect(screen.getByText('Gösterge (olay değil)')).toBeInTheDocument()
    expect(document.querySelector('.card .score')).toBeNull()
    const meta = document.querySelector('.card .meta-list')!.textContent!
    expect(meta).toContain('Veri dönemi')
    expect(meta).toContain('Yayın tarihi mevcut değil')
    expect(meta).not.toMatch(/\d{1,2}:\d{2}/)
    expect(screen.getByText('Resmî belge/veri mevcut')).toBeInTheDocument()
  })

  it('olay kartında puan gösterilir (kind alanı olmayan eski yanıtlar da olay sayılır)', async () => {
    const ev = { ...base, kind: undefined, importance_score: 55, event_type: 'lawsuit', event_date_precision: 'datetime' as const,
      published_at: '2026-10-02T10:00:00', verification_status: 'single_source' as const }
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([ev]), '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText('Örnek kayıt')
    expect(screen.getByText('55')).toBeInTheDocument()
    expect(screen.queryByText(/olay değil/)).toBeNull()
  })

  it('"Kayıt türü" seçimi belge listesini ister', async () => {
    const f = mockFetch({ '/api/report/weekly': report([]), '/api/sources/status': [] })
    vi.stubGlobal('fetch', f)
    render(<App />)
    await screen.findByText('Özet metni')
    fireEvent.change(screen.getByLabelText('Kayıt türü'), { target: { value: 'document' } })
    await waitFor(() => expect(f).toHaveBeenCalledWith('/api/report/weekly?kind=document'))
  })
})

describe('detay sayfası', () => {
  const detail = (over: Partial<EventDetail>): EventDetail => ({
    ...base, why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe metni',
    sources: [{
      id: 1, url: 'https://www.eia.gov/', publisher: 'EIA', published_at: null, first_seen_at: null,
      ingested_at: '2026-10-12T17:49:00', source_type: 'official_data', wire_origin: null, claim: null,
      contradicts: false, is_demo: false, provider: 'eia', published_at_estimated: true,
    }],
    ...over,
  })

  async function open(d: EventDetail) {
    window.location.hash = '#/event/1'
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': d, '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText(/Kaynaklar/)
  }

  it('gösterge: puan tablosu ve olay yorumu yok, "Veri noktası" başlığı, yayın tarihi mevcut değil, alınma zamanı ayrı', async () => {
    await open(detail({ verification_scope: 'document' }))
    expect(screen.queryByText(/Önem puanı/)).toBeNull()
    expect(screen.queryByText(/Neden önemli/)).toBeNull()
    expect(screen.queryByText(/Olası piyasa etkisi/)).toBeNull()
    expect(screen.getByText('Veri noktası')).toBeInTheDocument()
    expect(screen.getByText('Veri dönemi: 2 Eki 2026', { exact: false })).toBeInTheDocument()
    expect(screen.getAllByText(/Yayın tarihi mevcut değil/).length).toBeGreaterThan(0)
    expect(document.querySelector('.sources')!.textContent).toMatch(/Sisteme alınma/)
    expect(screen.getByTestId('verification-scope').textContent).toMatch(/belge doğrulaması/i)
  })

  it('belge + kural eşleşmeli haber: kapsam notu belgenin iddiayı doğrulamadığını söyler', async () => {
    await open(detail({ kind: 'event', verification_status: 'single_source', verification_scope: 'claim', has_primary_document: true }))
    expect(screen.getByTestId('verification-scope').textContent).toMatch(/doğrulamaz/)
    expect(screen.getByText(/Önem puanı/)).toBeInTheDocument()
  })

  it('GDELT ilk görülme zamanı yayın olarak değil, ayrı etiketle gösterilir', async () => {
    const d = detail({ kind: 'event' })
    d.sources[0] = { ...d.sources[0], provider: 'gdelt', first_seen_at: '2026-10-11T08:30:00' }
    await open(d)
    const txt = document.querySelector('.sources')!.textContent!
    expect(txt).toMatch(/Yayın: Yayın tarihi mevcut değil/)
    expect(txt).toMatch(/ilk görülme zamanı \(yayın değil\)/)
  })
})
