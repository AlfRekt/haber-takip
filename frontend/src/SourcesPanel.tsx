import { useEffect, useState } from 'react'
import { fetchSources } from './api'
import { fmtDate } from './labels'
import type { SourceStatus } from './types'

const STATUS_LABELS: Record<string, string> = {
  ok: 'başarılı',
  partial: 'kısmen başarılı',
  disabled: 'devre dışı',
  skipped_recent: 'yakın zamanda çalıştı, atlandı',
  rate_limited: 'istek sınırı',
  quota_exceeded: 'kota aşıldı',
  auth_error: 'kimlik/anahtar hatası',
  unavailable: 'bu planda kullanılamıyor',
  error: 'hata',
}

export default function SourcesPanel() {
  const [sources, setSources] = useState<SourceStatus[] | null>(null)

  useEffect(() => {
    fetchSources()
      .then((s) => setSources(Array.isArray(s) ? s : null))
      .catch(() => setSources(null)) // durum paneli kritik değil; sessizce gizlenir
  }, [])

  if (!sources) return null
  return (
    <details className="sources-panel">
      <summary>Veri kaynakları ve durumları</summary>
      <ul>
        {sources.map((s) => (
          <li key={s.name}>
            <a href={s.terms_url} target="_blank" rel="noreferrer noopener">{s.display_name}</a>:{' '}
            {s.configured ? 'yapılandırıldı' : `devre dışı — ${s.config_hint ?? ''}`}
            {s.last_run && (
              <span className="muted">
                {' '}· son çalışma {fmtDate(s.last_run.finished_at)}: {STATUS_LABELS[s.last_run.status] ?? s.last_run.status}
                {(s.last_run.status === 'ok' || s.last_run.status === 'partial') && ` (yeni kayıt ${s.last_run.new_events}, mevcut olaya eklenen ${s.last_run.attached}, tekrar ${s.last_run.duplicates})`}
                {s.last_run.message && ` — ${s.last_run.message}`}
              </span>
            )}
          </li>
        ))}
      </ul>
      <p className="muted">
        Atıflar: U.S. Securities and Exchange Commission (sec.gov; EDGAR bildirimleri ve basın bültenleri); Board of Governors of the Federal Reserve System (federalreserve.gov; basın bültenleri); NVIDIA, AMD, Microsoft, Google ve Apple haber odaları/IR akışları (şirketlerin KENDİ açıklamalarıdır; bağımsız haber teyidi değildir); U.S. Energy Information Administration (EIA) verileri;
        Finnhub (haber toplayıcı; kişisel kullanım şartıyla, anahtar tanımlıysa; yalnızca başlık/bağlantı/yayıncı saklanır, yayıncılar bağımsız sayılmaz); haber keşfi için <a href="https://www.gdeltproject.org/" target="_blank" rel="noreferrer noopener">GDELT Project</a> ve
        Alpha Vantage. Bu veriler yatırım tavsiyesi değildir; indirilen her kayıt otomatik olarak doğrulanmış haber sayılmaz.
      </p>
    </details>
  )
}
