import { useEffect, useMemo, useState } from 'react'
import { fetchHumanReviewItems, saveHumanLabel } from './api'
import { Loading } from './components'
import { fmtDate, HUMAN_LABEL_TEXT as LABEL_TEXT, REVIEW_LAYER_TEXT as LAYER_TEXT } from './labels'
import type { HumanLabelValue, HumanReviewItem } from './types'

// M10.26: bağımsız insan değerlendirmesi (altın küme). Şimdiye kadarki kalite ölçümleri tek değerlendiricili (Claude) idi.
// Listeleme hiçbir şey yazmaz; etiket yalnız bir düğmeye tıklayınca yazılır ve sonradan değiştirilebilir.

const key = (i: HumanReviewItem) => `${i.analysis_id}:${i.layer}:${i.index}`

function Item({ it, onSaved }: { it: HumanReviewItem; onSaved: (it: HumanReviewItem) => void }) {
  const [note, setNote] = useState(it.note ?? '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const save = (label: HumanLabelValue) => {
    setBusy(true)
    setError(null)
    saveHumanLabel(it, label, note)
      .then((r) => onSaved({ ...it, label: r.label, note: r.note }))
      .catch((e: Error) => setError(`Kaydedilemedi: ${e.message}`))
      .finally(() => setBusy(false))
  }
  return (
    <li className="card" data-testid="review-item">
      <p className="muted">
        <span className="badge">{LAYER_TEXT[it.layer] ?? it.layer}</span>
        {it.refs.length > 0 && <> · dayanak: {it.refs.join(', ')}</>}
      </p>
      <p><strong>{it.text}{it.truncated && '…'}</strong></p>
      {it.truncated && (
        <p className="muted" data-testid="review-truncated">
          Kayıtta bu ifadenin yalnız ilk 120 karakteri saklanmış; kalan kısmı olmadan karar veremiyorsanız "Karar veremedim" seçin.
        </p>
      )}
      {it.evidence && <p className="muted">Modelin kaynaktan alıntısı: «{it.evidence}»</p>}
      {it.guard_reason && <p className="muted">Çıkarılma gerekçesi: {it.guard_reason}</p>}
      <div role="group" aria-label="Kaynak bu ifadeyi destekliyor mu?" className="inline-list">
        {(Object.keys(LABEL_TEXT) as HumanLabelValue[]).map((l) => (
          <button key={l} type="button" disabled={busy} aria-pressed={it.label === l} onClick={() => save(l)}>
            {LABEL_TEXT[l]}
          </button>
        ))}
      </div>
      <label className="review-note">
        Not (isteğe bağlı, etiketle birlikte kaydedilir)
        <input type="text" maxLength={400} value={note} onChange={(e) => setNote(e.target.value)} />
      </label>
      {it.label && <p className="muted" data-testid="review-saved">Kayıtlı etiket: {LABEL_TEXT[it.label]}</p>}
      {error && <p className="error" role="alert">{error}</p>}
    </li>
  )
}

export default function HumanReview() {
  const [items, setItems] = useState<HumanReviewItem[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [onlyOpen, setOnlyOpen] = useState(false)

  useEffect(() => {
    fetchHumanReviewItems().then(setItems).catch((e: Error) => setError(e.message))
  }, [])

  const groups = useMemo(() => {
    const m = new Map<number, HumanReviewItem[]>()
    for (const it of items ?? []) {
      if (onlyOpen && it.label) continue
      m.set(it.analysis_id, [...(m.get(it.analysis_id) ?? []), it])
    }
    return [...m.values()]
  }, [items, onlyOpen])

  const onSaved = (u: HumanReviewItem) => setItems((xs) => (xs ?? []).map((x) => (key(x) === key(u) ? u : x)))

  if (error) return <p className="error" role="alert">Değerlendirme listesi yüklenemedi: {error}</p>
  if (items === null) return <Loading />
  const labeled = items.filter((i) => i.label).length
  const counts = (Object.keys(LABEL_TEXT) as HumanLabelValue[]).map((l) => `${LABEL_TEXT[l]} ${items.filter((i) => i.label === l).length}`)

  return (
    <section aria-label="AI değerlendirmesi">
      <h2>AI analizlerinin insan değerlendirmesi</h2>
      <p>
        Her öğe için tek soru: <strong>kaynak bu ifadeyi destekliyor mu?</strong> Kaynakların başlığını ve kısa özetini
        açıp karar verin. Yalnız yerel modelin (DEMO olmayan) kayıtlı analizleri listelenir; olgu ve kaynak iddiaları kodla
        üretildiği için listede yoktur. "Korumanın çıkardığı yorum" için "Destekleniyor" demek korumanın fazla katı
        davrandığını gösterir.
      </p>
      <p data-testid="review-progress">
        Etiketlenen: {labeled} / {items.length} · {counts.join(' · ')}
      </p>
      <label>
        <input type="checkbox" checked={onlyOpen} onChange={(e) => setOnlyOpen(e.target.checked)} /> Yalnız etiketsizleri göster
      </label>
      {items.length === 0 && <p className="empty">Değerlendirilecek kayıtlı yerel model analizi yok.</p>}
      {groups.map((g) => {
        const a = g[0]
        return (
          <article key={a.analysis_id} className="card" data-testid="review-analysis">
            <h3><a href={`#/event/${a.event_id}`}>{a.event_title}</a></h3>
            <p className="muted">Analiz #{a.analysis_id} · {a.model} · istem {a.prompt_version} · {fmtDate(a.created_at)}</p>
            <details>
              <summary>Kaynaklar ({a.sources.length})</summary>
              <ul className="sources">
                {a.sources.map((s) => (
                  <li key={s.ref}>
                    <strong>{s.ref}</strong>{' '}
                    {s.url ? <a href={s.url} target="_blank" rel="noreferrer noopener">{s.title ?? s.url}</a> : s.title}
                    {s.publisher && <span className="muted"> · {s.publisher}</span>}
                    {s.excerpt && <div className="muted">{s.excerpt}</div>}
                  </li>
                ))}
              </ul>
            </details>
            <ul className="cards review-items">
              {g.map((it) => <Item key={key(it)} it={it} onSaved={onSaved} />)}
            </ul>
          </article>
        )
      })}
    </section>
  )
}
