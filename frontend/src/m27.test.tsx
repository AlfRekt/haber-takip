import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import type { EventDetail, EventSummary, Observation, WeeklyReport } from './types'

const baseObs: Observation = {
  series_id: 'WCESTUS1', period: '2026-10-02T00:00:00', units: 'MBBL', current_value: '424134', first_value: '424134',
  first_units: 'MBBL', first_seen_at: '2026-10-12T18:47:00', last_checked_at: '2026-10-12T19:10:00', last_changed_at: null,
  data_quality: 'ok', last_check_issue: null, revision_count: 0,
  source_ref: 'https://api.eia.gov/v2/petroleum/stoc/wstk/data/?frequency=weekly&data[0]=value&facets[series][]=WCESTUS1',
  revisions: [{ seq: 0, detected_at: '2026-10-12T18:47:00', value: '424134', units: 'MBBL', previous_value: null,
    previous_units: null, change_kind: 'initial', difference: null, data_quality: 'ok' }],
  derived_weekly_change: { value: '-3186', units: 'MBBL', vs_period: '2026-09-25T00:00:00',
    formula: '2026-10-02 güncel değeri − 2026-09-25 güncel değeri = 424134 − 427320' },
}

const revised: Observation = {
  ...baseObs, current_value: '424200', last_changed_at: '2026-10-13T09:00:00', revision_count: 1,
  revisions: [
    baseObs.revisions[0],
    { seq: 1, detected_at: '2026-10-13T09:00:00', value: '424200', units: 'MBBL', previous_value: '424134',
      previous_units: 'MBBL', change_kind: 'value', difference: '+66', data_quality: 'ok' },
  ],
}

const unitChanged: Observation = {
  ...baseObs, units: 'BBL', data_quality: 'unit_changed', revision_count: 1, derived_weekly_change: null,
  revisions: [
    baseObs.revisions[0],
    { seq: 1, detected_at: '2026-10-13T09:00:00', value: '424134', units: 'BBL', previous_value: '424134',
      previous_units: 'MBBL', change_kind: 'unit', difference: null, data_quality: 'unit_changed' },
  ],
}

const summary = (over: Partial<EventSummary> = {}): EventSummary => ({
  id: 1, title: 'EIA göstergesi: örnek', summary: 'özet', category: 'us_energy', event_type: 'energy_data',
  event_date: '2026-10-02T00:00:00', event_date_precision: 'date', published_at: null, companies: [], sectors: [],
  countries: [], importance_score: 0, verification_status: 'confirmed_by_primary_source', source_count: 1,
  is_demo: false, kind: 'indicator', revision_count: 0, ...over,
})

const detail = (obs: Observation | null, over: Partial<EventDetail> = {}): EventDetail => ({
  ...summary(), why_it_matters: '', market_impact: '', score_factors: [], verification_reason: 'gerekçe',
  verification_scope: 'document', observation: obs,
  sources: [{ id: 1, url: 'https://www.eia.gov/', publisher: 'EIA', published_at: null, first_seen_at: null,
    ingested_at: '2026-10-12T18:47:00', source_type: 'official_data', wire_origin: null, claim: null, contradicts: false,
    is_demo: false, provider: 'eia', published_at_estimated: true }],
  ...over,
})

function mockFetch(routes: Record<string, unknown>) {
  return vi.fn().mockImplementation(async (url: string) => {
    const key = Object.keys(routes).find((k) => url.startsWith(k))
    return { ok: true, json: async () => (key ? routes[key] : []) }
  })
}

async function open(d: EventDetail) {
  window.location.hash = '#/event/1'
  vi.stubGlobal('fetch', mockFetch({ '/api/events/1': d, '/api/sources/status': [] }))
  render(<App />)
  return screen.findByTestId('revision-section').catch(() => null)
}

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('revizyon geçmişi bölümü (M2.7)', () => {
  it('revizyon yoksa tablo göstermez; sade mesaj, ilk/güncel değer ve dönem görünür', async () => {
    const sec = (await open(detail(baseObs)))!
    expect(within(sec).getByTestId('no-revisions')).toHaveTextContent('Bu dönem için revizyon kaydedilmedi.')
    expect(within(sec).queryByTestId('revision-table')).toBeNull()
    expect(sec.textContent).toContain('Veri dönemi')
    expect(sec.textContent).toMatch(/İlk alınan değer424134 MBBL/)
    expect(sec.textContent).toMatch(/Güncel değer424134 MBBL/)
    expect(sec.textContent).toMatch(/2 Eki 2026/) // yalnızca tarih, saat yok
  })

  it('revizyon varsa ilk değer, güncel değer, değişim+birim ve tespit zamanı tablosunu gösterir', async () => {
    const sec = (await open(detail(revised)))!
    const table = within(sec).getByTestId('revision-table')
    expect(within(sec).queryByTestId('no-revisions')).toBeNull()
    expect(table.textContent).toContain('424134 MBBL') // önceki / ilk değer korunuyor
    expect(table.textContent).toContain('424200 MBBL') // yeni değer
    expect(table.textContent).toContain('+66 MBBL') // değişim ve birim
    expect(table.textContent).toContain('değer revize edildi')
    expect(table.textContent).toMatch(/13 Eki 2026/) // tespit zamanı
    expect(sec.textContent).toMatch(/İlk alınan değer424134 MBBL/)
    expect(sec.textContent).toMatch(/Güncel değer424200 MBBL/)
  })

  it('tespit zamanını yayın tarihi gibi sunmaz: yayın tarihi mevcut değil + açıklayıcı not', async () => {
    const sec = (await open(detail(revised)))!
    expect(sec.textContent).toContain('Tespit zamanı, revizyonun yayın tarihi değildir')
    expect(sec.textContent).toContain('farklı sonuç üretebilir')
    expect(screen.getAllByText(/Yayın tarihi mevcut değil/).length).toBeGreaterThan(0)
    // M8.5: event date and first publication are separate meta items; read both
    const header = Array.from(document.querySelectorAll('article .meta .muted')).slice(0, 2).map((e) => e.textContent).join(' ')
    expect(header).toContain('İlk yayın: Yayın tarihi mevcut değil')
    expect(header).not.toContain('13 Eki') // revizyonun tespit zamanı başlıktaki yayın tarihine sızmaz
  })

  it('birim değişimini değer değişimi gibi göstermez: kalite uyarısı, fark yok', async () => {
    const sec = (await open(detail(unitChanged)))!
    expect(within(sec).getByRole('alert')).toHaveTextContent('Veri kalitesi uyarısı')
    const table = within(sec).getByTestId('revision-table')
    expect(table.textContent).toContain('karşılaştırılamaz (birim değişti)')
    expect(table.textContent).toContain('yalnızca birim değişti')
    expect(table.textContent).not.toMatch(/[+-]\d+ (M?BBL)/) // sayısal fark gösterilmedi
    expect(within(sec).queryByTestId('derived-change')).toBeNull()
  })

  it('türetilmiş haftalık değişimi kaynak değerinden ayrı ve etiketli gösterir', async () => {
    const sec = (await open(detail(revised)))!
    const d = within(sec).getByTestId('derived-change')
    expect(d.textContent).toContain('türetilmiş')
    expect(d.textContent).toContain('-3186 MBBL')
    expect(d.textContent).toContain('424134 − 427320')
  })

  it('eksik birim ve geçersiz değer sorunlarını açıkça söyler, birim uydurmaz', async () => {
    const o: Observation = { ...baseObs, units: null, first_units: null, last_check_issue: 'unit_missing' }
    const sec = (await open(detail(o)))!
    expect(sec.textContent).toContain('birim uydurulmadı')
    expect(sec.textContent).toContain('424134 (birim belirtilmemiş)')
  })

  it('gözlemi olmayan kayıtta bölüm hiç görünmez', async () => {
    window.location.hash = '#/event/1'
    vi.stubGlobal('fetch', mockFetch({ '/api/events/1': detail(null, { kind: 'event' }), '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText(/Kaynaklar/)
    expect(screen.queryByTestId('revision-section')).toBeNull()
  })

  it('kaynak referansı anahtar içermez ve kaynak/dönem bilgisini gösterir', async () => {
    const sec = (await open(detail(baseObs)))!
    expect(sec.textContent).toContain('WCESTUS1')
    expect(sec.textContent).toContain('anahtar gerekir')
    expect(sec.textContent).not.toContain('api_key')
  })
})

describe('liste rozeti', () => {
  const report = (events: EventSummary[]): WeeklyReport => ({
    is_demo: false, generated_at: '2026-10-13T00:00:00', executive_summary: 'Özet', events,
    available_companies: [], filters_applied: false,
  })

  it('revize edilmiş gösterge için "Revize edildi (N)" rozeti; revizyonsuzda yok', async () => {
    vi.stubGlobal('fetch', mockFetch({ '/api/report/weekly': report([
      summary({ id: 1, title: 'Revize', revision_count: 2 }), summary({ id: 2, title: 'Temiz', revision_count: 0 }),
    ]), '/api/sources/status': [] }))
    render(<App />)
    await screen.findByText('Revize')
    expect(screen.getAllByText('Revize edildi (2)')).toHaveLength(1)
    expect(screen.queryByText(/Revize edildi \(0\)/)).toBeNull()
  })
})
