import { fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import CongressTrades from './CongressTrades'
import type { CongressMovedTrade, CongressTopMembers } from './types'

// M10.31 — DEMO: üyeler, semboller ve değerler kurgusaldır.
const t = (over: Partial<CongressMovedTrade> = {}): CongressMovedTrade => ({
  id: 1, chamber: 'house', member_name: 'Demo Good', state_district: 'ZZ01', asset_name_raw: 'DEMO Up Inc. (DUPP) [ST]',
  ticker: 'DUPP', asset_type_code: 'ST', transaction_type_raw: 'P', transaction_type: 'purchase', transaction_date: '2026-03-02',
  notified_date: null, filed_date: '2026-05-01', amount_range_label: '$1,001 - $15,000', owner_code_raw: null, owner: 'self',
  owner_inferred: true, description_raw: null, subholding_of_raw: null, source_doc_id: '30000002', document_url: 'https://disclosures-clerk.house.gov/x.pdf',
  retrieved_at: '2026-12-07T10:00:00', parsed_at: null, parse_status: 'parsed', parser_version: null,
  base_date: '2026-03-02', end_date: '2026-05-29', return_pct: 61.0, benchmark_return_pct: 2.0, relative_pct: 59.0, score_pct: 59.0, ...over,
})

const top: CongressTopMembers = {
  members: [
    { rank: 1, member_name: 'Demo Good', chamber: 'house', state_district: 'ZZ01', scored_trades: 12, total_trades: 2, avg_score_pct: 30.5,
      hit_rate: 1, trades: [t(), t({ id: 2, filed_date: '2026-04-01', asset_type_code: 'OP', score_pct: null, return_pct: null })] },
    { rank: 2, member_name: 'Demo Bad', chamber: 'house', state_district: 'ZZ02', scored_trades: 10, total_trades: 1, avg_score_pct: -12,
      hit_rate: 0.2, trades: [t({ id: 3, member_name: 'Demo Bad', score_pct: -12 })] },
  ],
  horizon_days: 90, min_trades: 10, benchmark: 'SPY', eligible_members: 2, period_from: '2026-03-02', period_to: '2026-03-02',
  price_rows: 450, prices_fetched_at: '2026-12-07T10:00:00', notice: 'Bu sıralama KÂR DEĞİLDİR.', method: 'Yöntem metni.',
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

function mock(body: CongressTopMembers) {
  const fn = vi.fn().mockImplementation(async (url: string) => {
    if (url.startsWith('/api/congress/top-members')) return { ok: true, json: async () => body }
    if (url.startsWith('/api/congress/trades')) return { ok: true, json: async () => ({ total: 0, limit: 50, offset: 0, items: [], notice: 'x' }) }
    if (url.startsWith('/api/congress/review')) return { ok: true, json: async () => ({ total: 0, limit: 50, offset: 0, items: [] }) }
    return { ok: true, json: async () => [] }
  })
  vi.stubGlobal('fetch', fn)
  return fn
}

describe('M10.31 Kongre: ilk 10 üye görünümü', () => {
  it('varsayılan görünüm değişmedi; düğmeyle sıralama yüklenir', async () => {
    const fn = mock(top)
    render(<CongressTrades />)
    await screen.findByText('Bu filtrelerle kayıtlı işlem yok.')
    expect(fn.mock.calls.some(([u]) => String(u).startsWith('/api/congress/top-members'))).toBe(false)
    fireEvent.click(screen.getByRole('button', { name: /İlk 10 üye/ }))
    const members = await screen.findAllByTestId('top-member')
    expect(members.map((m) => m.querySelector('summary strong')?.textContent)).toEqual(['1. Demo Good', '2. Demo Bad'])
    expect(members[0].textContent).toContain('+30,50%')
    expect(members[0].textContent).toContain('isabet %100')
    const dates = within(members[0]).getAllByTestId('filed-date').map((d) => d.textContent)
    expect(dates.length).toBe(2)
    expect(within(members[0]).getAllByTestId('top-trade')[1].textContent).toContain('puanlanmadı')
    expect(screen.getByTestId('top-notice')).toHaveTextContent('KÂR DEĞİLDİR')
  })

  it('fiyat yoksa boş durum ve komut ipucu', async () => {
    mock({ ...top, members: [], eligible_members: 0, price_rows: 0, prices_fetched_at: null })
    render(<CongressTrades />)
    fireEvent.click(screen.getByRole('button', { name: /İlk 10 üye/ }))
    expect(await screen.findByText(/fiyatlar henüz alınmadı/)).toBeInTheDocument()
  })
})
