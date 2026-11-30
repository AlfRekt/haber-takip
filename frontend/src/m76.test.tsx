import { render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import EventDetail from './EventDetail'
import type { EventDetail as Detail } from './types'

// Kurgusal DEMO verisi
const detail = (over: Partial<Detail> = {}): Detail => ({
  id: 183, title: 'DEMO aynı haber başlığı', summary: 'DEMO özet', category: 'tech_us', event_type: 'x',
  event_date: '2026-03-14T00:00:00', published_at: '2026-03-14T00:00:00', companies: [], sectors: [], countries: [],
  importance_score: 40, verification_status: 'single_source', source_count: 2, is_demo: true,
  why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe', related_suggestions: [], sources: [],
  ...over,
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.history.replaceState(null, '', '#/')
})

describe('birleştirilmiş olay notu (M7.3 redirected_from)', () => {
  it('eski kayıt açılınca not gösterir ve adresi hedef olaya çevirir', async () => {
    window.history.replaceState(null, '', '#/event/186')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => detail({ redirected_from: 186 }) }))
    render(<EventDetail id={186} />)
    const note = await screen.findByTestId('merged-notice')
    expect(note).toHaveTextContent('#186')
    expect(note).toHaveTextContent('#183')
    expect(note).toHaveTextContent(/hiçbiri silinmedi/)
    await waitFor(() => expect(window.location.hash).toBe('#/event/183'))
  })

  it('doğrudan açılan olayda not yok, adres değişmez', async () => {
    window.history.replaceState(null, '', '#/event/183')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => detail({ redirected_from: null }) }))
    render(<EventDetail id={183} />)
    await screen.findByText('DEMO aynı haber başlığı', { exact: false })
    expect(screen.queryByTestId('merged-notice')).toBeNull()
    expect(window.location.hash).toBe('#/event/183')
  })
})
