import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { IMPORTANCE_HIGH_MIN, IMPORTANCE_MEDIUM_MIN, TONE_HINT, eventTone, importanceLevel } from './labels'
import type { EventDetail, EventSummary, WeeklyReport } from './types'

// M8.6: event-type tone, importance scale, legend. Fictional DEMO fixtures.
const ev = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'DEMO olay', summary: 'özet', category: 'us_tech', event_type: 'legal_regulatory',
  event_date: '2026-10-12T14:30:00', published_at: '2026-10-12T14:30:00', companies: [], sectors: [], countries: [],
  importance_score: 60, verification_status: 'single_source', source_count: 1, is_demo: true, kind: 'event', ...over,
})

const report = (events: EventSummary[]): WeeklyReport => ({
  is_demo: true, generated_at: '2026-10-15T00:00:00', executive_summary: 'DEMO özet.', events,
  available_companies: [], filters_applied: false, period_start: '2026-10-09', period_end: '2026-10-15', period_default: true,
  top_events: [{ id: 1, title: 'DEMO olay', category: 'us_tech', importance_score: 45, verification_status: 'single_source' }],
  category_counts: {}, verification_counts: { confirmed_by_primary_source: 0, corroborated: 0, single_source: 1, disputed: 0, unverified: 0 },
})

function mockFetch(routes: Record<string, unknown>) {
  return vi.fn().mockImplementation(async (url: string) => {
    const key = Object.keys(routes).find((k) => url.startsWith(k))
    return { ok: true, json: async () => (key ? routes[key] : []) }
  })
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('M8.6 eşleme ve eşikler', () => {
  it('olay türü tonu: olumsuz, olumlu, nötr ve olay dışı kayıtlar', () => {
    for (const t of ['legal_regulatory', 'bankruptcy', 'auditor_change', 'non_reliance', 'impairment', 'restructuring', 'cyber_incident', 'export_control'])
      expect(eventTone(t)).toBe('negative')
    for (const t of ['m_and_a', 'investment', 'product_tech', 'partnership_deal', 'material_agreement', 'dividend'])
      expect(eventTone(t)).toBe('positive')
    for (const t of ['earnings', 'macro_policy', 'management_change', 'scheduled_event', '', 'lawsuit', undefined, null])
      expect(eventTone(t)).toBeNull()
    expect(eventTone('bankruptcy', 'document')).toBeNull()
    expect(eventTone('dividend', 'indicator')).toBeNull()
    expect(eventTone('bankruptcy', undefined)).toBe('negative') // eski yanıtlar olay sayılır
  })

  it('önem eşikleri: <40 Düşük, 40–54 Orta, ≥55 Yüksek (yuvarlanmış puana göre)', () => {
    expect([IMPORTANCE_MEDIUM_MIN, IMPORTANCE_HIGH_MIN]).toEqual([40, 55])
    expect(importanceLevel(0)).toBe('low')
    expect(importanceLevel(39.4)).toBe('low')
    expect(importanceLevel(39.5)).toBe('medium')
    expect(importanceLevel(54.4)).toBe('medium')
    expect(importanceLevel(54.5)).toBe('high')
    expect(importanceLevel(100)).toBe('high')
  })
})

describe('M8.6 arayüz', () => {
  it('kartta metinli ton rozeti, önem seviyesi metni ve erişilebilir ad; belge kartında ton ve puan yok', async () => {
    const events = [
      ev(),
      ev({ id: 2, title: 'DEMO yatırım', event_type: 'investment', importance_score: 30 }),
      ev({ id: 3, title: 'DEMO kazanç', event_type: 'earnings', importance_score: 47 }),
      ev({ id: 4, title: 'DEMO belge', event_type: 'bankruptcy', kind: 'document' }),
    ]
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report(events), '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText('DEMO yatırım')
    const cards = [...document.querySelectorAll<HTMLElement>('.cards > .card')]

    const neg = within(cards[0])
    expect(neg.getByText('Olumsuz gelişme türü')).toHaveAttribute('title', TONE_HINT)
    expect(neg.getByRole('img', { name: 'Önem puanı 60/100 (Yüksek), fiyat tahmini değil' })).toHaveTextContent('60')
    expect(cards[0]).toHaveTextContent('Önem: Yüksek')
    expect(cards[0]).toHaveClass('tone-negative', 'card-high')

    expect(within(cards[1]).getByText('Olumlu gelişme türü')).toBeInTheDocument()
    expect(cards[1]).toHaveTextContent('Önem: Düşük')
    expect(cards[1]).toHaveClass('tone-positive')
    expect(cards[1]).not.toHaveClass('card-high')

    expect(cards[2].querySelector('[data-testid="tone-badge"]')).toBeNull()
    expect(cards[2]).toHaveTextContent('Önem: Orta')
    expect(cards[2].className).toBe('card')

    expect(cards[3].querySelector('[data-testid="tone-badge"]')).toBeNull()
    expect(cards[3].querySelector('.score')).toBeNull()
    expect(cards[3].className).toBe('card')

    expect(within(screen.getByTestId('top-events')).getByText('Önem: Orta')).toBeInTheDocument()
    expect(document.body.textContent).not.toMatch(/Etki: (Düşük|Orta|Yüksek)/)
  })

  it('yönetici özeti altında lejant: anlamlar ve fiyat yönü tahmini olmadığı notu', async () => {
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([ev()]), '/api/sources/status': [] }))
    render(<App />)
    const legend = await screen.findByTestId('color-legend')
    expect(legend.closest('.exec')).not.toBeNull()
    expect(legend).toHaveTextContent('Olumsuz gelişme türü')
    expect(legend).toHaveTextContent('Olumlu gelişme türü')
    expect(legend).toHaveTextContent('Düşük <40')
    expect(legend).toHaveTextContent('Orta 40–54')
    expect(legend).toHaveTextContent('Yüksek ≥55')
    expect(legend).toHaveTextContent('Renkler olay türünü ve önem puanını gösterir; fiyat yönü tahmini değildir.')
  })

  it('olay detayında ton rozeti ve önem başlığı aynı ölçeği kullanır', async () => {
    const d: EventDetail = {
      ...ev({ event_type: 'dividend', importance_score: 41 }), why_it_matters: '', market_impact: '', score_factors: [],
      verification_reason: 'gerekçe', related_suggestions: [], sources: [],
    }
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1/analysis': null, '/api/events/1/congress': { trades: [] }, '/api/events/1': d, '/api/sources/status': [] }))
    window.location.hash = '#/event/1'
    render(<App />)
    expect(await screen.findByText('Olumlu gelişme türü')).toHaveAttribute('title', TONE_HINT)
    const h = screen.getByRole('heading', { name: /Önem puanı/ })
    expect(h).toHaveTextContent('Önem puanı: 41/100 Önem: Orta')
    expect(h.querySelector('.imp-medium')).not.toBeNull()
  })
})
