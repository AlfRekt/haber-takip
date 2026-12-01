import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { EMPTY_FILTERS, filtersToQuery, validateFilters } from './api'
import App from './App'
import type { WeeklyReport } from './types'

const base: WeeklyReport = {
  is_demo: true,
  generated_at: '2026-01-01T00:00:00',
  executive_summary: 'DEMO VERİSİ — gerçek haber değildir.',
  events: [],
  available_companies: ['Demo Çip A.Ş.'],
  filters_applied: false,
}

const withEvent = (): WeeklyReport => ({
  ...base,
  events: [
    {
      id: 1, title: '[DEMO] Örnek olay', summary: 'özet', category: 'macro', event_type: 'x',
      event_date: '2026-01-01T00:00:00', published_at: '2026-01-01T00:00:00', companies: [],
      sectors: [], countries: [], importance_score: 80, verification_status: 'corroborated',
      source_count: 2, is_demo: true,
    },
  ],
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('filtre yardımcıları', () => {
  it('yalnızca dolu filtreleri sorguya yazar', () => {
    expect(filtersToQuery(EMPTY_FILTERS)).toBe('')
    const q = filtersToQuery({ ...EMPTY_FILTERS, level: 'high', company: 'Demo Çip A.Ş.', dateFrom: '2026-01-01' })
    expect(new URLSearchParams(q).get('level')).toBe('high')
    expect(new URLSearchParams(q).get('company')).toBe('Demo Çip A.Ş.')
    expect(new URLSearchParams(q).get('date_from')).toBe('2026-01-01')
  })

  it('ters tarih aralığını reddeder, eşit ve tek taraflı aralığı kabul eder', () => {
    expect(validateFilters({ ...EMPTY_FILTERS, dateFrom: '2026-02-10', dateTo: '2026-02-01' })).toMatch(/sonra olamaz/)
    expect(validateFilters({ ...EMPTY_FILTERS, dateFrom: '2026-02-01', dateTo: '2026-02-01' })).toBeNull()
    expect(validateFilters({ ...EMPTY_FILTERS, dateFrom: '2026-02-01' })).toBeNull()
  })
})

describe('filtre arayüzü', () => {
  it('önem filtresi API sorgusuna yansır', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => withEvent() })
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    await screen.findByText(/Örnek olay/)
    fireEvent.change(screen.getByLabelText('Önem'), { target: { value: 'high' } })
    await waitFor(() =>
      expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly?level=high'),
    )
  })

  it('boş sonuçta anlaşılır mesaj gösterir', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({ ok: true, json: async () => ({ ...base, filters_applied: true }) }),
    )
    render(<App />)
    // M8.5: the loading line is also role=status, so look the empty state up by text
    expect(await screen.findByText(/Seçilen filtrelere uyan olay yok/)).toHaveAttribute('role', 'status')
  })

  it('geçersiz tarih aralığında uyarı gösterir ve o aralık için istek atmaz', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => withEvent() })
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    await screen.findByText(/Örnek olay/)
    const calls = fetchMock.mock.calls.length
    fireEvent.change(screen.getByLabelText('Başlangıç'), { target: { value: '2026-02-10' } })
    fireEvent.change(screen.getByLabelText('Bitiş'), { target: { value: '2026-02-01' } })
    expect(await screen.findByRole('alert')).toHaveTextContent('Başlangıç tarihi bitiş tarihinden sonra olamaz')
    expect(fetchMock.mock.calls.map((c) => c[0]).some((u: string) => u.includes('date_to=2026-02-01'))).toBe(false)
    expect(fetchMock.mock.calls.length).toBe(calls + 1) // yalnızca geçerli tek taraflı aralık (date_from) istendi
  })

  it('API hata mesajını (detail) gösterir', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({ ok: false, status: 422, json: async () => ({ detail: 'Geçersiz kategori: x' }) }),
    )
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Geçersiz kategori: x')
  })

  it('filtreleri temizle düğmesi sorguyu sıfırlar', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => withEvent() })
    vi.stubGlobal('fetch', fetchMock)
    render(<App />)
    await screen.findByText(/Örnek olay/)
    fireEvent.change(screen.getByLabelText('Önem'), { target: { value: 'low' } })
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly?level=low'))
    fireEvent.click(screen.getByText('Filtreleri temizle'))
    await waitFor(() => expect(fetchMock).toHaveBeenLastCalledWith('/api/report/weekly'))
  })
})
