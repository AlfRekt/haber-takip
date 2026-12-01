import { Children, Fragment, type ReactNode } from 'react'
import { VERIFICATION_HINTS, VERIFICATION_LABELS } from './labels'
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

export function VerificationBadge({ status }: { status: VerificationStatus }) {
  return <span className={`badge v-${status}`} title={VERIFICATION_HINTS[status]}>{VERIFICATION_LABELS[status]}</span>
}
