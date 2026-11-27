import { render, screen, waitFor, fireEvent } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { EMPTY_FILTERS, filtersToQuery } from './api'
import App from './App'
import type { SourceStatus, WeeklyReport } from './types'

const report: WeeklyReport = {
  is_demo: false, generated_at: '2026-01-01T00:00:00', executive_summary: 'Özet', events: [],
  available_companies: [], filters_applied: false,
}

const sources: SourceStatus[] = [
  {
    name: 'sec_edgar', display_name: 'SEC EDGAR', configured: true, config_hint: null,
    terms_url: 'https://www.sec.gov/', min_run_interval_minutes: 15,
    last_run: { status: 'ok', finished_at: '2026-01-01T10:00:00', fetched: 3, new_events: 3, attached: 0, duplicates: 0, skipped: 0, message: '' },
    freshness: 'fresh', stale_after_hours: 48, last_success_at: '2026-01-01T10:00:00', last_error_at: null, last_error_message: null,
  },
  {
    name: 'eia', display_name: 'EIA Open Data', configured: false, config_hint: 'EIA_API_KEY ayarlanmadı.',
    terms_url: 'https://www.eia.gov/opendata/', min_run_interval_minutes: 60, last_run: null,
    freshness: 'disabled', stale_after_hours: 192, last_success_at: null, last_error_at: null, last_error_message: null,
  },
]

function mockFetch(list: SourceStatus[] = sources) {
  return vi.fn().mockImplementation(async (url: string) => ({
    ok: true,
    json: async () => (url.startsWith('/api/sources/status') ? list : report),
  }))
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('veri türü filtresi', () => {
  it('canlı/demo seçimini API sorgusuna çevirir', () => {
    expect(filtersToQuery({ ...EMPTY_FILTERS, data: 'live' })).toBe('demo=false')
    expect(filtersToQuery({ ...EMPTY_FILTERS, data: 'demo' })).toBe('demo=true')
    expect(filtersToQuery(EMPTY_FILTERS)).toBe('')
  })

  it('arayüzde "Canlı kaynaklar" seçimi demo=false ile istek atar', async () => {
    const f = mockFetch()
    vi.stubGlobal('fetch', f)
    render(<App />)
    await screen.findByText('Özet')
    fireEvent.change(screen.getByLabelText('Veri'), { target: { value: 'live' } })
    await waitFor(() => expect(f).toHaveBeenCalledWith('/api/report/weekly?demo=false'))
  })
})

describe('kaynak durum paneli', () => {
  it('yapılandırılmış ve devre dışı kaynakları gösterir, anahtar göstermez', async () => {
    vi.stubGlobal('fetch', mockFetch())
    render(<App />)
    expect(await screen.findByText('Veri kaynakları ve durumları')).toBeInTheDocument()
    expect(screen.getByText(/EIA_API_KEY ayarlanmadı/)).toBeInTheDocument()
    expect(screen.getByText(/yeni kayıt 3/)).toBeInTheDocument()
    expect(screen.getByText(/GDELT Project/)).toBeInTheDocument()
  })

  it('durum API\'si başarısız olursa paneli sessizce gizler, rapor yine görünür', async () => {
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) =>
      url.startsWith('/api/sources/status') ? { ok: false, status: 500, json: async () => ({}) } : { ok: true, json: async () => report }))
    render(<App />)
    await screen.findByText('Özet')
    expect(screen.queryByText('Veri kaynakları ve durumları')).not.toBeInTheDocument()
  })
})

describe('kaynak güncellik uyarıları (M4.2)', () => {
  const base = sources[0]
  const list: SourceStatus[] = [
    { ...base, name: 'sec_edgar', display_name: 'SEC EDGAR', freshness: 'stale', last_success_at: '2026-01-01T10:00:00' },
    { ...base, name: 'eia', display_name: 'EIA', freshness: 'failing', last_error_at: '2026-01-03T09:00:00', last_error_message: 'istek sınırı aşıldı' },
    { ...base, name: 'official_rss', display_name: 'Resmî akışlar', freshness: 'never_run', last_run: null, last_success_at: null },
    { ...base, name: 'finnhub', display_name: 'Finnhub', freshness: 'fresh' },
    { ...sources[1] },
  ]

  it('bayat, hatalı ve hiç çalışmamış kaynaklar için Türkçe uyarı gösterir; güncel ve kapalı kaynakta uyarı yok', async () => {
    vi.stubGlobal('fetch', mockFetch(list))
    render(<App />)
    expect(await screen.findByText(/3 kaynakta güncellik uyarısı/)).toBeInTheDocument()
    expect(screen.getByText(/Bayat veri: son başarılı alınma .*48 saatlik eşik aşıldı/)).toBeInTheDocument()
    expect(screen.getByText(/Son toplama denemesi başarısız .*: istek sınırı aşıldı/)).toBeInTheDocument()
    expect(screen.getByText(/henüz hiç veri alınmadı/)).toBeInTheDocument()
    expect(document.querySelectorAll('div.source-warning')).toHaveLength(3) // fresh + disabled: uyarı yok
  })

  it('alınma zamanını yayım tarihinden açıkça ayırır', async () => {
    vi.stubGlobal('fetch', mockFetch(list))
    render(<App />)
    expect(await screen.findByText(/son alınma zamanıdır; haberlerin yayım tarihi değildir/)).toBeInTheDocument()
  })

  it('uyarı yoksa özet satırında uyarı sayısı görünmez', async () => {
    vi.stubGlobal('fetch', mockFetch())
    render(<App />)
    await screen.findByText('Veri kaynakları ve durumları')
    expect(screen.queryByText(/güncellik uyarısı/)).not.toBeInTheDocument()
  })
})
