import { useCallback, useEffect, useState } from 'react'
import { decideMerge, fetchMergeReview, fetchRejectedMerges, rejectMerges } from './api'
import { Loading, VerificationBadge } from './components'
import { SOURCE_TYPE_LABELS, eventDateLabel, eventDateMissing, EVENT_DATE_MISSING, fmtEventDate, fmtPublished } from './labels'
import type { MergeReviewItem, ReviewEvent } from './types'

// M10.10/M10.11: human review of uncertain grouping matches.
// * Listing writes nothing. Nothing is ever preselected: no threshold or score picks suggestions for the user.
//   (Measured on live data: many genuine same-event pairs had the LOWEST stored similarity, so a cutoff would reject them.)
// * Merging needs a second confirming click; batch reject only covers suggestions the user ticked, also with a confirm.
// * Rejects are undoable from the "Reddedilenler" list.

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

function Facts({ it }: { it: MergeReviewItem }) {
  return (
    <>
      <p data-testid="merge-similarity">
        Başlık benzerliği (güncel başlıklarla): <b>{(it.current_title_similarity ?? 0).toFixed(2)}</b>{' '}
        <span className="muted">— yalnız bilgi; benzerlik kanıt değildir.</span>
      </p>
      <p className="muted" data-testid="merge-reasons">
        Öneri anındaki kural gerekçesi (eski kurallarla; içindeki benzerlik değeri güncel olmayabilir): {it.reasons.join('; ') || '—'}
      </p>
      <p data-testid="merge-outcome">
        Birleşirse: {it.merged_source_count} kaynak · doğrulama <VerificationBadge status={it.merged_verification_status} />{' '}
        <span className="muted">{it.merged_verification_reason}</span>
      </p>
    </>
  )
}

function Item({ it, selected, onToggle, onMerged }: {
  it: MergeReviewItem; selected: boolean; onToggle: () => void; onMerged: (msg: string) => void
}) {
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const merge = async () => {
    setBusy(true)
    setError(null)
    try {
      const r = await decideMerge(it.id, 'merge')
      onMerged(`Öneri #${it.id}: #${r.from_event_id} olayı #${r.into_event_id} ile birleştirildi.`)
    } catch (e) {
      setError((e as Error).message)
      setBusy(false)
    }
  }

  return (
    <li className="merge-item" data-testid="merge-item">
      <label className="merge-select">
        <input type="checkbox" checked={selected} onChange={onToggle} disabled={busy} /> Reddetmek için seç (öneri #{it.id})
      </label>
      <div className="merge-pair">
        <Side e={it.into} role="Korunacak olay (daha eski)" />
        <Side e={it.other} role="İçine taşınacak olay" />
      </div>
      <Facts it={it} />
      {error && <p className="error" role="alert">{error}</p>}
      {confirming ? (
        <div className="banner banner-warn" role="group" aria-label="Birleştirmeyi onayla">
          <p>
            #{it.other.id} olayının kaynakları #{it.into.id} olayına taşınacak; #{it.other.id} gizlenecek ve bağlantısı #{it.into.id}'e yönlenecek.
            Hiçbir kayıt silinmez ama bu ekrandan geri alınamaz.
          </p>
          <button type="button" className="btn-primary" onClick={merge} disabled={busy}>Evet, birleştir</button>{' '}
          <button type="button" onClick={() => setConfirming(false)} disabled={busy}>Vazgeç</button>
        </div>
      ) : (
        <button type="button" className="btn-primary" onClick={() => setConfirming(true)} disabled={busy}>Birleştir…</button>
      )}
    </li>
  )
}

function Rejected({ refreshKey, onReopened }: { refreshKey: number; onReopened: (msg: string) => void }) {
  const [open, setOpen] = useState(false)
  const [items, setItems] = useState<MergeReviewItem[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!open) return
    fetchRejectedMerges().then(setItems).catch((e: Error) => setError(e.message))
  }, [open, refreshKey])

  const reopen = async (id: number) => {
    try {
      await decideMerge(id, 'reopen')
      setItems((xs) => (xs ?? []).filter((x) => x.id !== id))
      onReopened(`Öneri #${id} yeniden incelemeye alındı.`)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <details className="merge-rejected" onToggle={(e) => setOpen((e.target as HTMLDetailsElement).open)}>
      <summary>Reddedilenler (geri alınabilir)</summary>
      {error && <p className="error" role="alert">{error}</p>}
      {open && !items && !error && <Loading />}
      {items && items.length === 0 && <p className="empty">Reddedilen öneri yok.</p>}
      {items && items.length > 0 && (
        <ul className="sources" data-testid="rejected-list">
          {items.map((it) => (
            <li key={it.id}>
              Öneri #{it.id}: <a href={`#/event/${it.into.id}`}>#{it.into.id}</a> {it.into.title} ↔ <a href={`#/event/${it.other.id}`}>#{it.other.id}</a> {it.other.title}{' '}
              <button type="button" onClick={() => reopen(it.id)}>Geri al</button>
            </li>
          ))}
        </ul>
      )}
    </details>
  )
}

export default function MergeReview() {
  const [items, setItems] = useState<MergeReviewItem[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [done, setDone] = useState<string[]>([])
  const [selected, setSelected] = useState<Set<number>>(new Set())
  const [confirmBatch, setConfirmBatch] = useState(false)
  const [busy, setBusy] = useState(false)
  const [rejectedKey, setRejectedKey] = useState(0)

  const reload = useCallback(() => {
    fetchMergeReview().then((xs) => {
      setItems(xs)
      setSelected((sel) => new Set([...sel].filter((id) => xs.some((x) => x.id === id))))
    }).catch((e: Error) => setError(e.message))
  }, [])
  useEffect(reload, [reload])

  const note = (msg: string) => setDone((d) => [...d, msg])
  const last = done.length > 0 ? done[done.length - 1] : null
  const toggle = (id: number) => setSelected((sel) => {
    const next = new Set(sel)
    if (next.has(id)) next.delete(id)
    else next.add(id)
    return next
  })

  const rejectSelected = async () => {
    setBusy(true)
    try {
      const ids = [...selected]
      await rejectMerges(ids)
      note(`${ids.length} öneri reddedildi; olaylar ayrı kalacak. "Reddedilenler" listesinden geri alınabilir.`)
      setItems((xs) => (xs ?? []).filter((x) => !selected.has(x.id)))
      setSelected(new Set())
      setConfirmBatch(false)
      setRejectedKey((k) => k + 1)
    } catch (e) {
      note(`Toplu ret yapılamadı, hiçbir öneri değişmedi: ${(e as Error).message}`)
    } finally {
      setBusy(false)
    }
  }

  if (error) return <p className="error" role="alert">Öneriler yüklenemedi: {error}</p>
  if (!items) return <Loading />

  const clusters = new Map<number, MergeReviewItem[]>()
  for (const it of items) {
    const key = it.cluster ?? it.into.id
    clusters.set(key, [...(clusters.get(key) ?? []), it])
  }

  return (
    <article>
      <h2>Birleştirme önerileri</h2>
      <p className="muted">
        Otomatik gruplamanın emin olamadığı olay çiftleri, birbirine bağlı olaylar kümeler hâlinde. Başlık benzerliği kanıt değildir:
        yalnız iki kayıt gerçekten aynı olayı anlatıyorsa birleştirin. Hiçbir öneri kendiliğinden seçili gelmez; toplu ret yalnız sizin
        işaretlediklerinizi kapsar ve geri alınabilir.
      </p>
      {done.length > 0 && (
        <ul className="notice" role="status" data-testid="merge-done">{done.map((d, i) => <li key={i}>{d}</li>)}</ul>
      )}
      {items.length === 0
        ? <p className="empty">Bekleyen öneri yok.</p>
        : (
          <>
            <p className="muted">{items.length} bekleyen öneri · {clusters.size} küme.</p>
            {[...clusters.entries()].map(([key, group]) => {
              const events = new Map<number, string>()
              group.forEach((it) => { events.set(it.into.id, it.into.title); events.set(it.other.id, it.other.title) })
              // No "select the whole cluster" button on purpose: on live data one cluster linked 15 events / 54 suggestions that mixed
              // genuine same-event pairs with unrelated ones, so cluster-wide selection would reject true matches. Context only.
              return (
                <section key={key} className="merge-cluster" data-testid="merge-cluster" aria-label={`Küme #${key}`}>
                  <h3>Küme: {events.size} olay · {group.length} öneri</h3>
                  <p className="muted">Küme yalnız bağlamdır: aynı kümedeki çiftler aynı olay olmayabilir; her öneriye ayrı karar verin.</p>
                  <ul className="muted merge-cluster-events">
                    {[...events.entries()].map(([id, title]) => <li key={id}><a href={`#/event/${id}`}>#{id}</a> {title}</li>)}
                  </ul>
                  <ul className="merge-list">
                    {group.map((it) => (
                      <Item key={it.id} it={it} selected={selected.has(it.id)} onToggle={() => toggle(it.id)}
                        onMerged={(msg) => { note(msg); reload() }} />
                    ))}
                  </ul>
                </section>
              )
            })}
          </>
        )}
      {/* The latest result is also shown in the sticky bar at the bottom, where the user clicked (the top list can be off-screen). */}
      {selected.size === 0 && last && (
        <p className="merge-batch" data-testid="merge-last" aria-hidden="true">{last}</p>
      )}
      {selected.size > 0 && (
        <div className="merge-batch" role="region" aria-label="Seçili öneriler">
          {last && <p className="muted" aria-hidden="true">Son işlem: {last}</p>}
          {confirmBatch ? (
            <div role="group" aria-label="Toplu reddi onayla">
              <p>
                {selected.size} öneri reddedilecek: öneri {[...selected].sort((a, b) => a - b).map((id) => `#${id}`).join(', ')}. Olaylar ayrı kalır,
                hiçbir kayıt silinmez; "Reddedilenler" listesinden geri alınabilir.
              </p>
              <button type="button" className="btn-primary" onClick={rejectSelected} disabled={busy}>Evet, {selected.size} öneriyi reddet</button>{' '}
              <button type="button" onClick={() => setConfirmBatch(false)} disabled={busy}>Vazgeç</button>
            </div>
          ) : (
            <>
              <span>{selected.size} öneri seçili.</span>{' '}
              <button type="button" className="btn-primary" onClick={() => setConfirmBatch(true)}>Seçilileri reddet…</button>{' '}
              <button type="button" onClick={() => setSelected(new Set())}>Seçimi temizle</button>
            </>
          )}
        </div>
      )}
      <Rejected refreshKey={rejectedKey} onReopened={(msg) => { note(msg); reload() }} />
    </article>
  )
}
