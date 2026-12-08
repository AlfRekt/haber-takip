import { useEffect, useState } from 'react'
import { fetchPredictionTracking } from './api'
import { Loading } from './components'
import { DIRECTION_TEXT, fmtDate, fmtDay, fmtPct, PREDICTION_STATUS_TEXT } from './labels'
import type { PredictionOutcome, PredictionTracking as Tracking } from './types'

// M10.30: AI tahminlerinin sonradan fiyatla karşılaştırılması. Salt okunur: fiyatları komut satırı aracı yazar
// (`python -m app.tools.track_predictions --apply`); bu ekran ağ isteği tetiklemez.

function Result({ r, benchmark }: { r: PredictionOutcome; benchmark: string }) {
  if (r.status !== 'resolved') return <>{r.reason || '—'}</>
  return (
    <>
      <strong>{r.hit ? 'Tuttu' : 'Tutmadı'}</strong> · {benchmark}'ye göre {r.excess_hit ? 'tuttu' : 'tutmadı'}
    </>
  )
}

export default function PredictionTracking() {
  const [data, setData] = useState<Tracking | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchPredictionTracking().then(setData).catch((e: Error) => setError(e.message))
  }, [])

  if (error) return <p className="error" role="alert">Tahmin takibi yüklenemedi: {error}</p>
  if (data === null) return <Loading />
  const b = data.benchmark

  return (
    <section aria-label="Tahmin takibi">
      <h2>Tahmin takibi</h2>
      <p>
        Yerel modelin verdiği her yön tahmini, vadesi dolunca gerçek kapanış fiyatıyla karşılaştırılır. Başlangıç, tahmin
        gününden <strong>önceki</strong> son kapanıştır (tahmin anında bilinen fiyat); bitiş, vade tarihinde veya öncesindeki
        son kapanıştır. Yükselen bir piyasada "Yükseliş" demek tek başına beceri sayılmaz; bu yüzden sonuç aynı dönemde
        {' '}{b} ile de karşılaştırılır.
      </p>
      <p className="banner-warn" role="note">
        Bu bir başarı ölçümüdür, yatırım tavsiyesi değildir. Az sayıda sonuçlanmış tahminle oran anlamlı değildir; aynı olay
        için birden çok analiz varsa her biri ayrı sayılır.
      </p>

      <p data-testid="prediction-summary">
        Toplam {data.total} tahmin · sonuçlanan {data.resolved} · vadesi bekleyen {data.pending} · izlenemeyen {data.untrackable}
        {data.no_data > 0 && <> · fiyatı bulunamayan {data.no_data}</>}
        {data.resolved > 0 && <> · <strong>tutan {data.hits} / {data.resolved}</strong> ({b}'ye göre {data.excess_hits} / {data.resolved})</>}
      </p>
      {data.resolved > 0 && (
        <table className="count-table">
          <caption>Ufka göre</caption>
          <thead><tr><th>Ufuk</th><th>Sonuçlanan</th><th>Tutan</th><th>{b}'ye göre tutan</th></tr></thead>
          <tbody>
            {Object.entries(data.by_horizon).map(([h, s]) => (
              <tr key={h}><th scope="row">{h}</th><td>{s.resolved}</td><td>{s.hits}</td><td>{s.excess_hits}</td></tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="muted">
        Son fiyat kontrolü: {data.last_checked_at ? fmtDate(data.last_checked_at) : 'henüz yapılmadı'} · Fiyat kaynağı:
        Alpaca Market Data (IEX tek borsa akışı; konsolide kapanıştan biraz farklı olabilir).
      </p>

      {data.items.length === 0 ? (
        <p className="empty">Henüz takip edilen tahmin yok. Bir olayın sayfasında yerel modelle analiz üretildiğinde tahmini buraya eklenir.</p>
      ) : (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">Olay</th><th scope="col">Tahmin</th><th scope="col">Tarih / vade</th>
                <th scope="col">Durum</th><th scope="col">Getiri</th><th scope="col">{b}</th><th scope="col">Sonuç</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((r) => (
                <tr key={`${r.analysis_id}:${r.item_index}`} data-testid="prediction-row">
                  <td><a href={`#/event/${r.event_id}`}>{r.event_title || `Olay #${r.event_id}`}</a></td>
                  <td>{r.ticker ?? r.entity}: {DIRECTION_TEXT[r.direction] ?? r.direction} ({r.horizon})</td>
                  <td>{fmtDate(r.predicted_at)} → {fmtDay(r.due_date)}</td>
                  <td>{PREDICTION_STATUS_TEXT[r.status] ?? r.status}</td>
                  <td>{fmtPct(r.return_pct)}</td>
                  <td>{fmtPct(r.benchmark_return_pct)}</td>
                  <td><Result r={r} benchmark={b} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
