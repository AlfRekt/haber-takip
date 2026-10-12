import { VERIFICATION_LABELS } from './labels'
import type { VerificationStatus } from './types'

export function DemoBadge() {
  return <span className="badge demo">DEMO</span>
}

export function DemoBanner() {
  return (
    <div className="banner" role="note">
      DEMO VERİSİ: Bu sayfadaki şirketler, olaylar ve bağlantılar kurgusaldır; canlı haber değildir.
    </div>
  )
}

export function VerificationBadge({ status }: { status: VerificationStatus }) {
  return <span className={`badge v-${status}`}>{VERIFICATION_LABELS[status]}</span>
}
