import { useEffect, useState } from 'react'
import {
  EMPTY_CONGRESS_FILTERS, congressQuery, fetchCongressReview, fetchCongressTrades, validateCongressFilters,
  type CongressFilters,
} from './api'
import { Loading, MetaItems } from './components'
import CongressTopMembers from './CongressTopMembers'
import { CONGRESS_NOTICE, OWNER_LABELS, PARSE_STATUS_LABELS, TX_TYPE_LABELS, fmtDate, fmtIsoDay } from './labels'
import type { CongressReviewPage, CongressTrade, CongressTradePage } from './types'

const PAGE = 50

// M5.4: salt okunur liste. Puan, sıralama önerisi, toplam/net tutar veya tahmini tutar YOK.
// M10.31 (kurul kararı): ayrı "İlk 10 üye" görünümü işlem sonrası fiyat hareketine göre sıralar; bu liste değişmedi.
export default function CongressTrades({ initialTicker = '' }: { initialTicker?: string }) {
  const [filters, setFilters] = useState<CongressFilters>({ ...EMPTY_CONGRESS_FILTERS, ticker: initialTicker })
  const [offset, setOffset] = useState(0)
  const [page, setPage] = useState<CongressTradePage | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [review, setReview] = useState<CongressReviewPage | null>(null)
  const [reviewOffset, setReviewOffset] = useState(0)
  const [reviewError, setReviewError] = useState<string | null>(null)
  const [view, setView] = useState<'all' | 'top'>('all')
  const invalid = validateCongressFilters(filters)

  useEffect(() => {
    if (invalid) return
    let alive = true
    fetchCongressTrades(congressQuery(filters, offset, PAGE))
      .then((p) => { if (alive) { setPage(p); setError(null) } })
      .catch((e: Error) => { if (alive) setError(e.message) })
    return () => { alive = false }
  }, [filters, offset, invalid])

  useEffect(() => {
    let alive = true
    fetchCongressReview(reviewOffset, PAGE)
      .then((p) => { if (alive) { setReview(p); setReviewError(null) } })
      .catch((e: Error) => { if (alive) setReviewError(e.message) })
    return () => { alive = false }
  }, [reviewOffset])

  const set = (k: keyof CongressFilters) => (e: { target: { value: string } }) => {
    setFilters({ ...filters, [k]: e.target.value })
    setOffset(0)
  }

  return (
    <section className="congress">
      <h2>ABD Kongresi İşlemleri</h2>
      <div className="banner banner-warn" role="note" data-testid="congress-notice">{CONGRESS_NOTICE}</div>
      <p className="muted">
        Kaynak: ABD Temsilciler Meclisi resmî PTR bildirimleri (yalnızca elektronik PDF'ler ayrıştırılır). Tutar, belgede
        bildirilen aralık etiketidir; kesin tutar değildir. İşlem tarihi ile bildirim tarihi arasında yasal olarak 45 güne
        kadar fark olabilir.
      </p>

      <div role="group" aria-label="Görünüm" className="inline-list">
        <button type="button" aria-pressed={view === 'all'} onClick={() => setView('all')}>Tüm işlemler</button>{' '}
        <button type="button" aria-pressed={view === 'top'} onClick={() => setView('top')}>İlk 10 üye (işlem sonrası hareket)</button>
      </div>

      {view === 'top' ? <CongressTopMembers /> : <>
      <form className="filters" onSubmit={(e) => e.preventDefault()} aria-label="Kongre filtreleri">
        <label>Üye adı<input value={filters.member} onChange={set('member')} maxLength={100} /></label>
        <label>Sembol<input value={filters.ticker} onChange={set('ticker')} maxLength={20} /></label>
        <label>İşlem türü
          <select value={filters.transactionType} onChange={set('transactionType')}>
            <option value="">Tümü</option>
            {Object.entries(TX_TYPE_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </label>
        <label>İşlem tarihi (başlangıç)<input type="date" value={filters.txFrom} onChange={set('txFrom')} /></label>
        <label>İşlem tarihi (bitiş)<input type="date" value={filters.txTo} onChange={set('txTo')} /></label>
        <label>Bildirim tarihi (başlangıç)<input type="date" value={filters.filedFrom} onChange={set('filedFrom')} /></label>
        <label>Bildirim tarihi (bitiş)<input type="date" value={filters.filedTo} onChange={set('filedTo')} /></label>
        <button type="button" onClick={() => { setFilters(EMPTY_CONGRESS_FILTERS); setOffset(0) }}>Temizle</button>
      </form>

      {invalid ? <p className="error" role="alert">{invalid}</p>
        : error ? <p className="error" role="alert">Kongre işlemleri yüklenemedi: {error}</p>
        : !page ? <Loading />
        : page.items.length === 0 ? <p className="empty" role="status">Bu filtrelerle kayıtlı işlem yok.</p>
        : (
          <>
            <p className="muted">{page.total} kayıttan {page.offset + 1}–{page.offset + page.items.length} gösteriliyor (bildirim tarihine göre, en yeni önce).</p>
            <div className="wide"><TradeTable items={page.items} /></div>
            <p>
              <button type="button" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}>Önceki</button>{' '}
              <button type="button" disabled={offset + PAGE >= page.total} onClick={() => setOffset(offset + PAGE)}>Sonraki</button>
            </p>
          </>
        )}
      </>}

      <h3>Elle kontrol gerekli</h3>
      <p className="muted">Taranmış veya kısmen ayrıştırılamayan belgeler ile tekrar tekrar indirilemeyen PDF'ler. Bu belgelerdeki işlemler yukarıdaki tabloda eksik olabilir.</p>
      {reviewError ? <p className="error" role="alert">Elle kontrol listesi yüklenemedi: {reviewError}</p>
        : !review ? <Loading />
        : review.total === 0 ? <p className="empty" role="status">Elle kontrol bekleyen belge yok.</p>
        : (<>
          <p className="muted">{review.total} belgeden {review.offset + 1}–{review.offset + review.items.length} gösteriliyor (bildirim tarihine göre, en yeni önce).</p>
          <ul className="review-list" data-testid="review-list">
            {review.items.map((r) => (
              <li key={r.id}>
                <strong>{r.member_name}</strong>
                <dl className="meta-list">
                  <div><dt>Belge</dt><dd>{r.source_doc_id}</dd></div>
                  <div><dt>Bildirim</dt><dd>{fmtIsoDay(r.filed_date)}</dd></div>
                  <div><dt>Durum</dt><dd>{PARSE_STATUS_LABELS[r.parse_status] ?? r.parse_status}</dd></div>
                  <div><dt>Kaydedilen satır</dt><dd>{r.trade_rows}</dd></div>
                </dl>
                {r.parse_notes && <p className="muted">Neden: {r.parse_notes}</p>}
                <p><a href={r.document_url} target="_blank" rel="noreferrer noopener">Resmî PDF</a></p>
              </li>
            ))}
          </ul>
          <p>
            <button type="button" disabled={reviewOffset === 0} onClick={() => setReviewOffset(Math.max(0, reviewOffset - PAGE))}>Önceki belgeler</button>{' '}
            <button type="button" disabled={reviewOffset + PAGE >= review.total} onClick={() => setReviewOffset(reviewOffset + PAGE)}>Sonraki belgeler</button>
          </p>
        </>)}
    </section>
  )
}

// Tek satır = belgedeki tek işlem; ham değerler. Olay detayında da (M5.5) aynı tablo kullanılır.
export function TradeTable({ items }: { items: CongressTrade[] }) {
  return (
    <div className="table-scroll" role="region" aria-label="Kongre işlemleri tablosu" tabIndex={0}>
    <table className="trade-table">
      <thead>
        <tr className="group-row">
          <td /><td colSpan={4} />
          <th colSpan={2} scope="colgroup" className="date-group">Tarihler (gecikme 45 güne kadar olabilir)</th>
          <td colSpan={4} />
        </tr>
        <tr>
          <th>Üye</th><th>Meclis</th><th>Varlık (belgedeki gibi)</th><th>Sembol</th><th>İşlem türü</th>
          <th>İşlem tarihi</th><th className="filed">Bildirim tarihi</th><th>Tutar aralığı (bildirilen)</th><th>Sahip</th>
          <th title="Belgedeki “Subholding Of” alanı, aynen">Hesap</th><th>Belge</th>
        </tr>
      </thead>
      <tbody>
        {items.map((t) => (
          <tr key={t.id}>
            <td>{t.member_name}{t.state_district && <span className="muted"> ({t.state_district})</span>}</td>
            <td>{t.chamber === 'house' ? 'Temsilciler Meclisi' : t.chamber}</td>
            <td>{t.asset_name_raw}</td>
            <td>{t.ticker ?? '—'}</td>
            <td>{TX_TYPE_LABELS[t.transaction_type] ?? t.transaction_type} <span className="muted">({t.transaction_type_raw})</span></td>
            <td className="tx" data-testid="tx-date">{fmtIsoDay(t.transaction_date)}</td>
            <td className="filed" data-testid="filed-date">
              {fmtIsoDay(t.filed_date)}
              {t.notified_date && <div className="muted">Haberdar olunma: {fmtIsoDay(t.notified_date)}</div>}
            </td>
            <td data-testid="amount">{t.amount_range_label}</td>
            <td>
              {OWNER_LABELS[t.owner] ?? t.owner}{t.owner_code_raw && <span className="muted"> ({t.owner_code_raw})</span>}
              {t.owner_inferred && <div className="muted" title="Belgede sahip sütunu boş; üyenin kendisi varsayıldı.">varsayım</div>}
            </td>
            {/* verbatim account; the same trade in two accounts stays two rows (M10.41) */}
            <td className="account" data-testid="account" title={t.subholding_of_raw || undefined}>{t.subholding_of_raw || '—'}</td>
            <td className="doc">
              <a href={t.document_url} target="_blank" rel="noreferrer noopener">Resmî PDF</a>
              <div className="muted"><MetaItems>{PARSE_STATUS_LABELS[t.parse_status] ?? t.parse_status}{t.parsed_at && `alındı ${fmtDate(t.parsed_at)}`}</MetaItems></div>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
    </div>
  )
}
