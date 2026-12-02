import { useEffect, useState } from 'react'
import { fetchEvent } from './api'
import { DemoBadge, DemoBanner, ImportanceScore, Loading, MetaItems, ToneBadge, VerificationBadge } from './components'
import { CATEGORY_LABELS, SOURCE_TYPE_HINTS, SOURCE_TYPE_LABELS, eventDateLabel, eventDateMissing, EVENT_DATE_MISSING, EVENT_DATE_MISSING_HINT, fmtDate, fmtEventDate, fmtLastIngested, fmtPublished, LAST_INGESTED_LABEL, summaryRepeatsTitle } from './labels'
import AnalysisPanel from './AnalysisPanel'
import EventCongressPanel from './EventCongressPanel'
import RevisionHistory from './RevisionHistory'
import type { EventDetail as Detail } from './types'

export default function EventDetail({ id }: { id: number }) {
  const [event, setEvent] = useState<Detail | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchEvent(id).then(setEvent).catch((e: Error) => setError(e.message))
  }, [id])

  // Birleşmiş eski kayıt açıldıysa adres çubuğu hedef olayı göstersin (yeniden yükleme / hashchange yok)
  useEffect(() => {
    if (event?.redirected_from && window.location.hash === `#/event/${event.redirected_from}`) {
      window.history.replaceState(null, '', `#/event/${event.id}`)
    }
  }, [event])

  if (error) return <p className="error" role="alert">Olay yüklenemedi: {error}</p>
  if (!event) return <Loading />

  return (
    <article>
      {event.redirected_from != null && (
        <p className="notice" role="status" data-testid="merged-notice">
          Açtığınız kayıt (#{event.redirected_from}) aynı haberin kopyası olduğu için bu olayla (#{event.id}) birleştirildi.
          Kaynak makaleler bu olaya taşındı; hiçbiri silinmedi. Aynı başlıklı yayınlar bağımsız doğrulama sayılmaz.
        </p>
      )}
      {event.is_demo && <DemoBanner />}
      <h2>
        {event.title} {event.is_demo && <DemoBadge />}
      </h2>
      <div className="meta">
        <span className="badge">{CATEGORY_LABELS[event.category] ?? event.category}</span>
        <VerificationBadge status={event.verification_status} />
        <ToneBadge eventType={event.event_type} kind={event.kind} />
        {(event.kind ?? 'event') === 'event' && event.topic_label && <span className="badge" data-testid="topic-badge">{event.topic_label}</span>}
        {event.kind === 'document' && <span className="badge">Belge (olay değil)</span>}
        {event.kind === 'indicator' && <span className="badge">Gösterge (olay değil)</span>}
        <span className="muted" data-testid="event-date">
          {eventDateLabel(event.event_type, event.kind)}:{' '}
          {eventDateMissing(event.event_date_basis, event.kind)
            ? <span title={EVENT_DATE_MISSING_HINT}>{EVENT_DATE_MISSING}</span>
            : fmtEventDate(event.event_date, event.event_date_precision)}
        </span>
        <span className="muted">İlk yayın: {fmtPublished(event.published_at)}</span>
        <span className="muted" data-testid="last-ingested">
          {LAST_INGESTED_LABEL}: {fmtLastIngested(event.source_last_ingested_at)}
        </span>
      </div>

      <h3>{event.kind === 'indicator' ? 'Veri noktası' : event.kind === 'document' ? 'Belge' : 'Ne oldu?'}</h3>
      {summaryRepeatsTitle(event.title, event.summary)
        ? <p className="muted">Kaynak başlıktan ayrı bir özet vermiyor.</p>
        : <p>{event.summary}</p>}
      <p className="muted">
        <MetaItems>
          {`Şirketler: ${event.companies.join(', ') || '—'}`}
          {`Sektörler: ${event.sectors.join(', ') || '—'}`}
          {`Ülkeler: ${event.countries.join(', ') || '—'}`}
        </MetaItems>
      </p>

      {(event.kind ?? 'event') === 'event' && (
        <>
          <div className="reg reg-interp">
            <h3>Neden önemli? <span className="tag tag-interp">Yorum</span></h3>
            <p>{event.why_it_matters || <span className="muted">Bu olay için analiz henüz üretilmedi (M3).</span>}</p>
          </div>

          <div className="reg reg-interp">
            <h3>Olası piyasa etkisi <span className="tag tag-interp">Yorum · doğrulanmamış</span></h3>
            <p>{event.market_impact || <span className="muted">Analiz henüz üretilmedi.</span>}</p>
          </div>
        </>
      )}

      {(event.kind ?? 'event') === 'event' && <h3>Önem puanı: <ImportanceScore score={event.importance_score} full plain /></h3>}
      {(event.kind ?? 'event') === 'event' && (
      <table>
        <thead>
          <tr><th>Faktör</th><th>Ağırlık</th><th>Değer</th><th>Katkı</th></tr>
        </thead>
        <tbody>
          {event.score_factors.map((f) => (
            <tr key={f.key}>
              <td>{f.label}</td>
              <td>{Math.round(f.weight * 100)}%</td>
              <td>{f.value.toFixed(2)}</td>
              <td>{f.points}</td>
            </tr>
          ))}
        </tbody>
      </table>
      )}

      {event.observation && <RevisionHistory obs={event.observation} />}

      {event.classification_note && (
        <p className="muted" data-testid="classification-note">
          Sınıflandırma gerekçesi (kural tabanlı, başlığa dayanır; yorum değildir): {event.classification_note}
        </p>
      )}

      <h3>Doğrulama durumu</h3>
      <p><VerificationBadge status={event.verification_status} /> {event.verification_reason}</p>
      <p className="muted" data-testid="verification-scope">
        {event.verification_scope === 'document'
          ? 'Kapsam: bu kayıt resmî belgenin/verinin kendisidir. Belge doğrulaması, içerdiği beyanların veya haber iddialarının doğrulanması anlamına gelmez.'
          : event.has_primary_document
            ? 'Kapsam: olayla ilişkilendirilmiş bir resmî belge var, ancak bu belge haber iddialarının ayrıntılarını doğrulamaz; durum haber kaynaklarına göre belirlendi.'
            : 'Kapsam: haber iddiaları. Aşağıdaki kaynaklar bağımsızlık ölçütüne göre değerlendirildi.'}
      </p>

      {(event.related_suggestions ?? []).length > 0 && (
        <section data-testid="related-suggestions">
          <h3>Olası ilişkili kayıtlar <span className="tag">Öneri · birleştirilmedi</span></h3>
          <p className="muted">
            Aşağıdaki kayıtlar farklı kaynak ailelerinden (ör. şirket açıklaması ↔ haber) gelir ve aynı olayı anlatıyor olabilir.
            Başlık benzerliği kanıt değildir; kayıtlar ayrı tutuldu ve birbirinin kaynağı olarak sayılmadı.
          </p>
          <ul>
            {(event.related_suggestions ?? []).map((r) => (
              <li key={r.event_id}>
                <a href={`#/event/${r.event_id}`}>{r.title}</a>{' '}
                <span className="muted">({r.source_types.map((t) => SOURCE_TYPE_LABELS[t] ?? t).join(', ')})</span>
                <details>
                  <summary>Gerekçe</summary>
                  <p className="muted">{r.reasons.join('; ')}</p>
                </details>
              </li>
            ))}
          </ul>
        </section>
      )}

      <AnalysisPanel eventId={event.id} kind={event.kind} />

      <h3>Kaynaklar</h3>
      <ul className="sources">
        {event.sources.map((s) => (
          <li key={s.id} className={s.contradicts ? 'contradicts' : ''}>
            <div className="meta">
              <a href={s.url} target="_blank" rel="noreferrer noopener">{s.publisher}</a>{' '}
              <span className="badge" title={SOURCE_TYPE_HINTS[s.source_type]}>{SOURCE_TYPE_LABELS[s.source_type] ?? s.source_type}</span>
              {s.contradicts && <span className="badge v-disputed">Çelişiyor</span>}
              {s.wire_origin && <span className="muted">ajans kaynağı: {s.wire_origin}</span>}
            </div>
            {s.title && <div className="muted">Başlık: {s.title}</div>}
            {s.claim && <div>Kaynağın iddiası: {s.claim}</div>}
            <div className="muted">
              <MetaItems>
                {`Yayın: ${fmtPublished(s.published_at)}`}
                {s.first_seen_at && `kaynağın ilk görülme zamanı (yayın değil): ${fmtDate(s.first_seen_at)}`}
                {`Sisteme alınma: ${fmtDate(s.ingested_at)}`}
                {s.provider && `sağlayıcı: ${s.provider}`}
              </MetaItems>
            </div>
          </li>
        ))}
      </ul>

      <EventCongressPanel eventId={event.id} />
      {/* single in-page return link, at the end so it does not sit under the nav link to the same page */}
      <p><a href="#/">Haftalık rapora dön</a></p>
    </article>
  )
}
