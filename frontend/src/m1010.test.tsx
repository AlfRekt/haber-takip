import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { parseRoute } from './route'
import type { MergeReviewItem, ReviewEvent } from './types'

// M10.10: merge review screen. All data below is fictional DEMO fixture data.
const side = (id: number, title: string, publisher: string): ReviewEvent => ({
  id, title, summary: title, category: 'us_tech', event_type: '', kind: 'event', event_date: '2026-11-20T10:00:00',
  event_date_precision: 'datetime', event_date_basis: 'publication', published_at: '2026-11-20T10:00:00', companies: [], sectors: [],
  countries: [], importance_score: 30, verification_status: 'single_source', source_count: 1, is_demo: true, topic_label: 'Sınıflandırılmamış',
  sources: [{ id: id * 10, url: `https://demo.example/${id}`, title, publisher, published_at: '2026-11-20T10:00:00',
    ingested_at: '2026-11-20T11:00:00', source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: true }],
})

const item: MergeReviewItem = {
  id: 5, reasons: ['Başlık benzerliği orta', 'Farklı kaynak ailesi'], created_at: '2026-11-21T10:00:00',
  into: side(11, 'DEMO Acme expands plant', 'Demo Newsroom'), other: side(12, 'DEMO Acme to expand plant, report says', 'Demo Wire'),
  merged_verification_status: 'corroborated', merged_verification_reason: 'İki bağımsız kaynak.', merged_source_count: 2,
}

function setup(items: MergeReviewItem[], decision?: object) {
  window.location.hash = '#/merges'
  const fetchMock = vi.fn().mockImplementation(async (url: string, init?: RequestInit) => {
    if (url === '/api/grouping/review') return { ok: true, status: 200, json: async () => items }
    if (init?.method === 'POST') return { ok: true, status: 200, json: async () => decision }
    return { ok: true, status: 200, json: async () => [] }
  })
  vi.stubGlobal('fetch', fetchMock)
  render(<App />)
  return fetchMock
}

const posts = (m: ReturnType<typeof vi.fn>) => m.mock.calls.filter(([, init]) => (init as RequestInit | undefined)?.method === 'POST')

afterEach(() => {
  vi.unstubAllGlobals()
  window.location.hash = ''
})

describe('Birleştirme önerileri (M10.10)', () => {
  it('rota ve gezinme bağlantısı', () => {
    expect(parseRoute('#/merges')).toEqual({ page: 'merges' })
    setup([])
    expect(screen.getByRole('link', { name: 'Birleştirme önerileri' })).toHaveAttribute('aria-current', 'page')
  })

  it('iki olay, gerekçe ve birleşirse doğrulama gösterilir; açılışta hiçbir şey yazılmaz', async () => {
    const f = setup([item])
    const li = await screen.findByTestId('merge-item')
    expect(within(li).getByLabelText('Korunacak olay (daha eski)')).toHaveTextContent('DEMO Acme expands plant')
    expect(within(li).getByLabelText('İçine taşınacak olay')).toHaveTextContent('Demo Wire')
    expect(within(li).getByTestId('merge-reasons')).toHaveTextContent('Başlık benzerliği orta; Farklı kaynak ailesi')
    expect(within(li).getByTestId('merge-outcome')).toHaveTextContent('2 kaynak')
    expect(posts(f)).toHaveLength(0)
  })

  it('birleştirme ikinci onay ister; vazgeçince istek gitmez', async () => {
    const f = setup([item], { suggestion_id: 5, decision: 'merged', into_event_id: 11, from_event_id: 12 })
    fireEvent.click(await screen.findByRole('button', { name: 'Birleştir…' }))
    expect(screen.getByRole('group', { name: 'Birleştirmeyi onayla' })).toHaveTextContent('Hiçbir kayıt silinmez')
    fireEvent.click(screen.getByRole('button', { name: 'Vazgeç' }))
    expect(posts(f)).toHaveLength(0)
    fireEvent.click(screen.getByRole('button', { name: 'Birleştir…' }))
    fireEvent.click(screen.getByRole('button', { name: 'Evet, birleştir' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('#12 olayı #11 ile birleştirildi'))
    expect(posts(f).map(([u]) => u)).toEqual(['/api/grouping/suggestions/5/merge'])
    expect(screen.queryByTestId('merge-item')).toBeNull()
  })

  it('reddetme tek tıkla gider ve öneri listeden çıkar', async () => {
    const f = setup([item], { suggestion_id: 5, decision: 'rejected', into_event_id: null, from_event_id: null })
    fireEvent.click(await screen.findByRole('button', { name: 'Ayrı tut (reddet)' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('reddedildi'))
    expect(posts(f).map(([u]) => u)).toEqual(['/api/grouping/suggestions/5/reject'])
  })

  it('bekleyen öneri yoksa boş durum', async () => {
    setup([])
    expect(await screen.findByText('Bekleyen öneri yok.')).toBeInTheDocument()
  })
})
