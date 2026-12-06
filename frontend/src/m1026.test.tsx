import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import HumanReview from './HumanReview'
import { parseRoute } from './route'
import type { HumanReviewItem } from './types'

const item = (over: Partial<HumanReviewItem> = {}): HumanReviewItem => ({
  analysis_id: 8, event_id: 244, event_title: 'Nvidia olayı', model: 'qwen3:8b', prompt_version: 'ollama-13/ctx4096',
  created_at: '2026-12-04T10:00:00', layer: 'interpretation', index: 0, text: 'Satışlar azalabilir.', evidence: 'halts shipments',
  refs: ['S1'], guard_reason: null, label: null, note: null,
  sources: [{ ref: 'S1', title: 'Acme halts shipments', url: 'https://x.example/1', publisher: 'P', excerpt: 'kısa özet' }],
  ...over,
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('M10.26 insan değerlendirme ekranı', () => {
  it('#/review yönlendirmesi', () => {
    expect(parseRoute('#/review')).toEqual({ page: 'review' })
  })

  it('öğeleri analiz başına gösterir; listeleme hiçbir şey yazmaz; tıklama etiketi gönderir ve işaretler', async () => {
    const f = vi.fn().mockImplementation(async (_url: string, init?: RequestInit) => {
      if (init?.method === 'POST') {
        const b = JSON.parse(String(init.body))
        return { ok: true, json: async () => ({ ...b, labeled_at: '2026-12-06T10:00:00', note: b.note || null }) }
      }
      return { ok: true, json: async () => [item(), item({ layer: 'guard_removed', index: 0, text: 'Pazar payı azalabilir.', evidence: null, refs: [], guard_reason: 'alıntı yok', truncated: true })] }
    })
    vi.stubGlobal('fetch', f)
    render(<HumanReview />)
    const [first, second] = await screen.findAllByTestId('review-item')
    expect(f).toHaveBeenCalledTimes(1) // yalnız GET
    expect(screen.getByTestId('review-progress')).toHaveTextContent('Etiketlenen: 0 / 2')
    expect(second.textContent).toContain('Korumanın çıkardığı yorum')
    expect(second.textContent).toContain('Çıkarılma gerekçesi: alıntı yok')
    expect(first.textContent).toContain('«halts shipments»')
    expect(second.textContent).toContain('Pazar payı azalabilir.…')
    expect(within(second).getByTestId('review-truncated')).toHaveTextContent('ilk 120 karakteri')
    expect(within(first).queryByTestId('review-truncated')).toBeNull()

    fireEvent.change(within(first).getByRole('textbox'), { target: { value: 'kaynakta var' } })
    fireEvent.click(within(first).getByRole('button', { name: 'Destekleniyor' }))
    await waitFor(() => expect(within(first).getByRole('button', { name: 'Destekleniyor' })).toHaveAttribute('aria-pressed', 'true'))
    const [, init] = f.mock.calls[1]
    expect(JSON.parse(init.body)).toEqual({ analysis_id: 8, layer: 'interpretation', index: 0, text: 'Satışlar azalabilir.',
      label: 'supported', note: 'kaynakta var' })
    expect(screen.getByTestId('review-progress')).toHaveTextContent('Etiketlenen: 1 / 2')

    fireEvent.click(screen.getByLabelText('Yalnız etiketsizleri göster'))
    expect(screen.getAllByTestId('review-item')).toHaveLength(1)
  })

  it('sunucu reddederse hata gösterir ve etiketi işaretlemez', async () => {
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (_u: string, init?: RequestInit) =>
      init?.method === 'POST'
        ? { ok: false, status: 409, json: async () => ({ detail: 'Öğe metni değişmiş; sayfayı yenileyin. Hiçbir şey yazılmadı.' }) }
        : { ok: true, json: async () => [item()] }))
    render(<HumanReview />)
    const it0 = await screen.findByTestId('review-item')
    fireEvent.click(within(it0).getByRole('button', { name: 'Desteklenmiyor' }))
    expect(await within(it0).findByRole('alert')).toHaveTextContent('Öğe metni değişmiş')
    expect(within(it0).getByRole('button', { name: 'Desteklenmiyor' })).toHaveAttribute('aria-pressed', 'false')
  })

  it('analiz yoksa boş durum', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => [] }))
    render(<HumanReview />)
    expect(await screen.findByText('Değerlendirilecek kayıtlı yerel model analizi yok.')).toBeInTheDocument()
  })
})
