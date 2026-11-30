import { VERIFICATION_HINTS, VERIFICATION_LABELS } from './labels'
import type { VerificationStatus } from './types'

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
