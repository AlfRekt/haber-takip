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
  },
  {
    name: 'eia', display_name: 'EIA Open Data', configured: false, config_hint: 'EIA_API_KEY ayarlanmadı.',
    terms_url: 'https://www.eia.gov/opendata/', min_run_interval_minutes: 60, last_run: null,
  },
]

function mockFetch() {
  return vi.fn().mockImplementation(async (url: string) => ({
    ok: true,
    json: async () => (url.startsWith('/api/sources/status') ? sources : report),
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
