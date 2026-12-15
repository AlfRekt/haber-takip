import { useEffect, useState } from 'react'
import { createAnalysis, fetchAnalysis, fetchProviders } from './api'
import { MetaItems, VerificationBadge } from './components'
import {
  DIRECTION_ARROWS, DIRECTION_LABELS, INTERP_TAG, LEGACY_PREDICTION_NOTE, PREDICTION_TAG, SOURCE_TYPE_HINTS, SOURCE_TYPE_LABELS, fmtDate, textCheckLabel,
} from './labels'
import type { AnalysisSourceRef, ClaimVerification, EventAnalysis, InterpretationKind, ProviderInfo } from './types'

const KIND_LABELS: Record<InterpretationKind, string> = {
  why_it_matters: 'Neden önemli?',
  affected: 'Etkilenebilecek şirket ve sektörler',
  mechanism: 'Olası etki mekanizması',
  scenario_positive: 'Olası olumlu senaryo',
  scenario_negative: 'Olası olumsuz senaryo',
  // M10.55: intent/cause/likelihood the source does not state; hedged, never attributed to the source
  inference: 'Yapay zekâ çıkarımı (kaynakta yazmıyor)',
}
const SUPPORT_LABELS = { insufficient: 'Yetersiz', limited: 'Sınırlı (bağımsız teyit yok)', adequate: 'Yeterli (≥2 bağımsız kaynak)' }

// Sağlayıcı listesi alınamazsa (eski sunucu vb.) yalnızca mock (DEMO) varsayılır: eski davranış korunur.
const FALLBACK_PROVIDERS: ProviderInfo[] = [
  { name: 'mock', label: 'Mock sağlayıcı (DEMO)', model: 'mock-template-1', is_demo: true, external: false, default: true, available: true, detail: null },
]

// Her ifadenin kaynağı: [S1] bağlantıları; kaynak yoksa ifade zaten gösterilmez (sunucu doğrular).
function Cites({ refs, sources }: { refs: string[]; sources: AnalysisSourceRef[] }) {
  return (
    <span className="cites">
      {refs.map((r) => {
        const s = sources.find((x) => x.ref === r)
        return s ? (
          <a key={r} href={s.url} target="_blank" rel="noreferrer noopener" title={`${s.publisher} — ${s.title ?? ''}`}>[{r}]</a>
        ) : (
          <span key={r} className="muted">[{r}?]</span>
        )
      })}
    </span>
  )
}

// M10.53: an empty model section says why — guards removed what the model wrote, or there is no record of anything.
type UnknownItem = EventAnalysis['content']['unknowns'][number]
function EmptySectionStatus({ unknowns, layer, noun, testId }: { unknowns: UnknownItem[]; layer: string; noun: string; testId: string }) {
  const removed = unknowns.filter((u) => u.origin === 'guard' && u.layer === layer)
  if (removed.length === 0) {
    return (
      <p className="notice" role="note" data-testid={testId} data-removed={0}>
        Model bu olay için {noun} üretmemiş görünüyor: korumaların çıkardığı bir {noun} kaydı da yok (nedeni kaydedilmemiş).
      </p>
    )
  }
  return (
    <div className="notice" role="note" data-testid={testId} data-removed={removed.length}>
      Model {removed.length} {noun} üretti; korumalar {removed.length === 1 ? 'bunu' : 'hepsini'} çıkardı (ayrıntı: 6. bölüm). Neden:
      <ul>{[...new Set(removed.map((u) => u.reason))].map((r) => <li key={r}>{r}</li>)}</ul>
    </div>
  )
}

const BASIS_LABELS: Record<string, string> = {
  source_contradiction: 'Kaynak çelişkisi',
  logical_limit: 'Mantıksal sınırlama',
  no_counter_evidence: 'Karşıt kanıt yok',
}

// Kaynak üst verisinde geçmeyen özel isimler: modelin kendi bilgisi, kaynaktan doğrulanmamış.
function Ungrounded({ terms }: { terms?: string[] }) {
  if (!terms || terms.length === 0) return null
  return (
    <span className="badge" data-testid="ungrounded-terms" title="Bu isimler kaynak başlıklarında/üst verisinde geçmiyor; modelin kendi bilgisinden gelmiş olabilir ve doğrulanmamıştır">
      kaynakta geçmeyen terimler: {terms.join(', ')}
    </span>
  )
}

/** M10.18: ifade düzeyinde doğrulama — yalnız bu ifadenin atıf yaptığı kaynaklar sayılır. */
function ClaimStatus({ v }: { v?: ClaimVerification | null }) {
  if (!v) return null
  const tc = textCheckLabel(v.text_check)
  return (
    <span className="claim-status" data-testid="claim-status">
      <VerificationBadge status={v.status} />
      {tc && <span className={tc.warn ? 'badge v-disputed' : 'badge'} data-testid="claim-text-check">{tc.text}</span>}
      <small className="muted"> {v.reason}</small>
    </span>
  )
}

export default function AnalysisPanel({ eventId, kind }: { eventId: number; kind?: string }) {
  const isEvent = (kind ?? 'event') === 'event'
  const [providers, setProviders] = useState<ProviderInfo[] | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  // Sonuç, hangi (olay, sağlayıcı) için geldiğiyle birlikte tutulur; böylece seçim değişince eski sonuç görünmez ve
  // effect içinde eşzamanlı setState gerekmez (yalnızca asenkron sonuçta).
  const [result, setResult] = useState<{ key: string; analysis: EventAnalysis | null; error: string | null } | null>(null)
  const [busy, setBusy] = useState(false)
  const key = `${eventId}:${selected ?? ''}`
  const loaded = result?.key === key
  const analysis = loaded ? result.analysis : null
  const error = loaded ? result.error : null

  // 1) Sağlayıcı listesi (analiz ÜRETMEZ; yalnızca hangi sağlayıcıların kullanılabilir olduğunu sorar)
  useEffect(() => {
    if (!isEvent) return
    fetchProviders()
      .then((p) => {
        const list = p.length > 0 ? p : FALLBACK_PROVIDERS
        setProviders(list)
        setSelected((list.find((x) => x.default) ?? list[0]).name)
      })
      .catch(() => {
        setProviders(FALLBACK_PROVIDERS)
        setSelected('mock')
      })
  }, [eventId, isEvent])

  // 2) Seçili sağlayıcının KAYITLI analizi (varsa). Sayfa açılışında üretim yok.
  useEffect(() => {
    if (!isEvent || !selected) return
    let cancelled = false
    const k = `${eventId}:${selected}`
    fetchAnalysis(eventId, selected)
      .then((a) => !cancelled && setResult({ key: k, analysis: a, error: null }))
      .catch((e: Error) => !cancelled && setResult({ key: k, analysis: null, error: e.message }))
    return () => {
      cancelled = true
    }
  }, [eventId, isEvent, selected])

  if (!isEvent || !providers || !selected) return null
  const current = providers.find((p) => p.name === selected) ?? providers[0]

  const generate = () => {
    setBusy(true)
    setResult({ key, analysis: null, error: null })
    createAnalysis(eventId, selected)
      .then((a) => setResult({ key, analysis: a, error: null }))
      .catch((e: Error) => setResult({ key, analysis: null, error: e.message }))
      .finally(() => setBusy(false))
  }

  const picker = providers.length > 1 && (
    <div role="group" aria-label="Analiz sağlayıcısı" data-testid="provider-picker" className="meta">
      {providers.map((p) => (
        <button key={p.name} type="button" aria-pressed={p.name === selected} disabled={busy} onClick={() => setSelected(p.name)}
          title={p.available ? '' : (p.detail ?? 'kullanılamıyor')}>
          {p.label}{p.available ? '' : ' (kullanılamıyor)'}
        </button>
      ))}
    </div>
  )

  const generateBox = (
    <>
      {current.is_demo ? (
        <p className="muted">
          Bu olay için analiz henüz üretilmedi. Seçili sağlayıcı <b>MOCK (DEMO)</b>: gerçek yapay zekâ değildir, dış servis çağrılmaz,
          çıktı şablon cümleler içerir.
        </p>
      ) : (
        <p className="muted">
          Bu olay için analiz henüz üretilmedi. Seçili sağlayıcı <b>{current.label}</b>: kaynakların yalnızca başlık, yayıncı, tür ve tarih bilgisi
          {current.external ? ' dış bir servise gönderilir' : ' bu bilgisayardaki modele gönderilir (veri bilgisayardan çıkmaz)'}; haber gövdesi yoktur.
          Model çıktısı doğrulanmış gerçek değildir.
        </p>
      )}
      {!current.available && <p className="error" role="note" data-testid="provider-unavailable">{current.detail ?? 'Sağlayıcı şu an kullanılamıyor.'}</p>}
      <button type="button" className="btn-primary" onClick={generate} disabled={busy || !current.available}>
        {busy ? 'Üretiliyor…' : current.is_demo ? 'Mock analiz oluştur (DEMO)' : `${current.label} ile analiz oluştur`}
      </button>
      {busy && (
        <p role="status" data-testid="analysis-loading" className="muted">
          {current.is_demo ? 'Üretiliyor…' : 'Yerel model çalışıyor… bu işlem birkaç on saniye sürebilir; sayfadan ayrılmayın. İstek tekrar denenmez.'}
        </p>
      )}
      {error && <p className="error" role="alert" data-testid="analysis-error">{error}</p>}
    </>
  )

  if (!loaded) {
    return (
      <section data-testid="analysis-section">
        <h3>Detaylı analiz</h3>
        {picker}
        <p className="muted" data-testid="analysis-fetching">Kayıtlı analiz kontrol ediliyor…</p>
      </section>
    )
  }

  if (!analysis) {
    return (
      <section data-testid="analysis-section">
        <h3>Detaylı analiz</h3>
        {picker}
        {generateBox}
      </section>
    )
  }

  const { meta, content: c, sources } = analysis
  const byKind = (k: InterpretationKind) => c.interpretations.filter((i) => i.kind === k)
  return (
    <section data-testid="analysis-section">
      <h3>
        Detaylı analiz{' '}
        {meta.is_demo ? <span className="badge demo">DEMO</span> : <span className="badge" data-testid="analysis-ai-badge">Yapay zekâ: {meta.provider}</span>}
      </h3>
      {picker}
      {/* "Bu analiz hakkında": fixed order DEMO, AI, no body, stale */}
      <div className="about-analysis" role="group" aria-label="Bu analiz hakkında" data-testid="analysis-about">
        {meta.is_demo && (
          <div className="banner banner-demo" role="note" data-testid="analysis-demo-banner">
            DEMO / MOCK ANALİZ: bu çıktıyı gerçek bir yapay zekâ üretmedi. Yorum cümleleri şablondur ([ŞABLON]); yalnızca saklanan kaynak
            üst verisinden (başlık, yayıncı, tarih) olgu çıkarır. Yatırım tavsiyesi değildir.
          </div>
        )}
        {!meta.is_demo && (
          <div className="banner banner-ai" role="note" data-testid="analysis-real-banner">
            Bu analiz bir yapay zekâ sağlayıcısı ({meta.provider}/{meta.model}) tarafından üretildi; yorumlar kesin değildir ve hata içerebilir.
            {meta.external
              ? ' Sağlayıcıya yalnızca kaynakların başlık, bağlantı, yayıncı, tür ve tarih bilgisi gönderildi (haber gövdesi gönderilmedi).'
              : meta.excerpt_available
                ? ' Yerel model: veri bu bilgisayardan çıkmadı (haber gövdesi yok; başlık, yayıncı, tür, tarih ve bazı kaynaklarda yayıncının kısa özeti modele verildi).'
                : ' Yerel model: veri bu bilgisayardan çıkmadı (haber gövdesi zaten yok; yalnızca başlık, yayıncı, tür ve tarih modele verildi).'}{' '}
            <b>Model çıktısı doğrulanmış gerçek değildir:</b> "olgu" satırları bile modelin yalnızca başlık/üst veriden çıkardığı ifadelerdir;
            yorumlar, senaryolar ve karşı argümanlar tahmindir. Yatırım tavsiyesi değildir.
          </div>
        )}
        {!meta.body_available && (
          <p className="banner banner-warn" role="note" data-testid="analysis-title-only">
            {meta.excerpt_available ? (
              <>
                <b>Haber gövdesi yok:</b> bu analiz kaynak başlıklarına, üst verisine ve bazı kaynaklarda yayıncının kısa özetine (en çok 280 karakter)
                dayanır. Özet tam metin değildir; çıkarımlar <b>spekülatiftir</b> ve kaynaklar bu ilişkileri açıkça yazmıyor olabilir.
              </>
            ) : (
              <>
                <b>Haber gövdesi yok:</b> bu analiz yalnızca kaynak başlıklarına ve üst verisine dayanır. Başlıktan yapılan çıkarımlar <b>spekülatiftir</b>;
                kaynaklar bu ilişkileri açıkça yazmıyor olabilir.
              </>
            )}
          </p>
        )}
        {meta.stale && (
          <p className="banner banner-warn" role="note" data-testid="analysis-stale">
            Bu analizden sonra olayın kaynakları değişti; gösterilen analiz güncel olmayabilir.
          </p>
        )}
      </div>
      {error && <p className="error" role="alert" data-testid="analysis-error">{error}</p>}
      {busy && (
        <p role="status" data-testid="analysis-loading" className="muted">
          {current.is_demo ? 'Üretiliyor…' : 'Yerel model çalışıyor… bu işlem birkaç on saniye sürebilir; sayfadan ayrılmayın.'}
        </p>
      )}
      {meta.stale && (
        <button type="button" className="btn-primary" onClick={generate} disabled={busy || !current.available}>
          {busy ? 'Üretiliyor…' : current.is_demo ? 'Güncel kaynaklarla yeniden üret (mock)' : 'Güncel kaynaklarla yeniden üret'}
        </button>
      )}

      <div className="reg reg-fact">
        <h4>1. Ne oldu? <span className="tag">Kaynaktan okunan olgu</span></h4>
        <ul data-testid="analysis-facts">
          {c.facts.map((f, i) => <li key={i}>{f.text} <Cites refs={f.source_refs} sources={sources} /> <ClaimStatus v={f.verification} /></li>)}
          {c.facts.length === 0 && <li className="muted">Kaynakla desteklenen olgu yok.</li>}
        </ul>
      </div>

      <div className="reg reg-claim">
        <h4>2. Kaynakların iddiaları <span className="tag">Kaynağın iddiası</span></h4>
        <ul data-testid="analysis-claims">
          {c.source_claims.map((s, i) => (
            <li key={i}>
              <b>{s.attributed_to}</b> iddiası: {s.text} <Cites refs={s.source_refs} sources={sources} />{' '}
              {s.verification ? <ClaimStatus v={s.verification} /> : <span className="badge">{s.verified ? 'doğrulandı' : 'doğrulanmadı'}</span>}
            </li>
          ))}
          {c.source_claims.length === 0 && <li className="muted">Kaynak iddiası yok.</li>}
        </ul>
      </div>

      <div className="reg reg-interp">
        <h4>3. Yapay zekâ yorumu <span className="tag tag-interp">{INTERP_TAG}</span></h4>
        {(Object.keys(KIND_LABELS) as InterpretationKind[]).map((k) => (
          byKind(k).length > 0 && (
            <div key={k} data-testid={`analysis-${k}`}>
              <h5>{KIND_LABELS[k]}</h5>
              <ul>
                {byKind(k).map((i, n) => (
                  <li key={n}>
                    {i.generic && <span className="badge" data-testid="generic-badge" title="Kodla üretilmiş genel cümle: bu olaya özgü bir analiz değildir">Genel şablon — olaya özgü değil</span>}{' '}
                    {i.text} <Cites refs={i.basis_refs} sources={sources} />{' '}
                    {i.speculative && <span className="badge v-disputed" data-testid="speculative-badge" title="Yalnızca başlık görüldü; kaynak bu ilişkiyi açıkça yazmıyor">Başlıktan çıkarım — spekülatif</span>}{' '}
                    {i.evidence && <span className="muted" data-testid="evidence">Dayanak ({i.evidence_ref ? `${i.evidence_ref} kaynağından alıntı` : 'kaynaktan alıntı'}): «{i.evidence}»</span>}{' '}
                    <span className="badge" title="Bağımsız teyit yoksa güven düzeyi düşük tutulur">güven: {i.confidence === 'low' ? 'düşük' : 'orta'}</span>{' '}
                    <Ungrounded terms={i.ungrounded_terms} />
                  </li>
                ))}
              </ul>
            </div>
          )
        ))}
        {c.interpretations.length === 0 && <EmptySectionStatus unknowns={c.unknowns} layer="interpretations" noun="yorum" testId="interp-empty-status" />}
      </div>

      <div className="reg reg-interp" data-testid="analysis-prediction">
        <h4>4. Tahmin <span className="tag tag-interp">{PREDICTION_TAG}</span></h4>
        {!c.prediction ? (
          <p className="muted" data-testid="prediction-legacy">{LEGACY_PREDICTION_NOTE}</p>
        ) : c.prediction.items.length === 0 ? (
          <>
            <p className="muted" data-testid="prediction-unknown">{c.prediction.unknown || 'Tahmin üretilmedi.'}</p>
            <EmptySectionStatus unknowns={c.unknowns} layer="prediction" noun="tahmin" testId="prediction-empty-status" />
          </>
        ) : (
          <ul className="predictions">
            {c.prediction.items.map((p, n) => (
              <li key={n} className="prediction" data-testid="prediction-item">
                <div className="prediction-head">
                  <span className={`dir dir-${p.direction}`} data-testid="prediction-direction">
                    <span aria-hidden="true">{DIRECTION_ARROWS[p.direction]}</span> {DIRECTION_LABELS[p.direction]}
                  </span>
                  <b>{p.ticker_or_entity}</b>
                  <span className="badge">Ufuk: {p.horizon}</span>
                  {p.generic && <span className="badge" data-testid="prediction-generic" title="Kodla üretilmiş genel cümle: bu olaya özgü bir analiz değildir">Genel şablon — olaya özgü değil</span>}
                </div>
                <p>{p.rationale} <Cites refs={p.evidence_refs} sources={sources} /></p>
                <p className="muted"><b>En güçlü karşı argüman:</b> {p.strongest_counter}</p>
              </li>
            ))}
          </ul>
        )}
      </div>

      <h4>5. Karşı argümanlar</h4>
      <ul data-testid="analysis-counter">
        {c.counterarguments.map((x, i) => (
          <li key={i}>
            {x.basis && <span className="badge" data-testid="counter-basis">{BASIS_LABELS[x.basis] ?? x.basis}</span>} {x.text}{' '}
            <Cites refs={x.source_refs} sources={sources} /> <Ungrounded terms={x.ungrounded_terms} />
          </li>
        ))}
        {c.counterarguments.length === 0 && <li className="muted">Yok.</li>}
      </ul>

      <h4>6. Bilinmeyenler ve belirsizlikler</h4>
      <ul data-testid="analysis-unknowns">
        {c.unknowns.map((u, i) => (
          <li key={i} data-origin={u.origin ?? ''}>
            {u.origin === 'guard' && <span className="badge v-disputed" data-testid="guard-removed" title="Model ifadesi denetimde çıkarıldı; doğrulanmış değil">Koruma çıkardı</span>} <b>{u.question}</b>{' '}
            <span className="muted">— {u.reason}</span>
          </li>
        ))}
        {c.unknowns.length === 0 && <li className="muted">Yok.</li>}
      </ul>

      <h4>7. İzlenecek gelişmeler</h4>
      <ul>{c.watch_items.map((w, i) => <li key={i}>{w}</li>)}</ul>

      <h4>8. Analizde kullanılan kaynaklar</h4>
      <ul className="sources" data-testid="analysis-sources">
        {sources.map((s) => (
          <li key={s.ref}>
            [{s.ref}] <a href={s.url} target="_blank" rel="noreferrer noopener">{s.publisher}</a>{' '}
            <span className="badge" title={SOURCE_TYPE_HINTS[s.source_type]}>{SOURCE_TYPE_LABELS[s.source_type] ?? s.source_type}</span>
            {s.contradicts && <span className="badge v-disputed" data-testid="source-contradicts">Çelişiyor</span>}
            {s.title && <div className="muted">Başlık: {s.title}</div>}
            {s.excerpt && <div className="muted" data-testid="source-excerpt">Yayıncı özeti (kısaltılmış, modele verildi): {s.excerpt}</div>}
            <div className="muted">Yayın: {s.published_at ? fmtDate(s.published_at) : 'Yayın tarihi mevcut değil'}</div>
          </li>
        ))}
      </ul>

      <p className="muted" data-testid="analysis-meta">
        <MetaItems>
          {`Destek düzeyi: ${SUPPORT_LABELS[meta.support_level]} — ${meta.support_reason}`}
          {`Sağlayıcı: ${meta.provider}/${meta.model}${meta.is_demo ? ' (DEMO)' : meta.external ? ' (harici)' : ' (yerel)'}`}
          {`prompt ${meta.prompt_version}`}
          {`şema v${meta.schema_version}`}
          {`girdi özeti ${meta.input_hash.slice(0, 10)}`}
          {`üretim ${fmtDate(meta.created_at)}${meta.duration_seconds != null && !meta.cached ? ` (${meta.duration_seconds} sn)` : ''}${meta.cached ? ' (önbellekten)' : ''}`}
          {meta.dropped_statements > 0 && `kaynaksız/doğrulanamadığı için çıkarılan ifade: ${meta.dropped_statements}`}
        </MetaItems>
      </p>
      {meta.excluded_sources.length > 0 && (
        <p className="muted" data-testid="analysis-excluded">
          Veri kullanım politikası nedeniyle analize alınmayan kaynaklar: {meta.excluded_sources.join('; ')}
        </p>
      )}
      <p className="muted">{analysis.disclaimer}</p>
    </section>
  )
}
