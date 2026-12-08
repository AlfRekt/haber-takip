import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import PredictionTracking from './PredictionTracking'
import { parseRoute } from './route'
import type { PredictionOutcome, PredictionTracking as Tracking } from './types'

// KURGUSAL değerler (gerçek fiyat verisi değildir)
const row = (over: Partial<PredictionOutcome> = {}): PredictionOutcome => ({
  analysis_id: 5, item_index: 0, event_id: 327, event_title: 'Acme olayı', entity: 'NVIDIA Corp.', ticker: 'NVDA', direction: 'down',
  horizon: '1 hafta', predicted_at: '2026-12-01T14:00:00', due_date: '2026-12-08', status: 'resolved', reason: '',
  baseline_date: '2026-11-30', end_date: '2026-12-08', return_pct: -7.84, benchmark_return_pct: 1.2, hit: true, excess_hit: true,
  price_source: 'KURGUSAL', checked_at: '2026-12-09T09:00:00', ...over,
})
const body = (items: PredictionOutcome[], over: Partial<Tracking> = {}): Tracking => ({
  items, total: items.length, pending: 0, resolved: 1, untrackable: 0, no_data: 0, hits: 1, excess_hits: 1,
  by_horizon: { '1 hafta': { resolved: 1, hits: 1, excess_hits: 1 }, '1 ay': { resolved: 0, hits: 0, excess_hits: 0 }, '3 ay': { resolved: 0, hits: 0, excess_hits: 0 } },
  benchmark: 'SPY', last_checked_at: '2026-12-09T09:00:00', ...over,
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('M10.30 tahmin takibi ekranı', () => {
  it('#/predictions yönlendirmesi', () => {
    expect(parseRoute('#/predictions')).toEqual({ page: 'predictions' })
  })

  it('özet, sonuç ve izlenemeyen gerekçesi; yalnız GET', async () => {
    const f = vi.fn().mockResolvedValue({ ok: true, json: async () => body([
      row(),
      row({ analysis_id: 11, entity: 'ABD', ticker: null, status: 'untrackable', reason: 'izleme listesinde borsa sembolü yok',
        return_pct: null, benchmark_return_pct: null, hit: null, excess_hit: null }),
    ], { total: 2, untrackable: 1 }) })
    vi.stubGlobal('fetch', f)
    render(<PredictionTracking />)
    const rows = await screen.findAllByTestId('prediction-row')
    expect(f).toHaveBeenCalledTimes(1)
    expect(f.mock.calls[0][1]?.method ?? 'GET').toBe('GET')
    expect(screen.getByTestId('prediction-summary')).toHaveTextContent('tutan 1 / 1')
    expect(rows[0].textContent).toContain('NVDA: Düşüş (1 hafta)')
    expect(rows[0].textContent).toContain('-7,84%')
    expect(rows[0].textContent).toContain("Tuttu · SPY'ye göre tuttu")
    expect(rows[1].textContent).toContain('İzlenemez')
    expect(rows[1].textContent).toContain('borsa sembolü yok')
    expect(screen.getByRole('note')).toHaveTextContent('yatırım tavsiyesi değildir')
  })

  it('boş durum', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => body([], { resolved: 0, hits: 0, excess_hits: 0, last_checked_at: null }) }))
    render(<PredictionTracking />)
    expect(await screen.findByText(/Henüz takip edilen tahmin yok/)).toBeInTheDocument()
    expect(screen.getByText(/henüz yapılmadı/)).toBeInTheDocument()
  })
})
