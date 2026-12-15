import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import EventCongressPanel, { EVENT_CONGRESS_NOTE } from './EventCongressPanel'
import { CONGRESS_NOTICE } from './labels'
import { parseRoute } from './route'
import type { EventCongressTradePage } from './types'

// M5.5 — DEMO: üye, varlık ve belge numaraları kurgusaldır.
const row = {
  id: 1, chamber: 'house', member_name: 'Demo Alpha', state_district: 'ZZ01', asset_name_raw: 'DEMO Chips Corp (NVDA) [ST]',
  ticker: 'NVDA', asset_type_code: 'ST', transaction_type_raw: 'P', transaction_type: 'purchase',
  transaction_date: '2026-03-01', notified_date: '2026-03-04', filed_date: '2026-04-10',
  amount_range_label: 'Spouse/DC Over $1,000,000', owner_code_raw: null, owner: 'self', owner_inferred: true,
  description_raw: null, subholding_of_raw: null, source_doc_id: '20000101', document_url: 'https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/2026/20000101.pdf',
  retrieved_at: '2026-11-27T10:00:00', parsed_at: '2026-11-27T11:00:00', parse_status: 'parsed', parser_version: 'm5.3-3',
  match: 'ticker' as const, matched_ticker: 'NVDA',
}

const pageOf = (over: Partial<EventCongressTradePage> = {}): EventCongressTradePage => ({
  event_id: 7, event_tickers: ['NVDA'], ticker_basis: 'watchlist_canonical_name', no_ticker_reason: null,
  total: 1, limit: 20, offset: 0, items: [row], notice: 'x', ...over,
})

function mock(page: EventCongressTradePage) {
  const fn = vi.fn().mockResolvedValue({ ok: true, json: async () => page })
  vi.stubGlobal('fetch', fn)
  return fn
}

function openPanel() {
  render(<EventCongressPanel eventId={7} />)
  const section = screen.getByTestId('event-congress') as HTMLDetailsElement
  section.open = true
  fireEvent(section, new Event('toggle'))
  return section
}

it('M5.6: shows where the stored ticker came from', async () => {
  mock(pageOf({ ticker_basis: 'event_tickers', ticker_sources: [{ ticker: 'NVDA', basis: 'finnhub_symbol' }] }))
  openPanel()
  expect(await screen.findByText(/Sembol kaynağı: Finnhub sorgu sembolü/)).toBeTruthy()
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Olay detayı: ilgili Kongre bildirimleri', () => {
  it('collapsible section with notice, note, verbatim rows and a ticker-filtered link', async () => {
    const fn = mock(pageOf())
    render(<EventCongressPanel eventId={7} />)
    expect(fn).not.toHaveBeenCalled()  // collapsed: nothing fetched
    const section = screen.getByTestId('event-congress') as HTMLDetailsElement
    section.open = true
    fireEvent(section, new Event('toggle'))
    expect(section.tagName).toBe('DETAILS')
    expect(screen.getByText('İlgili kamu bildirimleri (ABD Kongresi)')).toBeInTheDocument()
    expect(screen.getByTestId('congress-notice')).toHaveTextContent(CONGRESS_NOTICE)
    expect(screen.getByText(EVENT_CONGRESS_NOTE)).toBeInTheDocument()
    expect(await screen.findByText('Demo Alpha')).toBeInTheDocument()
    expect(screen.getByTestId('amount').textContent).toBe('Spouse/DC Over $1,000,000')
    expect(screen.getByTestId('tx-date')).toHaveTextContent('1 Mar 2026')
    expect(screen.getByTestId('filed-date')).toHaveTextContent('10 Nis 2026')
    expect(screen.getByRole('link', { name: 'NVDA' })).toHaveAttribute('href', '#/congress?ticker=NVDA')
    expect(fn.mock.calls[0][0]).toContain('/api/congress/events/7/trades')
    expect(screen.queryByText(/olaydan önce|zamanlama|puan|toplam/i)).toBeNull()
  })

  it('empty state when the ticker has no disclosures', async () => {
    mock(pageOf({ items: [], total: 0 }))
    openPanel()
    expect(await screen.findByText('Bu sembolle eşleşen kamu bildirimi yok.')).toBeInTheDocument()
    expect(screen.getByTestId('congress-notice')).toBeInTheDocument()
  })

  it('event without a ticker shows the reason, no table', async () => {
    mock(pageOf({ event_tickers: [], items: [], total: 0, no_ticker_reason: 'DEMO neden' }))
    openPanel()
    expect(await screen.findByText(/Bu olay için sembol yok.*DEMO neden/)).toBeInTheDocument()
    expect(screen.queryByRole('table')).toBeNull()
  })

  it('congress route takes the ticker filter from the link', async () => {
    expect(parseRoute('#/congress?ticker=NVDA')).toEqual({ page: 'congress', ticker: 'NVDA' })
    expect(parseRoute("#/congress?ticker=A'B")).toEqual({ page: 'list' })
    const fn = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ total: 0, limit: 50, offset: 0, items: [], notice: 'x' }) })
    vi.stubGlobal('fetch', fn)
    window.location.hash = '#/congress?ticker=NVDA'
    render(<App />)
    expect(screen.getByLabelText('Sembol')).toHaveValue('NVDA')
    expect(fn.mock.calls.some(([u]) => String(u).includes('ticker=NVDA'))).toBe(true)
  })
})
