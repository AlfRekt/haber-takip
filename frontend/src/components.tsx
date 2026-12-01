import { Children, Fragment, type ReactNode } from 'react'
import { IMPORTANCE_LEVEL_LABELS, TONE_HINT, TONE_LABELS, VERIFICATION_HINTS, VERIFICATION_LABELS, eventTone, importanceLevel } from './labels'
import type { VerificationStatus } from './types'

// Meta items as separate elements, spaced by CSS gap instead of " · " joiners.
// Each child is one item (null/false dropped). The plain space keeps items apart in textContent
// and for screen readers; flex hides it visually.
export function MetaItems({ children }: { children: ReactNode }) {
  const shown = Children.toArray(children).filter((x) => x !== '')
  return (
    <span className="inline-list">
      {shown.map((x, i) => <Fragment key={i}>{i > 0 && ' '}<span>{x}</span></Fragment>)}
    </span>
  )
}

export function Loading() {
  return <p className="loading" role="status">Yükleniyor…</p>
}

export function DemoBadge() {
  return <span className="badge demo">DEMO</span>
}

export function DemoBanner() {
  return (
    <div className="banner banner-demo" role="note">
      DEMO VERİSİ: “DEMO” rozetli olaylar, şirketler ve bağlantılar kurgusaldır; canlı haber değildir. Rozetsiz olaylar canlı kaynaklardan gelir.
    </div>
  )
}

// M8.6: text badge always carries the meaning; colour only repeats it.
export function ToneBadge({ eventType, kind }: { eventType?: string | null; kind?: string }) {
  const tone = eventTone(eventType, kind)
  if (!tone) return null
  return <span className={`badge tone-${tone}`} title={TONE_HINT} data-testid="tone-badge">{TONE_LABELS[tone]}</span>
}

// M8.6: score box coloured by importance level, with the level as visible text ("Önem", not "Etki").
// `plain`: no img role (inside a heading, where the text itself is the name).
export function ImportanceScore({ score, full, plain }: { score: number; full?: boolean; plain?: boolean }) {
  const n = Math.round(score)
  const level = importanceLevel(n)
  const name = IMPORTANCE_LEVEL_LABELS[level]
  const fig = full ? `${n}/100` : n
  return (
    <span className={`imp imp-${level}`}>
      {plain ? <span className="score">{fig}</span> : (
        <span className="score" role="img" title="Önem puanı (0-100)" aria-label={`Önem puanı ${n}/100 (${name}), fiyat tahmini değil`}>
          {fig}
        </span>
      )}{' '}
      <span className="imp-label" aria-hidden={plain ? undefined : true}>Önem: {name}</span>
    </span>
  )
}

export function VerificationBadge({ status }: { status: VerificationStatus }) {
  return <span className={`badge v-${status}`} title={VERIFICATION_HINTS[status]}>{VERIFICATION_LABELS[status]}</span>
}
