import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { TradeTable } from './CongressTrades'
import type { CongressTrade } from './types'

// M10.41 — DEMO: üye, varlık, hesap ve belge numaraları kurgusaldır.
const t = (over: Partial<CongressTrade> = {}): CongressTrade => ({
  id: 1, chamber: 'house', member_name: 'Demo Alpha', state_district: 'ZZ01', asset_name_raw: 'DEMO Widgets Inc. (DWGT) [ST]',
  ticker: 'DWGT', asset_type_code: 'ST', transaction_type_raw: 'P', transaction_type: 'purchase',
  transaction_date: '2026-03-01', notified_date: null, filed_date: '2026-04-10', amount_range_label: '$1,001 - $15,000',
  owner_code_raw: null, owner: 'self', owner_inferred: true, description_raw: null, subholding_of_raw: null,
  source_doc_id: '20000001', document_url: 'https://disclosures-clerk.house.gov/x.pdf', retrieved_at: '2026-11-27T10:00:00',
  parsed_at: null, parse_status: 'parsed', parser_version: null, ...over,
})

describe('M10.41 Kongre tablosu: Hesap sütunu', () => {
  it('hesap aynen gösterilir, tam metin title; boş/null → "—"', () => {
    render(<TradeTable items={[t({ subholding_of_raw: 'Demo Brokerage > IRA' }), t({ id: 2, subholding_of_raw: '' }), t({ id: 3 })]} />)
    expect(screen.getByRole('columnheader', { name: 'Hesap' })).toBeInTheDocument()
    const cells = screen.getAllByTestId('account')
    expect(cells.map((c) => c.textContent)).toEqual(['Demo Brokerage > IRA', '—', '—'])
    expect(cells[0]).toHaveAttribute('title', 'Demo Brokerage > IRA')
    expect(cells[1]).not.toHaveAttribute('title')
  })

  it('aynı işlem iki hesapta → iki ayrı satır, birleştirilmez', () => {
    render(<TradeTable items={[t({ subholding_of_raw: 'Demo Brokerage > IRA' }), t({ id: 2, subholding_of_raw: 'Demo Brokerage > Joint Account' })]} />)
    expect(screen.getAllByTestId('amount')).toHaveLength(2)
    expect(screen.getAllByTestId('account').map((c) => c.textContent)).toEqual(['Demo Brokerage > IRA', 'Demo Brokerage > Joint Account'])
  })
})
