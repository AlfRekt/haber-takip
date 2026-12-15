import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { CONGRESS_NOTICE } from './labels'
import { parseRoute } from './route'
import type { CongressReviewItem, CongressReviewPage, CongressTrade, CongressTradePage } from './types'

// M5.4 — DEMO: üye, varlık ve belge numaraları kurgusaldır.
const trade = (over: Partial<CongressTrade> = {}): CongressTrade => ({
  id: 1, chamber: 'house', member_name: 'Demo Alpha', state_district: 'ZZ01', asset_name_raw: 'DEMO Widgets Inc. (DWGT) [ST]',
  ticker: 'DWGT', asset_type_code: 'ST', transaction_type_raw: 'S (partial)', transaction_type: 'partial_sale',
  transaction_date: '2026-03-01', notified_date: '2026-03-04', filed_date: '2026-04-10',
  amount_range_label: 'Spouse/DC Over $1,000,000', owner_code_raw: null, owner: 'self', owner_inferred: true,
  description_raw: null, subholding_of_raw: null, source_doc_id: '20000001', document_url: 'https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/2026/20000001.pdf',
  retrieved_at: '2026-11-27T10:00:00', parsed_at: '2026-11-27T11:00:00', parse_status: 'parsed', parser_version: 'm5.3-3', ...over,
})

const pageOf = (items: CongressTrade[], total = items.length): CongressTradePage => ({ total, limit: 50, offset: 0, items, notice: 'x' })

const reviewItem: CongressReviewItem = {
  id: 9, chamber: 'house', member_name: 'Demo Gamma', state_district: 'ZZ02', source_doc_id: '9000003', filed_date: '2026-04-11',
  document_url: 'https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/2026/9000003.pdf', document_format: 'scanned_pdf',
  parse_status: 'failing', parse_notes: 'download_failed: 3 deneme başarısız', download_attempts: 3, parsed_at: null, trade_rows: 0,
}

function mockFetch(trades: CongressTradePage | 'error', review: CongressReviewItem[] = []) {
  const fn = vi.fn().mockImplementation(async (url: string) => {
    if (url.startsWith('/api/congress/trades')) {
      return trades === 'error'
        ? { ok: false, status: 500, json: async () => ({ detail: 'sunucu hatası' }) }
        : { ok: true, json: async () => trades }
    }
    if (url.startsWith('/api/congress/review')) {
      const offset = Number(new URL(url, 'http://x').searchParams.get('offset') ?? 0)
      const page: CongressReviewPage = { total: review.length, limit: 50, offset, items: review.slice(offset, offset + 50) }
      return { ok: true, json: async () => page }
    }
    return { ok: true, json: async () => [] }
  })
  vi.stubGlobal('fetch', fn)
  return fn
}

function open() {
  window.location.hash = '#/congress'
  render(<App />)
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Kongre İşlemleri ekranı', () => {
  it('route', () => {
    expect(parseRoute('#/congress')).toEqual({ page: 'congress' })
    expect(parseRoute('#/congressX')).toEqual({ page: 'list' })
  })

  it('shows the notice, two separate date columns and the verbatim amount label', async () => {
    mockFetch(pageOf([trade()]), [reviewItem])
    open()
    expect(screen.getByTestId('congress-notice')).toHaveTextContent(CONGRESS_NOTICE)
    expect(screen.getByTestId('congress-notice')).toHaveClass('banner', 'banner-warn')
    expect(await screen.findByText('Demo Alpha')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: 'İşlem tarihi' })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: 'Bildirim tarihi' })).toBeInTheDocument()
    expect(screen.getByTestId('tx-date')).toHaveTextContent('1 Mar 2026')
    expect(screen.getByTestId('filed-date')).toHaveTextContent('10 Nis 2026')
    expect(screen.getByTestId('amount').textContent).toBe('Spouse/DC Over $1,000,000')
    expect(screen.getByText('varsayım')).toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: 'Resmî PDF' })[0]).toHaveAttribute('href', trade().document_url)
    expect(await screen.findByText(/download_failed: 3 deneme/)).toBeInTheDocument()
    expect(screen.queryByText(/puan|en çok alınan|getiri/i)).toBeNull()
  })

  it('M8.1: the trade table sits in a focusable, labelled scroll region', async () => {
    mockFetch(pageOf([trade()]))
    open()
    const region = await screen.findByRole('region', { name: 'Kongre işlemleri tablosu' })
    expect(region).toHaveClass('table-scroll')
    expect(region).toHaveAttribute('tabindex', '0')
    expect(region.querySelector('table')).toContainElement(await screen.findByTestId('amount'))
  })

  it('empty state keeps the notice', async () => {
    mockFetch(pageOf([]))
    open()
    expect(await screen.findByText('Bu filtrelerle kayıtlı işlem yok.')).toBeInTheDocument()
    expect(await screen.findByText('Elle kontrol bekleyen belge yok.')).toBeInTheDocument()
    expect(screen.getByTestId('congress-notice')).toBeInTheDocument()
  })

  it('error state keeps the notice', async () => {
    mockFetch('error')
    open()
    expect(await screen.findByRole('alert')).toHaveTextContent('sunucu hatası')
    expect(screen.getByTestId('congress-notice')).toHaveTextContent(CONGRESS_NOTICE)
  })

  it('M8.4: date group header spans both date columns; table section widens; type cell stays plain text', async () => {
    mockFetch(pageOf([trade()]))
    open()
    await screen.findByText('Demo Alpha')
    const group = screen.getByRole('columnheader', { name: 'Tarihler (gecikme 45 güne kadar olabilir)' })
    expect(group).toHaveAttribute('colspan', '2')
    expect(group).toHaveAttribute('scope', 'colgroup')
    expect(screen.getByTestId('filed-date')).toHaveClass('filed')
    expect(screen.getByRole('columnheader', { name: 'Bildirim tarihi' })).toHaveClass('filed')
    expect(screen.getByRole('region', { name: 'Kongre işlemleri tablosu' }).parentElement).toHaveClass('wide')
    expect(screen.getByText('(S (partial))').closest('td')!.querySelector('svg, img, [class*="buy"], [class*="sell"]')).toBeNull()
  })

  it('M8.4: empty states use the .empty status pattern; review rows are a dl with the PDF link on its own line', async () => {
    mockFetch(pageOf([]))
    open()
    expect(await screen.findByText('Bu filtrelerle kayıtlı işlem yok.')).toHaveAttribute('role', 'status')
    expect(await screen.findByText('Elle kontrol bekleyen belge yok.')).toHaveClass('empty')
  })

  it('M8.4: review row fields', async () => {
    mockFetch(pageOf([]), [reviewItem])
    open()
    const list = await screen.findByTestId('review-list')
    const terms = [...list.querySelectorAll('dt')].map((d) => d.textContent)
    expect(terms).toEqual(['Belge', 'Bildirim', 'Durum', 'Kaydedilen satır'])
    expect(list.querySelector('dd')).toHaveTextContent('9000003')
    expect(screen.getByRole('link', { name: 'Resmî PDF' }).parentElement!.tagName).toBe('P')
  })

  it('filters go to the query; invalid date range is not sent', async () => {
    const fn = mockFetch(pageOf([trade()]))
    open()
    await screen.findByText('Demo Alpha')
    fireEvent.change(screen.getByLabelText('Sembol'), { target: { value: 'dwgt' } })
    await waitFor(() => expect(fn.mock.calls.some(([u]) => String(u).includes('ticker=dwgt'))).toBe(true))
    const before = fn.mock.calls.length
    fireEvent.change(screen.getByLabelText('İşlem tarihi (başlangıç)'), { target: { value: '2026-05-01' } })
    fireEvent.change(screen.getByLabelText('İşlem tarihi (bitiş)'), { target: { value: '2026-04-01' } })
    expect(await screen.findByRole('alert')).toHaveTextContent('İşlem tarihi')
    expect(fn.mock.calls.slice(before).some(([u]) => String(u).includes('tx_to=2026-04-01'))).toBe(false)
  })

  it('M10.34: manual review list is paged (50 per page), not rendered all at once', async () => {
    const many = Array.from({ length: 120 }, (_, i) => ({ ...reviewItem, id: i + 1, source_doc_id: String(9000100 + i) }))
    const fn = mockFetch(pageOf([]), many)
    open()
    const list = await screen.findByTestId('review-list')
    expect(list.querySelectorAll('li')).toHaveLength(50)
    expect(screen.getByText('120 belgeden 1–50 gösteriliyor (bildirim tarihine göre, en yeni önce).')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Önceki belgeler' })).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: 'Sonraki belgeler' }))
    expect(await screen.findByText('120 belgeden 51–100 gösteriliyor (bildirim tarihine göre, en yeni önce).')).toBeInTheDocument()
    expect(fn.mock.calls.some(([u]) => String(u) === '/api/congress/review?limit=50&offset=50')).toBe(true)
    fireEvent.click(screen.getByRole('button', { name: 'Sonraki belgeler' }))
    expect(await screen.findByText('120 belgeden 101–120 gösteriliyor (bildirim tarihine göre, en yeni önce).')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Sonraki belgeler' })).toBeDisabled()
  })
})
