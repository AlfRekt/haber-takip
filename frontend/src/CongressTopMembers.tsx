import { useEffect, useState } from 'react'
import { fetchCongressTopMembers } from './api'
import { Loading } from './components'
import { fmtDate, fmtIsoDay, fmtPct, TX_TYPE_LABELS } from './labels'
import type { CongressMovedTrade, CongressTopMembers as Top } from './types'

// M10.31: üyeler, bildirilen hisse işlemlerinden sonraki 90 günde hissenin SPY'ye göre hareketiyle sıralanır.
// KÂR DEĞİLDİR: tutar aralıkları hesaba katılmaz. Üye içinde işlemler bildirim tarihine göre en yeni önce.

function Move({ t }: { t: CongressMovedTrade }) {
  if (t.score_pct == null) return <span className="muted">puanlanmadı</span>
  return (
    <>
      <strong>{fmtPct(t.score_pct)}</strong>
      <div className="muted">hisse {fmtPct(t.return_pct ?? null)} · SPY {fmtPct(t.benchmark_return_pct ?? null)}</div>
    </>
  )
}

export default function CongressTopMembers() {
  const [data, setData] = useState<Top | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchCongressTopMembers().then(setData).catch((e: Error) => setError(e.message))
  }, [])

  if (error) return <p className="error" role="alert">Üye sıralaması yüklenemedi: {error}</p>
  if (!data) return <Loading />

  return (
    <div data-testid="top-members">
      <div className="banner banner-warn" role="note" data-testid="top-notice">{data.notice}</div>
      <p className="muted">{data.method}</p>
      <p className="muted">
        Puanlanan işlem dönemi: {data.period_from ? `${fmtIsoDay(data.period_from)} – ${fmtIsoDay(data.period_to)}` : '—'} ·
        eşiği ({data.min_trades} işlem) geçen üye: {data.eligible_members} · son fiyat güncellemesi:{' '}
        {data.prices_fetched_at ? fmtDate(data.prices_fetched_at) : 'henüz yok'}. Kapsam: Temsilciler Meclisi PTR bildirimleri;
        ayrıştırılan işlemler 2018 bildirimlerinden bu yana. Varlık türü kodu ([ST] vb.) olmayan eski satırlar (2016–2017
        bildirimlerinin tümü) alınmadı; taranmış belgeler elle kontrol bekler ve puanlanmaz. Senato yok.
      </p>
      {data.members.length === 0 ? (
        <p className="empty" role="status">
          Sıralanacak üye yok{data.price_rows === 0 ? ': fiyatlar henüz alınmadı (python -m app.tools.fetch_congress_prices --apply).' : '.'}
        </p>
      ) : (
        data.members.map((m) => (
          <details key={`${m.rank}-${m.member_name}`} className="card" open={m.rank === 1} data-testid="top-member">
            <summary>
              <strong>{m.rank}. {m.member_name}</strong>
              {m.state_district && <span className="muted"> ({m.state_district})</span>} — ortalama {fmtPct(m.avg_score_pct)} (SPY'ye göre),
              {' '}isabet %{Math.round(m.hit_rate * 100)}, {m.scored_trades} puanlanan / {m.total_trades} işlem
            </summary>
            <div className="table-scroll" role="region" aria-label={`${m.member_name} işlemleri`} tabIndex={0}>
              <table className="trade-table">
                <thead>
                  <tr>
                    <th>Bildirim tarihi</th><th>İşlem tarihi</th><th>Varlık (belgedeki gibi)</th><th>Sembol</th><th>İşlem türü</th>
                    <th>Tutar aralığı (bildirilen)</th><th>90 gün sonra (SPY'ye göre)</th><th>Belge</th>
                  </tr>
                </thead>
                <tbody>
                  {m.trades.map((t) => (
                    <tr key={t.id} data-testid="top-trade">
                      <td data-testid="filed-date">{fmtIsoDay(t.filed_date)}</td>
                      <td>{fmtIsoDay(t.transaction_date)}</td>
                      <td>{t.asset_name_raw}</td>
                      <td>{t.ticker ?? '—'}</td>
                      <td>{TX_TYPE_LABELS[t.transaction_type] ?? t.transaction_type}</td>
                      <td>{t.amount_range_label}</td>
                      <td><Move t={t} /></td>
                      <td><a href={t.document_url} target="_blank" rel="noreferrer noopener">Resmî PDF</a></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        ))
      )}
    </div>
  )
}
