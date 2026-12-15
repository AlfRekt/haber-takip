import { useEffect, useState, type ReactNode } from 'react'
import RevisionNotice from './RevisionNotice'
import { EMPTY_FILTERS, fetchWeeklyReport, filtersToQuery, validateFilters, type Filters } from './api'
import { DemoBadge, DemoBanner, ImportanceScore, Loading, MetaItems, ToneBadge, VerificationBadge } from './components'
import { IMPORTANCE_HIGH_MIN, IMPORTANCE_MEDIUM_MIN, TONE_LABELS, eventTone, importanceLevel, CATEGORY_LABELS, KIND_LABELS, LEVEL_LABELS, VERIFICATION_LABELS, eventDateLabel, eventDateMissing, EVENT_DATE_MISSING, EVENT_DATE_MISSING_HINT, fmtDate, fmtEventDate, fmtIsoDay, fmtLastIngested, fmtPublished, LAST_INGESTED_LABEL, shiftIsoDay, summaryRepeatsTitle } from './labels'
import type { EventSummary, WeeklyReport } from './types'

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
  const fresh = !rangeError && report && result?.query === query

  // M7.0: hafta gezinmesi gösterilen aralığı 7 gün kaydırır; bugünü geçen hafta yerine varsayılan haftaya (bugün dahil son 7 gün) döner.
  const start = report?.period_start
  const end = report?.period_end
  const today = report?.generated_at.slice(0, 10) ?? '' // sunucunun UTC günü (varsayılan haftayla aynı saat)
  const shiftWeek = (n: number) => {
    if (!start || !end) return
    const to = shiftIsoDay(end, n)
    set(to >= today ? { dateFrom: '', dateTo: '', allDates: false } : { dateFrom: shiftIsoDay(start, n), dateTo: to, allDates: false })
  }

  // M8.3: period bar sits above the always-open filters; it still renders only for the current report.
  const periodBar = report && (
    <nav className="period" aria-label="Dönem">
      <strong data-testid="period">
        Dönem:{' '}
        {start || end
          ? `${start ? fmtIsoDay(start) : '…'} – ${end ? fmtIsoDay(end) : '…'}`
          : 'Tüm tarihler'}
      </strong>{' '}
      <span className="muted">
        (olay tarihi; kaynakta yoksa yayın zamanı, UTC{report.period_default ? '; varsayılan: bugün dahil son 7 gün' : ''})
      </span>{' '}
      <button type="button" disabled={!start || !end} onClick={() => shiftWeek(-7)}>Önceki hafta</button>
      <button type="button" disabled={!start || !end || report.period_default || end >= today} onClick={() => shiftWeek(7)}>
        Sonraki hafta
      </button>
      {start || end ? (
        <button type="button" onClick={() => set({ dateFrom: '', dateTo: '', allDates: true })}>Tüm tarihler</button>
      ) : (
        <button type="button" onClick={() => set({ dateFrom: '', dateTo: '', allDates: false })}>Bu hafta</button>
      )}
    </nav>
  )

  return (
    <>
      {report?.is_demo && <DemoBanner />}

      {fresh && periodBar}

      <RevisionNotice />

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
      {loading && <Loading />}

      {fresh && (
        <>
          <section className="exec">
            <h2>Yönetici özeti</h2>
            <p>{report.executive_summary}</p>
            {report.events.length > 0 && <ColorLegend />}
            {(report.top_events?.length ?? 0) > 0 && (
              <>
                <h3>Öne çıkan olaylar (önem puanına göre)</h3>
                <ol className="top-events" data-testid="top-events">
                  {report.top_events!.map((t) => (
                    <li key={t.id}>
                      <MetaItems>
                        <a href={`#/event/${t.id}`}>{t.title}</a>
                        <span className="muted">{CATEGORY_LABELS[t.category] ?? t.category}</span>
                        <span className="muted">{VERIFICATION_LABELS[t.verification_status] ?? t.verification_status}</span>
                      </MetaItems>{' '}
                      <span className="top-score"><ImportanceScore score={t.importance_score} full /></span>
                    </li>
                  ))}
                </ol>
              </>
            )}
            {report.events.length > 0 && (
              <div className="counts">
                <CountTable testId="category-counts" caption="Kategoriler" labels={CATEGORY_LABELS} counts={report.category_counts} />
                <CountTable testId="verification-counts" caption="Doğrulama" labels={VERIFICATION_LABELS} counts={report.verification_counts} />
              </div>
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
            {report.events.map((e) => <EventCard key={e.id} e={e} />)}
          </ul>

          {(report.continuing_events?.length ?? 0) > 0 && (
            // "7 gün" = backend routers/events.py CONTINUING_MAX_DAYS
            <section className="continuing" data-testid="continuing-events">
              <h2>Bu dönemde haberi süren önceki olaylar</h2>
              <p className="muted">
                Olay tarihi seçili dönemden önce (en fazla 7 gün), ama dönem içinde yeni kaynak yayımlandı (yayın zamanı;
                alınma zamanı sayılmaz). Olay tarihi, önem puanı ve doğrulama değişmedi; yukarıdaki sayımlara ve öne çıkanlara dahil değildir.
              </p>
              <ul className="cards">
                {report.continuing_events!.map((e) => (
                  <EventCard key={e.id} e={e} badge={
                    <span className="badge" data-testid="continuing-badge" title={`Dönemdeki en yeni kaynak: ${fmtDate(e.last_source_published_at)}`}>
                      {/* event_date comes from the first publication when the source gives no event date (M10.9) */}
                      {!eventDateMissing(e.event_date_basis, e.kind) ? 'Olay tarihi' : e.event_date_basis === 'first_seen' ? 'İlk görülme' : 'İlk yayın'}{' '}{fmtEventDate(e.event_date, 'date')}; bu dönemde {e.sources_in_period} yeni kaynak
                    </span>
                  } />
                ))}
              </ul>
            </section>
          )}
        </>
      )}
    </>
  )
}

function EventCard({ e, badge }: { e: EventSummary; badge?: ReactNode }) {
  return (
    <li className={cardClass(e.event_type, e.kind, e.importance_score)}>
      <div className="card-head">
        {(e.kind ?? 'event') === 'event' && <ImportanceScore score={e.importance_score} />}
        <h3><a href={`#/event/${e.id}`}>{e.title}</a></h3>
        <VerificationBadge status={e.verification_status} />
      </div>
      <div className="card-tags">
        {badge}
        {e.is_demo && <DemoBadge />}
        <ToneBadge eventType={e.event_type} kind={e.kind} />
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
      </div>
      {!summaryRepeatsTitle(e.title, e.summary) && <p>{e.summary}</p>}
      {/* whitespace between dt and dd keeps "Label: value" in textContent; grid layout ignores it */}
      <dl className="meta-list">
        <div data-testid="event-date"><dt>{eventDateLabel(e.event_type, e.kind)}:</dt> <dd>{eventDateMissing(e.event_date_basis, e.kind)
          ? <span className="muted" title={EVENT_DATE_MISSING_HINT}>{EVENT_DATE_MISSING}</span>
          : fmtEventDate(e.event_date, e.event_date_precision)}</dd></div>
        <div><dt>Yayın:</dt> <dd>{fmtPublished(e.published_at)}</dd></div>
        <div><dt>Kaynak sayısı:</dt> <dd>{e.source_count}</dd></div>
        <div data-testid="last-ingested"><dt>{LAST_INGESTED_LABEL}:</dt> <dd>{fmtLastIngested(e.source_last_ingested_at)}</dd></div>
      </dl>
      {e.companies.length > 0 && <p className="muted">Şirketler: {e.companies.join(', ')}</p>}
    </li>
  )
}

// M8.6: tone stripe for event types, accent edge for high importance (always next to text badges).
const cardClass = (eventType: string, kind: string | undefined, score: number) => {
  const isEvent = (kind ?? 'event') === 'event'
  const tone = eventTone(eventType, kind)
  return ['card', tone && `tone-${tone}`, isEvent && importanceLevel(score) === 'high' && 'card-high'].filter(Boolean).join(' ')
}

function ColorLegend() {
  return (
    <div className="legend" data-testid="color-legend">
      <p>
        <strong>Renkler:</strong>{' '}
        <span className="badge tone-negative">{TONE_LABELS.negative}</span>{' '}
        <span className="badge tone-positive">{TONE_LABELS.positive}</span>{' '}
        olay türüne göre (kural tabanlı); belge, gösterge ve diğer türler renksizdir.
      </p>
      <p>
        <strong>Önem:</strong>{' '}
        <span className="imp imp-low"><span className="score">Düşük &lt;{IMPORTANCE_MEDIUM_MIN}</span></span>{' '}
        <span className="imp imp-medium"><span className="score">Orta {IMPORTANCE_MEDIUM_MIN}–{IMPORTANCE_HIGH_MIN - 1}</span></span>{' '}
        <span className="imp imp-high"><span className="score">Yüksek ≥{IMPORTANCE_HIGH_MIN}</span></span>
      </p>
      <p className="muted">Renkler olay türünü ve önem puanını gösterir; fiyat yönü tahmini değildir.</p>
    </div>
  )
}

function CountTable({ testId, caption, labels, counts }: {
  testId: string
  caption: string
  labels: Record<string, string>
  counts?: Partial<Record<string, number>>
}) {
  return (
    <table className="count-table" data-testid={testId}>
      <caption>{caption}</caption>
      <tbody>
        {Object.entries(counts ?? {}).map(([k, n]) => (
          <tr key={k}>
            <th scope="row">{labels[k] ?? k}</th>
            <td>{n}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
