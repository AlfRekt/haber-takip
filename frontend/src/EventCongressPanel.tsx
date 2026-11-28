import { useEffect, useState } from 'react'
import { fetchEventCongressTrades } from './api'
import { TradeTable } from './CongressTrades'
import { CONGRESS_NOTICE } from './labels'
import type { EventCongressTradePage } from './types'

const PAGE = 20
export const EVENT_CONGRESS_NOTE =
  'Yalnızca belgede yazan sembolle eşleştirilmiştir; olayla nedensellik veya bilgi avantajı ima etmez.'

// M5.5: olayın kaynağı, doğrulaması veya önem puanı girdisi DEĞİLDİR. Zamanlama/yön/toplam gösterilmez.
export default function EventCongressPanel({ eventId }: { eventId: number }) {
  const [open, setOpen] = useState(false)
  const [offset, setOffset] = useState(0)
  const [page, setPage] = useState<EventCongressTradePage | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!open) return  // fetched only when the section is opened
    let alive = true
    fetchEventCongressTrades(eventId, offset, PAGE)
      .then((p) => { if (alive) { setPage(p); setError(null) } })
      .catch((e: Error) => { if (alive) setError(e.message) })
    return () => { alive = false }
  }, [eventId, offset, open])

  return (
    <details data-testid="event-congress" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary><h3 style={{ display: 'inline' }}>İlgili kamu bildirimleri (ABD Kongresi)</h3></summary>
      <div className="banner" role="note" data-testid="congress-notice">{CONGRESS_NOTICE}</div>
      <p className="muted">{EVENT_CONGRESS_NOTE}</p>
      {error ? <p className="error" role="alert">Kongre bildirimleri yüklenemedi: {error}</p>
        : !page ? <p>Yükleniyor…</p>
        : page.event_tickers.length === 0 ? <p className="muted">Bu olay için sembol yok; eşleşen bildirim gösterilmez. {page.no_ticker_reason}</p>
        : (
          <>
            <p className="muted">
              Olayın sembolü: {page.event_tickers.map((t, i) => (
                <span key={t}>{i > 0 && ', '}<a href={`#/congress?ticker=${encodeURIComponent(t)}`}>{t}</a></span>
              ))} (Kongre İşlemleri ekranında aç)
            </p>
            {page.items.length === 0 ? <p className="muted">Bu sembolle eşleşen kamu bildirimi yok.</p> : (
              <>
                <p className="muted">{page.total} kayıttan {page.offset + 1}–{page.offset + page.items.length} gösteriliyor (bildirim tarihine göre, en yeni önce).</p>
                <TradeTable items={page.items} />
                <p>
                  <button type="button" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>Önceki</button>{' '}
                  <button type="button" disabled={offset + PAGE >= page.total} onClick={() => setOffset(offset + PAGE)}>Sonraki</button>
                </p>
              </>
            )}
          </>
        )}
    </details>
  )
}
