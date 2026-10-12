import { useEffect, useState } from 'react'
import { EMPTY_FILTERS, fetchWeeklyReport, filtersToQuery, validateFilters, type Filters } from './api'
import { DemoBadge, DemoBanner, VerificationBadge } from './components'
import { CATEGORY_LABELS, LEVEL_LABELS, fmtDate } from './labels'
import type { WeeklyReport } from './types'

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
          <section className="exec">
            <h2>Yönetici özeti</h2>
            <p>{report.executive_summary}</p>
            <p className="muted">
              Önem puanı bir olasılık veya fiyat tahmini değildir; olayın izlenme önceliğini gösterir.
            </p>
          </section>

          {report.events.length === 0 && (
            <p className="empty" role="status">
              {report.filters_applied
                ? 'Seçilen filtrelere uyan olay yok. Filtreleri gevşetmeyi deneyin.'
                : 'Henüz olay yok.'}
            </p>
          )}

          <ul className="cards">
            {report.events.map((e) => (
              <li key={e.id} className="card">
                <div className="card-head">
                  <span className="score" title="Önem puanı (0-100)">{Math.round(e.importance_score)}</span>
                  <h3><a href={`#/event/${e.id}`}>{e.title}</a></h3>
                </div>
                <p>{e.summary}</p>
                <div className="meta">
                  {e.is_demo && <DemoBadge />}
                  <span className="badge">{CATEGORY_LABELS[e.category] ?? e.category}</span>
                  <VerificationBadge status={e.verification_status} />
                  <span className="muted">
                    Olay: {fmtDate(e.event_date)} · Yayın: {fmtDate(e.published_at)} · {e.source_count} kaynak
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
