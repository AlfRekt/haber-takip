import { useEffect, useState } from 'react'
import { decideMerge, fetchMergeReview } from './api'
import { Loading, VerificationBadge } from './components'
import { SOURCE_TYPE_LABELS, eventDateLabel, eventDateMissing, EVENT_DATE_MISSING, fmtEventDate, fmtPublished } from './labels'
import type { MergeReviewItem, ReviewEvent } from './types'

// M10.10: human review of uncertain grouping matches. Listing writes nothing; a decision is sent only on an explicit click,
// and merging needs a second confirming click (sources move to the older event; the newer one is hidden, never deleted).

function Side({ e, role }: { e: ReviewEvent; role: string }) {
  return (
    <section className="card merge-side" aria-label={role}>
      <p className="muted">{role} · <a href={`#/event/${e.id}`}>#{e.id}</a></p>
      <h3>{e.title}</h3>
      <p className="muted">
        <VerificationBadge status={e.verification_status} />{' '}
        {e.topic_label && <span className="badge">{e.topic_label}</span>}{' '}
        {eventDateLabel(e.event_type, e.kind)}: {eventDateMissing(e.event_date_basis, e.kind) ? EVENT_DATE_MISSING : fmtEventDate(e.event_date, e.event_date_precision)}
        {' · '}Yayın: {fmtPublished(e.published_at)}
      </p>
      <ul className="sources">
        {e.sources.map((s) => (
          <li key={s.id}>
            <a href={s.url} target="_blank" rel="noreferrer noopener">{s.publisher}</a>{' '}
            <span className="badge">{SOURCE_TYPE_LABELS[s.source_type] ?? s.source_type}</span>
            {s.title && <div className="muted">{s.title}</div>}
          </li>
        ))}
      </ul>
    </section>
  )
}

function Item({ it, onDone }: { it: MergeReviewItem; onDone: (msg: string) => void }) {
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const send = async (decision: 'merge' | 'reject') => {
    setBusy(true)
    setError(null)
    try {
      const r = await decideMerge(it.id, decision)
      onDone(r.decision === 'merged'
        ? `Öneri #${it.id}: #${r.from_event_id} olayı #${r.into_event_id} ile birleştirildi.`
        : `Öneri #${it.id} reddedildi; olaylar ayrı kalacak.`)
    } catch (e) {
      setError((e as Error).message)
      setBusy(false)
    }
  }

  return (
    <li className="merge-item" data-testid="merge-item">
      <div className="merge-pair">
        <Side e={it.into} role="Korunacak olay (daha eski)" />
        <Side e={it.other} role="İçine taşınacak olay" />
      </div>
      <p className="muted" data-testid="merge-reasons">Öneri gerekçesi (kural tabanlı): {it.reasons.join('; ') || '—'}</p>
      <p data-testid="merge-outcome">
        Birleşirse: {it.merged_source_count} kaynak · doğrulama <VerificationBadge status={it.merged_verification_status} />{' '}
        <span className="muted">{it.merged_verification_reason}</span>
      </p>
      {error && <p className="error" role="alert">{error}</p>}
      {confirming ? (
        <div className="banner banner-warn" role="group" aria-label="Birleştirmeyi onayla">
          <p>
            #{it.other.id} olayının kaynakları #{it.into.id} olayına taşınacak; #{it.other.id} gizlenecek ve bağlantısı #{it.into.id}'e yönlenecek.
            Hiçbir kayıt silinmez ama bu ekrandan geri alınamaz.
          </p>
          <button type="button" className="btn-primary" onClick={() => send('merge')} disabled={busy}>Evet, birleştir</button>{' '}
          <button type="button" onClick={() => setConfirming(false)} disabled={busy}>Vazgeç</button>
        </div>
      ) : (
        <div className="inline-list">
          <button type="button" className="btn-primary" onClick={() => setConfirming(true)} disabled={busy}>Birleştir…</button>
          <button type="button" onClick={() => send('reject')} disabled={busy}>Ayrı tut (reddet)</button>
        </div>
      )}
    </li>
  )
}

export default function MergeReview() {
  const [items, setItems] = useState<MergeReviewItem[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [done, setDone] = useState<string[]>([])

  useEffect(() => {
    fetchMergeReview().then(setItems).catch((e: Error) => setError(e.message))
  }, [])

  if (error) return <p className="error" role="alert">Öneriler yüklenemedi: {error}</p>
  if (!items) return <Loading />

  return (
    <article>
      <h2>Birleştirme önerileri</h2>
      <p className="muted">
        Otomatik gruplamanın emin olamadığı olay çiftleri. Başlık benzerliği kanıt değildir: yalnız iki kayıt gerçekten aynı olayı
        anlatıyorsa birleştirin. Aynı ajans haberinin kopyaları birleşse de bağımsız teyit sayılmaz.
      </p>
      {done.length > 0 && (
        <ul className="notice" role="status" data-testid="merge-done">{done.map((d, i) => <li key={i}>{d}</li>)}</ul>
      )}
      {items.length === 0
        ? <p className="empty">Bekleyen öneri yok.</p>
        : (
          <>
            <p className="muted">{items.length} bekleyen öneri.</p>
            <ul className="merge-list">
              {items.map((it) => (
                <Item key={it.id} it={it} onDone={(msg) => {
                  setDone((d) => [...d, msg])
                  setItems((xs) => (xs ?? []).filter((x) => x.id !== it.id))
                }} />
              ))}
            </ul>
          </>
        )}
    </article>
  )
}
