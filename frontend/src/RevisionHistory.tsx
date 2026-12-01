import { MetaItems } from './components'
import { fmtDate, fmtDay } from './labels'
import type { Observation, Revision } from './types'

const KIND_LABELS: Record<string, string> = {
  value: 'değer revize edildi',
  unit: 'yalnızca birim değişti',
  value_and_unit: 'değer ve birim değişti',
}

function changeCell(r: Revision) {
  if (r.difference !== null && r.units) return `${r.difference} ${r.units}`
  if (r.change_kind !== 'value') return 'karşılaştırılamaz (birim değişti)'
  return '—'
}

// Kaynak değeri ve birimi olduğu gibi gösterilir; birim yoksa uydurulmaz.
const withUnit = (v: string | null, u: string | null) => (v === null ? '—' : `${v} ${u ?? '(birim belirtilmemiş)'}`)

export default function RevisionHistory({ obs }: { obs: Observation }) {
  const revisions = obs.revisions.filter((r) => r.seq > 0)
  return (
    <section data-testid="revision-section" aria-label="Veri revizyonu">
      <h3>Veri revizyonu</h3>
      <table className="revisions">
        <tbody>
          <tr><th>Veri dönemi</th><td>{fmtDay(obs.period)}</td></tr>
          <tr>
            <th>İlk alınan değer</th>
            <td>{withUnit(obs.first_value, obs.first_units)} <span className="muted">· ilk alınma: {fmtDate(obs.first_seen_at)}</span></td>
          </tr>
          <tr>
            <th>Güncel değer</th>
            <td><MetaItems>{withUnit(obs.current_value, obs.units)}<span className="muted">son kontrol: {fmtDate(obs.last_checked_at)}</span></MetaItems></td>
          </tr>
        </tbody>
      </table>

      {obs.data_quality === 'unit_changed' && (
        <p className="banner banner-warn" role="alert">
          Veri kalitesi uyarısı: kaynak birimi bu dönem için değişti; eski ve yeni değerler doğrudan karşılaştırılamaz.
        </p>
      )}
      {obs.last_check_issue === 'unit_missing' && (
        <p className="banner banner-warn">Son kontrolde kaynak birim vermedi; mevcut kayıt korundu, birim uydurulmadı.</p>
      )}
      {obs.last_check_issue === 'invalid_value' && (
        <p className="banner banner-warn">Son kontrolde kaynak geçerli bir değer vermedi; mevcut kayıt korundu.</p>
      )}

      {revisions.length === 0 ? (
        <p className="muted" data-testid="no-revisions">Bu dönem için revizyon kaydedilmedi.</p>
      ) : (
        <table className="revisions" data-testid="revision-table">
          <thead>
            <tr><th>Tespit zamanı</th><th>Önceki değer</th><th>Yeni değer</th><th>Değişim</th><th>Tür</th></tr>
          </thead>
          <tbody>
            {revisions.map((r) => (
              <tr key={r.seq}>
                <td>{fmtDate(r.detected_at)}</td>
                <td>{withUnit(r.previous_value, r.previous_units)}</td>
                <td>{withUnit(r.value, r.units)}</td>
                <td>{changeCell(r)}</td>
                <td>{KIND_LABELS[r.change_kind] ?? r.change_kind}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {obs.derived_weekly_change && (
        <p className="muted" data-testid="derived-change">
          Haftalık değişim (türetilmiş; uygulama hesabı, kaynak alanı değil; güncel değerlerle):{' '}
          <strong>{obs.derived_weekly_change.value} {obs.derived_weekly_change.units}</strong>{' '}
          ({obs.derived_weekly_change.formula})
        </p>
      )}
      <p className="muted">
        Tespit zamanı, revizyonun yayın tarihi değildir; EIA revizyon yayın tarihini vermez. Değer sonradan revize
        edilirse daha önce alınmış raporlar farklı sonuç üretebilir; ilk alınan değer yukarıda korunur.
      </p>
      {obs.source_ref && (
        <p className="muted"><MetaItems>{`Kaynak: ${obs.series_id}, dönem ${fmtDay(obs.period)}`}<>resmî API referansı (çağırmak için anahtar gerekir): <code>{obs.source_ref}</code></></MetaItems></p>
      )}
    </section>
  )
}
