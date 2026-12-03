import { useEffect, useState } from 'react'
import { fetchSources } from './api'
import { MetaItems } from './components'
import { fmtDate, unitWarning } from './labels'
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

// M4.2: "son alınma" = verinin sisteme son başarılı toplanma zamanı; haberlerin yayım tarihiyle karıştırılmamalı.
function freshnessWarning(s: SourceStatus): string | null {
  const lastOk = s.last_success_at ? `son başarılı alınma ${fmtDate(s.last_success_at)}` : 'hiç başarılı alınma yok'
  switch (s.freshness) {
    case 'stale':
      return `Uyarı: Bayat veri: ${lastOk}; ${s.stale_after_hours} saatlik eşik aşıldı. Bu kaynaktan yeni gelişmeler eksik olabilir.`
    case 'failing':
      return `Uyarı: Son toplama denemesi başarısız${s.last_error_at ? ` (${fmtDate(s.last_error_at)})` : ''}${s.last_error_message ? `: ${s.last_error_message}` : ''}. ${lastOk}.`
    case 'never_run':
      return 'Uyarı: Bu kaynaktan henüz hiç veri alınmadı; raporda bu kaynağın gelişmeleri yok.'
    default:
      return null
  }
}

const problemUnits = (s: SourceStatus) => (s.units ?? []).filter((u) => u.status !== 'ok')

export default function SourcesPanel() {
  const [sources, setSources] = useState<SourceStatus[] | null>(null)

  useEffect(() => {
    fetchSources()
      .then((s) => setSources(Array.isArray(s) ? s : null))
      .catch(() => setSources(null)) // durum paneli kritik değil; sessizce gizlenir
  }, [])

  if (!sources) return null
  const warnings = sources.filter((s) => freshnessWarning(s)).length
  const feedProblems = sources.reduce((n, s) => n + problemUnits(s).length, 0)
  return (
    <details className="sources-panel">
      <summary>Veri kaynakları ve durumları{warnings > 0 && <span className="source-warning"> Uyarı: {warnings} kaynakta güncellik uyarısı</span>}
        {feedProblems > 0 && <span className="source-warning"> Uyarı: {feedProblems} akışta sorun</span>}</summary>
      <ul>
        {sources.map((s) => (
          <li key={s.name}>
            <MetaItems>
              <><a href={s.terms_url} target="_blank" rel="noreferrer noopener">{s.display_name}</a>: {s.configured ? 'yapılandırıldı' : `devre dışı — ${s.config_hint ?? ''}`}</>
              {s.last_run && (
                <span className="muted">
                  son çalışma {fmtDate(s.last_run.finished_at)}: {STATUS_LABELS[s.last_run.status] ?? s.last_run.status}
                  {(s.last_run.status === 'ok' || s.last_run.status === 'partial') && ` (yeni kayıt ${s.last_run.new_events}, mevcut olaya eklenen ${s.last_run.attached}, tekrar ${s.last_run.duplicates})`}
                  {s.last_run.message && ` — ${s.last_run.message}`}
                </span>
              )}
              {s.freshness === 'fresh' && s.last_success_at && (
                <span className="muted">güncel (son alınma {fmtDate(s.last_success_at)})</span>
              )}
            </MetaItems>
            {freshnessWarning(s) && <div className="banner banner-warn source-warning" role="status">{freshnessWarning(s)}</div>}
            {s.units && s.units.length > 0 && (
              <p className="muted" data-testid="unit-summary">
                Akışlar: {s.units.length - problemUnits(s).length}/{s.units.length} sorunsuz (son toplama denemesine göre)
              </p>
            )}
            {problemUnits(s).map((u) => (
              <div key={u.key} className="banner banner-warn source-warning" role="status" data-testid="unit-warning">{unitWarning(u)}</div>
            ))}
          </li>
        ))}
      </ul>
      <p className="muted">Buradaki zamanlar verinin sisteme son alınma zamanıdır; haberlerin yayım tarihi değildir.</p>
      <p className="muted">
        Atıflar: U.S. Securities and Exchange Commission (sec.gov; EDGAR bildirimleri ve basın bültenleri); Board of Governors of the Federal Reserve System (federalreserve.gov; basın bültenleri); NVIDIA, AMD, Microsoft, Google ve Apple haber odaları/IR akışları (şirketlerin KENDİ açıklamalarıdır; bağımsız haber teyidi değildir); U.S. Energy Information Administration (EIA) verileri;
        Finnhub (haber toplayıcı; kişisel kullanım şartıyla, anahtar tanımlıysa; yalnızca başlık/bağlantı/yayıncı saklanır, yayıncılar bağımsız sayılmaz); haber keşfi için <a href="https://www.gdeltproject.org/" target="_blank" rel="noreferrer noopener">GDELT Project</a> ve
        Alpha Vantage. Bu veriler yatırım tavsiyesi değildir; indirilen her kayıt otomatik olarak doğrulanmış haber sayılmaz.
      </p>
    </details>
  )
}
