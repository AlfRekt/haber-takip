import { render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { parseRoute } from './route'
import type { WeeklyReport } from './types'

const report: WeeklyReport = {
  is_demo: true,
  generated_at: '2026-01-01T00:00:00',
  executive_summary: 'DEMO VERİSİ — gerçek haber değildir. 1 olay izleniyor.',
  events: [
    {
      id: 1, title: '[DEMO] Örnek olay', summary: 'özet', category: 'macro', event_type: 'x',
      event_date: '2026-01-01T00:00:00', published_at: '2026-01-01T00:00:00',
      companies: [], sectors: [], countries: [], importance_score: 71.4,
      verification_status: 'single_source', source_count: 3, is_demo: true,
    },
  ],
}

afterEach(() => vi.restoreAllMocks())

describe('parseRoute', () => {
  it('çözümler', () => {
    expect(parseRoute('')).toEqual({ page: 'list' })
    expect(parseRoute('#/event/12')).toEqual({ page: 'event', id: 12 })
    expect(parseRoute('#/event/abc')).toEqual({ page: 'list' })
  })
})

describe('olay listesi', () => {
  it('DEMO uyarısını ve doğrulama etiketini gösterir', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => report }))
    render(<App />)
    await waitFor(() => expect(screen.getByText(/Örnek olay/)).toBeInTheDocument())
    expect(screen.getByRole('note')).toHaveTextContent('DEMO VERİSİ')
    expect(screen.getByText('Tek kaynak')).toBeInTheDocument()
    expect(screen.getByText('71')).toBeInTheDocument()
  })

  it('API hatasını gösterir', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 500 }))
    render(<App />)
    await waitFor(() => expect(screen.getByText(/yüklenemedi/)).toBeInTheDocument())
  })
})
