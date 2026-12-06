import { useEffect, useState } from 'react'
import { fetchRecentRevisions } from './api'
import { fmtDate, fmtDay } from './labels'
import type { RecentRevision } from './types'

export const REVISION_NOTICE_DAYS = 7

function change(r: RecentRevision): string {
  if (r.difference !== null && r.units) return `${r.difference} ${r.units}`
  return 'karşılaştırılamaz (birim değişti)'
}

const withUnit = (v: string | null, u: string | null) => (v === null ? '—' : `${v} ${u ?? '(birim belirtilmemiş)'}`)

// M10.25: göstergeler varsayılan raporda yok; son günlerde TESPİT edilen revizyonlar burada duyurulur.
// Revizyon yoksa veya istek başarısızsa hiçbir şey gösterilmez (rapor bundan etkilenmez).
export default function RevisionNotice() {
  const [items, setItems] = useState<RecentRevision[]>([])
  useEffect(() => {
    let alive = true
    fetchRecentRevisions(REVISION_NOTICE_DAYS)
      .then((r) => alive && setItems(Array.isArray(r) ? r : []))
      .catch(() => alive && setItems([]))
    return () => {
      alive = false
    }
  }, [])
  if (items.length === 0) return null
  return (
    <section className="banner banner-warn" role="status" aria-label="Veri revizyonu bildirimi" data-testid="revision-notice">
      <p>
        Son {REVISION_NOTICE_DAYS} günde {items.length} gösterge değerinin kaynakta revize edildiği tespit edildi.
        Tespit zamanı kaynağın revizyon yayın zamanı değildir (EIA bunu vermez).
      </p>
      <ul>
        {items.map((r, i) => {
          const label = `${r.series_title} — ${fmtDay(r.period)}`
          return (
            <li key={`${r.series_id}-${r.period}-${r.detected_at}-${i}`}>
              {r.is_demo && <strong>DEMO · </strong>}
              {r.event_id !== null ? <a href={`#/event/${r.event_id}`}>{label}</a> : label}
              {': '}
              {withUnit(r.previous_value, r.previous_units)} → {withUnit(r.value, r.units)} (değişim: {change(r)});
              {' '}tespit: {fmtDate(r.detected_at)}
              {r.data_quality === 'unit_changed' && ' — Uyarı: birim değişti, değerler doğrudan karşılaştırılamaz.'}
            </li>
          )
        })}
      </ul>
    </section>
  )
}
