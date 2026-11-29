import { useEffect, useState } from 'react'
import { EMPTY_FILTERS, fetchWeeklyReport, filtersToQuery, validateFilters, type Filters } from './api'
import { DemoBadge, DemoBanner, VerificationBadge } from './components'
import { CATEGORY_LABELS, KIND_LABELS, LEVEL_LABELS, VERIFICATION_LABELS, eventDateLabel, fmtEventDate, fmtIsoDay, fmtLastIngested, fmtPublished, LAST_INGESTED_LABEL, shiftIsoDay, summaryRepeatsTitle } from './labels'
import type { VerificationStatus, WeeklyReport } from './types'

interface Result {
  query: string
  report?: WeeklyReport
  error?: string
}

export default function EventList() {
  const [filters, setFilters] = useState<Filters>(EMPTY_FILTERS)
  const [result, setResult] = useState<Result | null>(null)
  const [companies, setCompanies] = useState<string[]>([])

  const rangeError = validateFilters(filters)
  const query = filtersToQuery(filters)

  useEffect(() => {
    if (rangeError) return // geçersiz aralıkta istek atılmaz
    let cancelled = false
    fetchWeeklyReport(query)
      .then((report) => {
        if (cancelled) return
        setResult({ query, report })
        if (report.available_companies?.length) setCompanies(report.available_companies)
      })
      .catch((e: Error) => !cancelled && setResult({ query, error: e.message }))
    return () => {
      cancelled = true
    }
  }, [query, rangeError])

  const set = (patch: Partial<Filters>) => setFilters((f) => ({ ...f, ...patch }))
  const loading = !rangeError && result?.query !== query
  const report = result?.report
  const anyFilter = query !== ''

  // M7.0: hafta gezinmesi gösterilen aralığı 7 gün kaydırır; bugünü geçen hafta yerine varsayılan haftaya (bugün dahil son 7 gün) döner.
  const start = report?.period_start
  const end = report?.period_end
  const today = report?.generated_at.slice(0, 10) ?? '' // sunucunun UTC günü (varsayılan haftayla aynı saat)
  const shiftWeek = (n: number) => {
    if (!start || !end) return
    const to = shiftIsoDay(end, n)
    set(to >= today ? { dateFrom: '', dateTo: '', allDates: false } : { dateFrom: shiftIsoDay(start, n), dateTo: to, allDates: false })
  }

  return (
    <>
      {report?.is_demo && <DemoBanner />}

      <form className="filters" onSubmit={(e) => e.preventDefault()} aria-label="Filtreler">
        <label>
          Başlangıç
          <input type="date" value={filters.dateFrom} onChange={(e) => set({ dateFrom: e.target.value })} />
        </label>
        <label>
          Bitiş
          <input type="date" value={filters.dateTo} onChange={(e) => set({ dateTo: e.target.value })} />
        </label>
        <label>
          Şirket
          <select value={filters.company} onChange={(e) => set({ company: e.target.value })}>
            <option value="">Tümü</option>
            {companies.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>
        <label>
          Önem
          <select value={filters.level} onChange={(e) => set({ level: e.target.value })}>
            <option value="">Tümü</option>
            {Object.entries(LEVEL_LABELS).map(([k, v]) => (
              <option key={k} value={k}>{v}</option>
            ))}
          </select>
        </label>
        <label>
          Kategori
          <select value={filters.category} onChange={(e) => set({ category: e.target.value })}>
            <option value="">Tümü</option>
            {Object.entries(CATEGORY_LABELS).map(([k, v]) => (
              <option key={k} value={k}>{v}</option>
            ))}
          </select>
        </label>
        <label>
          Veri
          <select value={filters.data} onChange={(e) => set({ data: e.target.value as Filters['data'] })}>
            <option value="">Varsayılan (canlı varsa yalnız canlı)</option>
            <option value="live">Yalnızca canlı</option>
            <option value="demo">Yalnızca DEMO</option>
            <option value="all">Hepsi (canlı + DEMO)</option>
          </select>
        </label>
        <label>
          Kayıt türü
          <select value={filters.kind} onChange={(e) => set({ kind: e.target.value as Filters['kind'] })}>
            <option value="">{KIND_LABELS.event}</option>
            <option value="document">{KIND_LABELS.document}</option>
            <option value="indicator">{KIND_LABELS.indicator}</option>
            <option value="all">Tümü</option>
          </select>
        </label>
        <button type="button" disabled={!anyFilter} onClick={() => setFilters(EMPTY_FILTERS)}>
          Filtreleri temizle
        </button>
      </form>

      {rangeError && <p className="error" role="alert">{rangeError}</p>}
      {!rangeError && result?.error && result.query === query && (
        <p className="error" role="alert">Rapor yüklenemedi: {result.error}</p>
      )}
      {loading && <p>Yükleniyor…</p>}

      {!rangeError && report && result?.query === query && (
        <>
          <nav className="period" aria-label="Dönem">
            <strong data-testid="period">
              Dönem:{' '}
              {start || end
                ? `${start ? fmtIsoDay(start) : '…'} – ${end ? fmtIsoDay(end) : '…'}`
                : 'Tüm tarihler'}
            </strong>{' '}
            <span className="muted">
              (olay tarihi, UTC{report.period_default ? '; varsayılan: bugün dahil son 7 gün' : ''})
            </span>{' '}
            <button type="button" disabled={!start || !end} onClick={() => shiftWeek(-7)}>◀ Önceki hafta</button>
            <button type="button" disabled={!start || !end || report.period_default || end >= today} onClick={() => shiftWeek(7)}>
              Sonraki hafta ▶
            </button>
            {start || end ? (
              <button type="button" onClick={() => set({ dateFrom: '', dateTo: '', allDates: true })}>Tüm tarihler</button>
            ) : (
              <button type="button" onClick={() => set({ dateFrom: '', dateTo: '', allDates: false })}>Bu hafta</button>
            )}
          </nav>

          <section className="exec">
            <h2>Yönetici özeti</h2>
            <p>{report.executive_summary}</p>
            {(report.top_events?.length ?? 0) > 0 && (
              <>
                <h3>Öne çıkan olaylar (önem puanına göre)</h3>
                <ol data-testid="top-events">
                  {report.top_events!.map((t) => (
                    <li key={t.id}>
                      <a href={`#/event/${t.id}`}>{t.title}</a>{' '}
                      <span className="muted">
                        · {CATEGORY_LABELS[t.category] ?? t.category} · {Math.round(t.importance_score)}/100 ·{' '}
                        {VERIFICATION_LABELS[t.verification_status] ?? t.verification_status}
                      </span>
                    </li>
                  ))}
                </ol>
              </>
            )}
            {report.events.length > 0 && (
              <>
                <p data-testid="category-counts">
                  <strong>Kategoriler:</strong>{' '}
                  {Object.entries(report.category_counts ?? {})
                    .map(([k, n]) => `${CATEGORY_LABELS[k] ?? k}: ${n}`)
                    .join(' · ')}
                </p>
                <p data-testid="verification-counts">
                  <strong>Doğrulama:</strong>{' '}
                  {Object.entries(report.verification_counts ?? {})
                    .map(([k, n]) => `${VERIFICATION_LABELS[k as VerificationStatus] ?? k}: ${n}`)
                    .join(' · ')}
                </p>
              </>
            )}
            <p className="muted">
              Önem puanı bir olasılık veya fiyat tahmini değildir; olayın izlenme önceliğini gösterir.
            </p>
          </section>

          {report.events.length === 0 && (
            <p className="empty" role="status">
              {report.filters_applied
                ? 'Seçilen filtrelere uyan olay yok. Filtreleri gevşetmeyi deneyin.'
                : report.period_default
                  ? 'Bu dönemde olay yok. Önceki haftaya veya “Tüm tarihler”e bakabilirsiniz.'
                  : 'Henüz olay yok.'}
            </p>
          )}

          <ul className="cards">
            {report.events.map((e) => (
              <li key={e.id} className="card">
                <div className="card-head">
                  {(e.kind ?? 'event') === 'event' && (
                    <span className="score" title="Önem puanı (0-100)">{Math.round(e.importance_score)}</span>
                  )}
                  <h3><a href={`#/event/${e.id}`}>{e.title}</a></h3>
                </div>
                {!summaryRepeatsTitle(e.title, e.summary) && <p>{e.summary}</p>}
                <div className="meta">
                  {e.is_demo && <DemoBadge />}
                  {e.kind === 'document' && <span className="badge" title="Rutin resmî belge; piyasa olayı değildir">Belge (olay değil)</span>}
                  {e.kind === 'indicator' && <span className="badge" title="Veri noktası; tek başına piyasa olayı değildir">Gösterge (olay değil)</span>}
                  {(e.revision_count ?? 0) > 0 && (
                    <span className="badge" title="Kaynak bu dönemin değerini sonradan değiştirdi; ilk alınan değer korunuyor">
                      Revize edildi ({e.revision_count})
                    </span>
                  )}
                  <span className="badge">{CATEGORY_LABELS[e.category] ?? e.category}</span>
                  {(e.kind ?? 'event') === 'event' && e.topic_label && (
                    <span className="badge" data-testid="topic-badge" title="Başlıktan kural tabanlı konu; önem puanı değildir">{e.topic_label}</span>
                  )}
                  <VerificationBadge status={e.verification_status} />
                  <span className="muted">
                    {eventDateLabel(e.event_type, e.kind)}: {fmtEventDate(e.event_date, e.event_date_precision)} · Yayın:{' '}
                    {fmtPublished(e.published_at)} · {e.source_count} kaynak
                  </span>
                  <span className="muted" data-testid="last-ingested">
                    {LAST_INGESTED_LABEL}: {fmtLastIngested(e.source_last_ingested_at)}
                  </span>
                </div>
                {e.companies.length > 0 && <p className="muted">Şirketler: {e.companies.join(', ')}</p>}
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  )
}
