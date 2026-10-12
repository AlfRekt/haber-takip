import { useEffect, useState } from 'react'
import { fetchEvent } from './api'
import { DemoBadge, DemoBanner, VerificationBadge } from './components'
import { CATEGORY_LABELS, SOURCE_TYPE_LABELS, fmtDate } from './labels'
import type { EventDetail as Detail } from './types'

export default function EventDetail({ id }: { id: number }) {
  const [event, setEvent] = useState<Detail | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchEvent(id).then(setEvent).catch((e: Error) => setError(e.message))
  }, [id])

  if (error) return <p className="error">Olay yüklenemedi: {error}</p>
  if (!event) return <p>Yükleniyor…</p>

  return (
    <article>
      <a href="#/">← Haftalık rapor</a>
      {event.is_demo && <DemoBanner />}
      <h2>
        {event.title} {event.is_demo && <DemoBadge />}
      </h2>
      <div className="meta">
        <span className="badge">{CATEGORY_LABELS[event.category] ?? event.category}</span>
        <VerificationBadge status={event.verification_status} />
        <span className="muted">
          Olay: {fmtDate(event.event_date)} · İlk yayın: {fmtDate(event.published_at)}
        </span>
      </div>

      <h3>Ne oldu?</h3>
      <p>{event.summary}</p>
      <p className="muted">
        Şirketler: {event.companies.join(', ') || '—'} · Sektörler: {event.sectors.join(', ') || '—'} · Ülkeler:{' '}
        {event.countries.join(', ') || '—'}
      </p>

      <h3>Neden önemli? <span className="tag">Yorum</span></h3>
      <p>{event.why_it_matters}</p>

      <h3>Olası piyasa etkisi <span className="tag">Yorum · tahmin değil</span></h3>
      <p>{event.market_impact}</p>

      <h3>Önem puanı: {Math.round(event.importance_score)}/100</h3>
      <table>
        <thead>
          <tr><th>Faktör</th><th>Ağırlık</th><th>Değer</th><th>Katkı</th></tr>
        </thead>
        <tbody>
          {event.score_factors.map((f) => (
            <tr key={f.key}>
              <td>{f.label}</td>
              <td>{Math.round(f.weight * 100)}%</td>
              <td>{f.value.toFixed(2)}</td>
              <td>{f.points}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3>Doğrulama durumu</h3>
      <p><VerificationBadge status={event.verification_status} /> {event.verification_reason}</p>

      <h3>Kaynaklar</h3>
      <ul className="sources">
        {event.sources.map((s) => (
          <li key={s.id} className={s.contradicts ? 'contradicts' : ''}>
            <a href={s.url} target="_blank" rel="noreferrer noopener">{s.publisher}</a>{' '}
            <span className="badge">{SOURCE_TYPE_LABELS[s.source_type] ?? s.source_type}</span>
            {s.contradicts && <span className="badge v-disputed">Çelişiyor</span>}
            {s.wire_origin && <span className="muted"> · ajans kaynağı: {s.wire_origin}</span>}
            {s.title && <div className="muted">Başlık: {s.title}</div>}
            {s.claim && <div>Kaynağın iddiası: {s.claim}</div>}
            <div className="muted">
              Yayın: {fmtDate(s.published_at)} · Sisteme alınma: {fmtDate(s.ingested_at)}
            </div>
          </li>
        ))}
      </ul>
    </article>
  )
}
