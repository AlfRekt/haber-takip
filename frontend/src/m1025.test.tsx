import { render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import RevisionNotice from './RevisionNotice'
import type { RecentRevision } from './types'

const rev = (over: Partial<RecentRevision> = {}): RecentRevision => ({
  event_id: 7, provider: 'eia', series_id: 'WCESTUS1', series_title: 'ABD ham petrol stokları (SPR hariç)',
  period: '2026-11-27T00:00:00', detected_at: '2026-12-04T15:00:00', previous_value: '424134', value: '424000',
  previous_units: 'MBBL', units: 'MBBL', change_kind: 'value', difference: '-134', data_quality: 'ok', is_demo: false, ...over,
})

function stub(body: unknown, ok = true) {
  const f = vi.fn().mockImplementation(async () => ({ ok, status: ok ? 200 : 500, json: async () => body }))
  vi.stubGlobal('fetch', f)
  return f
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('M10.25 gösterge revizyon bildirimi', () => {
  it('revizyonu eski → yeni değer, birimli değişim, tespit zamanı ve gösterge bağlantısıyla gösterir', async () => {
    const f = stub([rev()])
    render(<RevisionNotice />)
    const box = await screen.findByTestId('revision-notice')
    expect(f).toHaveBeenCalledWith('/api/indicators/revisions?days=7')
    expect(box.textContent).toContain('Son 7 günde 1 gösterge değerinin')
    expect(box.textContent).toContain('yayın zamanı değildir')
    expect(box.textContent).toContain('424134 MBBL → 424000 MBBL (değişim: -134 MBBL)')
    expect(box.textContent).toMatch(/tespit: 4 Ara 2026/)
    expect(within(box).getByRole('link')).toHaveAttribute('href', '#/event/7')
  })

  it('birim değişiminde fark yerine uyarı; DEMO kayıt etiketlenir; bağlantısız kayıt düz metin', async () => {
    stub([rev({ event_id: null, is_demo: true, units: 'BBL', difference: null, change_kind: 'unit', data_quality: 'unit_changed' })])
    render(<RevisionNotice />)
    const box = await screen.findByTestId('revision-notice')
    expect(box.textContent).toContain('karşılaştırılamaz (birim değişti)')
    expect(box.textContent).toContain('Uyarı: birim değişti')
    expect(box.textContent).toContain('DEMO')
    expect(within(box).queryByRole('link')).toBeNull()
  })

  it('revizyon yoksa, yanıt beklenmedik biçimdeyse veya istek başarısızsa hiçbir şey göstermez', async () => {
    for (const [body, ok] of [[[], true], [{ events: [] }, true], [{ detail: 'x' }, false]] as const) {
      const f = stub(body, ok)
      const { unmount } = render(<RevisionNotice />)
      await waitFor(() => expect(f).toHaveBeenCalled())
      expect(screen.queryByTestId('revision-notice')).toBeNull()
      unmount()
    }
  })
})
