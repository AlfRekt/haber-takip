import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { parseRoute } from './route'
import type { MergeReviewItem, ReviewEvent } from './types'

// M10.10/M10.11: merge review screen. All data below is fictional DEMO fixture data.
const side = (id: number, title: string, publisher: string): ReviewEvent => ({
  id, title, summary: title, category: 'us_tech', event_type: '', kind: 'event', event_date: '2026-11-20T10:00:00',
  event_date_precision: 'datetime', event_date_basis: 'publication', published_at: '2026-11-20T10:00:00', companies: [], sectors: [],
  countries: [], importance_score: 30, verification_status: 'single_source', source_count: 1, is_demo: true, topic_label: 'Sınıflandırılmamış',
  sources: [{ id: id * 10, url: `https://demo.example/${id}`, title, publisher, published_at: '2026-11-20T10:00:00',
    ingested_at: '2026-11-20T11:00:00', source_type: 'news_aggregated', wire_origin: null, claim: null, contradicts: false, is_demo: true }],
})

const pair = (id: number, a: ReviewEvent, b: ReviewEvent, cluster: number, clusterIds: number[], sim: number): MergeReviewItem => ({
  id, reasons: ['Başlık benzerliği düşük (0.05).'], created_at: '2026-11-21T10:00:00', into: a, other: b,
  merged_verification_status: 'single_source', merged_verification_reason: 'Tek kaynak.', merged_source_count: 2,
  current_title_similarity: sim, status: 'pending', cluster, cluster_event_ids: clusterIds,
})

const A = side(11, 'DEMO Acme boss faces grilling', 'Demo Wire')
const B = side(12, 'DEMO Acme boss to testify', 'Demo Wire 2')
const C = side(13, 'DEMO Acme CEO scheduled to testify', 'Demo Wire 3')
const D = side(21, 'DEMO Beta unveils robot', 'Demo Wire 4')
const E = side(22, 'DEMO Beta unveils robot', 'Demo Wire 5')
const ITEMS = [pair(5, A, B, 11, [11, 12, 13], 0.27), pair(6, B, C, 11, [11, 12, 13], 0.4), pair(7, D, E, 21, [21, 22], 1)]

type Handler = (url: string, init?: RequestInit) => unknown
function setup(items: MergeReviewItem[], onPost: Handler = () => ({}), rejected: MergeReviewItem[] = []) {
  window.location.hash = '#/merges'
  const fetchMock = vi.fn().mockImplementation(async (url: string, init?: RequestInit) => {
    if (url === '/api/grouping/review') return { ok: true, status: 200, json: async () => items }
    if (url === '/api/grouping/rejected') return { ok: true, status: 200, json: async () => rejected }
    if (init?.method === 'POST') return { ok: true, status: 200, json: async () => onPost(url, init) }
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

describe('Birleştirme önerileri (M10.10/M10.11)', () => {
  it('rota ve gezinme bağlantısı', () => {
    expect(parseRoute('#/merges')).toEqual({ page: 'merges' })
    setup([])
    expect(screen.getByRole('link', { name: 'Birleştirme önerileri' })).toHaveAttribute('aria-current', 'page')
  })

  it('öneriler kümelere ayrılır; iki olay, güncel benzerlik ve eski gerekçe ayrı gösterilir; açılışta hiçbir şey yazılmaz', async () => {
    const f = setup(ITEMS)
    const clusters = await screen.findAllByTestId('merge-cluster')
    expect(clusters).toHaveLength(2)
    expect(within(clusters[0]).getByRole('heading', { level: 3, name: 'Küme: 3 olay · 2 öneri' })).toBeInTheDocument()
    expect(within(clusters[1]).getByRole('heading', { level: 3, name: 'Küme: 2 olay · 1 öneri' })).toBeInTheDocument()
    const last = within(clusters[1]).getByTestId('merge-item')
    expect(within(last).getByTestId('merge-similarity')).toHaveTextContent('Başlık benzerliği (güncel başlıklarla): 1.00')
    expect(within(last).getByTestId('merge-reasons')).toHaveTextContent('eski kurallarla')
    expect(within(last).getByLabelText('İçine taşınacak olay')).toHaveTextContent('Demo Wire 5')
    expect(posts(f)).toHaveLength(0)
  })

  it('hiçbir öneri kendiliğinden seçili gelmez (benzerlik 1.00 olsa bile)', async () => {
    setup(ITEMS)
    const boxes = await screen.findAllByRole('checkbox')
    expect(boxes).toHaveLength(3)
    boxes.forEach((b) => expect(b).not.toBeChecked())
    expect(screen.queryByRole('region', { name: 'Seçili öneriler' })).toBeNull()
  })

  it('toplu ret yalnız işaretlenenleri kapsar ve ikinci onay ister', async () => {
    const f = setup(ITEMS, () => [{ suggestion_id: 5, decision: 'rejected' }, { suggestion_id: 7, decision: 'rejected' }])
    const boxes = await screen.findAllByRole('checkbox')
    fireEvent.click(boxes[0]) // öneri #5
    fireEvent.click(boxes[2]) // öneri #7
    fireEvent.click(screen.getByRole('button', { name: 'Seçilileri reddet…' }))
    const confirm = screen.getByRole('group', { name: 'Toplu reddi onayla' })
    expect(confirm).toHaveTextContent('öneri #5, #7')
    expect(confirm).toHaveTextContent('geri alınabilir')
    fireEvent.click(within(confirm).getByRole('button', { name: 'Vazgeç' }))
    expect(posts(f)).toHaveLength(0)
    fireEvent.click(screen.getByRole('button', { name: 'Seçilileri reddet…' }))
    fireEvent.click(screen.getByRole('button', { name: 'Evet, 2 öneriyi reddet' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('2 öneri reddedildi'))
    const [[url, init]] = posts(f)
    expect(url).toBe('/api/grouping/suggestions/reject-batch')
    expect(JSON.parse((init as RequestInit).body as string)).toEqual({ ids: [5, 7] })
    expect(screen.getAllByTestId('merge-item')).toHaveLength(1)
    // result also visible at the bottom, where the user clicked
    expect(screen.getByTestId('merge-last')).toHaveTextContent('2 öneri reddedildi')
  })

  it('sunucuya ulaşılamazsa anlaşılır hata verir ve öneriler listede kalır', async () => {
    setup(ITEMS)
    const boxes = await screen.findAllByRole('checkbox')
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    fireEvent.click(boxes[0])
    fireEvent.click(screen.getByRole('button', { name: 'Seçilileri reddet…' }))
    fireEvent.click(screen.getByRole('button', { name: 'Evet, 1 öneriyi reddet' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('Sunucuya ulaşılamadı'))
    expect(screen.getByTestId('merge-done')).not.toHaveTextContent('Failed to fetch')
    expect(screen.getAllByTestId('merge-item')).toHaveLength(3)
    expect(boxes[0]).toBeChecked()
  })

  it('arka uç durmuşsa (vekil 502 döner) aynı anlaşılır hata', async () => {
    setup(ITEMS)
    const boxes = await screen.findAllByRole('checkbox')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 502, json: async () => { throw new Error('not json') } }))
    fireEvent.click(boxes[1])
    fireEvent.click(screen.getByRole('button', { name: 'Seçilileri reddet…' }))
    fireEvent.click(screen.getByRole('button', { name: 'Evet, 1 öneriyi reddet' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('Sunucuya ulaşılamadı'))
    expect(screen.getAllByTestId('merge-item')).toHaveLength(3)
  })

  it('kümede toplu seçim düğmesi yoktur; küme yalnız bağlamdır', async () => {
    setup(ITEMS)
    const [first] = await screen.findAllByTestId('merge-cluster')
    expect(within(first).queryByRole('button', { name: /kümedeki/ })).toBeNull()
    expect(first).toHaveTextContent('Küme yalnız bağlamdır')
  })

  it('birleştirme ikinci onay ister ve ardından liste sunucudan yeniden yüklenir', async () => {
    const f = setup(ITEMS, () => ({ suggestion_id: 7, decision: 'merged', into_event_id: 21, from_event_id: 22 }))
    const clusters = await screen.findAllByTestId('merge-cluster')
    fireEvent.click(within(clusters[1]).getByRole('button', { name: 'Birleştir…' }))
    expect(screen.getByRole('group', { name: 'Birleştirmeyi onayla' })).toHaveTextContent('Hiçbir kayıt silinmez')
    fireEvent.click(screen.getByRole('button', { name: 'Evet, birleştir' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('#22 olayı #21 ile birleştirildi'))
    expect(posts(f).map(([u]) => u)).toEqual(['/api/grouping/suggestions/7/merge'])
    expect(f.mock.calls.filter(([u]) => u === '/api/grouping/review').length).toBeGreaterThanOrEqual(2)
  })

  it('reddedilenler listesinden geri alınır', async () => {
    const f = setup([], () => ({ suggestion_id: 9, decision: 'reopened' }), [{ ...pair(9, A, B, 11, [11, 12], 0.3), status: 'rejected' }])
    const details = (await screen.findByText('Reddedilenler (geri alınabilir)')).closest('details') as HTMLDetailsElement
    details.open = true
    fireEvent(details, new Event('toggle'))
    const list = await screen.findByTestId('rejected-list')
    fireEvent.click(within(list).getByRole('button', { name: 'Geri al' }))
    await waitFor(() => expect(screen.getByTestId('merge-done')).toHaveTextContent('Öneri #9 yeniden incelemeye alındı.'))
    expect(posts(f).map(([u]) => u)).toEqual(['/api/grouping/suggestions/9/reopen'])
  })

  it('bekleyen öneri yoksa boş durum', async () => {
    setup([])
    expect(await screen.findByText('Bekleyen öneri yok.')).toBeInTheDocument()
  })
})
