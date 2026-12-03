import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { unitWarning } from './labels'
import type { SourceStatus, UnitStatus, WeeklyReport } from './types'

// M10.13: per-feed warnings for multi-feed sources. Fictional DEMO fixture data.
const report: WeeklyReport = { is_demo: false, generated_at: '2026-01-01T00:00:00', executive_summary: 'Özet', events: [], available_companies: [], filters_applied: false }

const unit = (key: string, status: string, n = 0, last: string | null = '2026-12-01T09:00:00', message = ''): UnitStatus =>
  ({ key, status, items: status === 'ok' ? 5 : 0, message, consecutive_problems: n, last_ok_at: last })

const rss = (units: UnitStatus[] | null): SourceStatus => ({
  name: 'official_rss', display_name: 'Resmî duyuru akışları', configured: true, config_hint: null,
  terms_url: 'https://www.sec.gov/', min_run_interval_minutes: 60,
  last_run: { status: 'partial', started_at: '2026-12-03T09:00:00', finished_at: '2026-12-03T09:00:00', fetched: 40, new_raw: 0, new_events: 0, attached: 0, duplicates: 40, skipped: 0, message: '' } as SourceStatus['last_run'],
  freshness: 'fresh', stale_after_hours: 48, last_success_at: '2026-12-03T09:00:00', last_error_at: null, last_error_message: null, units,
})

function setup(list: SourceStatus[]) {
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async (url: string) => ({
    ok: true, status: 200, json: async () => (url.startsWith('/api/sources/status') ? list : report),
  })))
  render(<App />)
}

afterEach(() => vi.unstubAllGlobals())

describe('akış düzeyinde uyarılar (M10.13)', () => {
  it('boş ve hatalı akışlar ayrı uyarı alır; sorunsuz akış uyarı almaz', async () => {
    setup([rss([unit('nvidia_newsroom', 'ok'), unit('fed_monetary', 'empty', 3), unit('amd_ir', 'error', 1, null, 'HTTP 404')])])
    const warnings = await screen.findAllByTestId('unit-warning')
    expect(warnings).toHaveLength(2)
    expect(warnings[0]).toHaveTextContent('"fed_monetary" akışı 3 çalıştırmadır üst üste boş döndü')
    expect(warnings[1]).toHaveTextContent('"amd_ir" akışı son çalıştırmada okunamadı; kayıtlı geçmişte başarılı okuma yok. Ayrıntı: HTTP 404')
    expect(screen.getByTestId('unit-summary')).toHaveTextContent('Akışlar: 1/3 sorunsuz')
    expect(screen.getByText(/2 akışta sorun/)).toBeInTheDocument()
  })

  it('akış bilgisi olmayan (eski) çalıştırmalarda hiçbir şey gösterilmez', async () => {
    setup([rss(null)])
    await screen.findByText('Veri kaynakları ve durumları')
    expect(screen.queryByTestId('unit-summary')).toBeNull()
    expect(screen.queryByTestId('unit-warning')).toBeNull()
  })

  it('sorunsuz akış için uyarı metni yok', () => {
    expect(unitWarning(unit('x', 'ok'))).toBeNull()
  })
})
