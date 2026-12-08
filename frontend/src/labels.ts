import type { HumanLabelValue, PredictionDirection, UnitStatus, VerificationStatus } from './types'

export const VERIFICATION_LABELS: Record<VerificationStatus, string> = {
  confirmed_by_primary_source: 'Resmî belge/veri mevcut',
  corroborated: 'Bağımsız kaynaklarla teyit edildi',
  single_source: 'Tek kaynak',
  disputed: 'Tartışmalı',
  unverified: 'Doğrulanmadı',
}

export const CATEGORY_LABELS: Record<string, string> = {
  us_tech: 'ABD Teknoloji',
  china_tech: 'Çin Teknoloji',
  us_energy: 'ABD Enerji',
  macro: 'Makro',
  geopolitics: 'Jeopolitik',
  regulation: 'Düzenleme',
}

export const SOURCE_TYPE_LABELS: Record<string, string> = {
  primary_filing: 'Resmî bildirim',
  company_pr: 'Şirket açıklaması',
  regulator: 'Resmî kurum',
  wire: 'Haber ajansı',
  news: 'Haber',
  news_aggregated: 'Haber (toplayıcı üzerinden)',
  official_data: 'Resmî veri',
  press_release_wire: 'Basın bülteni dağıtıcısı (şirket açıklaması)',
}

export const SOURCE_TYPE_HINTS: Record<string, string> = {
  press_release_wire:
    'Şirketin kendi açıklamasının bülten dağıtıcısı (ör. PR Newswire, Business Wire) üzerinden yayımlanmış hâli. Bağımsız teyit sayılmaz.',
}

const parse = (iso: string) => new Date(iso + (iso.endsWith('Z') ? '' : 'Z'))

export const fmtDate = (iso: string) =>
  parse(iso).toLocaleString('tr-TR', { dateStyle: 'medium', timeStyle: 'short' })

// Yalnızca-tarih değerleri UTC gece yarısı olarak saklanır: saat dilimi dönüşümü ve sahte saat OLMADAN gün olarak göster.
export const fmtDay = (iso: string) => parse(iso).toLocaleDateString('tr-TR', { dateStyle: 'medium', timeZone: 'UTC' })

export const fmtEventDate = (iso: string, precision?: string) => (precision === 'date' ? fmtDay(iso) : fmtDate(iso))

// Yayın zamanı bilinmiyorsa alınma/ilk görülme zamanı yayın gibi sunulmaz.
export const fmtPublished = (iso?: string | null) => (iso ? fmtDate(iso) : 'Yayın tarihi mevcut değil')

// M4: yayın tarihi ve olay tarihinden AYRI; kaynakların sisteme alınma zamanlarının en yenisi. Değer yoksa boş (—), tahmini tarih üretilmez.
export const LAST_INGESTED_LABEL = 'Kaynağın son alınma zamanı'
export const fmtLastIngested = (iso?: string | null) => (iso ? fmtDate(iso) : '—')

export const eventDateLabel = (eventType: string, kind?: string) =>
  kind === 'indicator' || eventType === 'energy_data' ? 'Veri dönemi' : kind === 'document' ? 'Belge tarihi' : 'Olay tarihi'

// M10.9: news sources give no separate event date; the stored date is the publication (or first-seen) time.
// Show that honestly instead of presenting the publication time as the event date (CLAUDE.md: keep event and publication dates apart).
export const EVENT_DATE_MISSING = 'kaynakta yok'
export const EVENT_DATE_MISSING_HINT =
  'Kaynaklar ayrı bir olay tarihi vermiyor. Sıralama ve dönem filtresi yayın zamanını (yoksa ilk görülme zamanını) kullanır.'
export const eventDateMissing = (basis?: string, kind?: string) =>
  (kind ?? 'event') === 'event' && (basis === 'publication' || basis === 'first_seen')

export const KIND_LABELS: Record<string, string> = {
  event: 'Olaylar',
  document: 'Resmî belgeler (10-K, 10-Q vb.)',
  indicator: 'Göstergeler (EIA verisi)',
}

export const VERIFICATION_HINTS: Record<string, string> = {
  confirmed_by_primary_source:
    'Resmî belge/veri kaynağında bulundu. Belgenin varlığını gösterir; içerdiği beyanların veya ilişkili haber iddialarının doğruluğunu doğrulamaz.',
}

// M10.5: filter options use the same thresholds as the colour scale below (backend events.py LEVELS mirrors them).
export const LEVEL_LABELS: Record<string, string> = {
  high: 'Yüksek (≥55)',
  medium: 'Orta (40–54)',
  low: 'Düşük (<40)',
}

// M8.6 (board decision, HABA-66): colour tone by event TYPE only (rule based), never by price direction.
// Only kind=event records get a tone; documents, indicators, Congress trades and analysis scenarios stay neutral.
export type EventTone = 'negative' | 'positive'
const EVENT_TYPE_TONES: Record<string, EventTone> = {
  legal_regulatory: 'negative', bankruptcy: 'negative', auditor_change: 'negative', non_reliance: 'negative',
  impairment: 'negative', restructuring: 'negative', cyber_incident: 'negative', export_control: 'negative',
  m_and_a: 'positive', investment: 'positive', product_tech: 'positive', partnership_deal: 'positive',
  material_agreement: 'positive', dividend: 'positive',
}
export const eventTone = (eventType?: string | null, kind?: string): EventTone | null =>
  (kind ?? 'event') === 'event' ? EVENT_TYPE_TONES[eventType ?? ''] ?? null : null
export const TONE_LABELS: Record<EventTone, string> = {
  negative: 'Olumsuz gelişme türü',
  positive: 'Olumlu gelişme türü',
}
export const TONE_HINT = 'Olay türüne göre (kural tabanlı sınıflandırma); fiyat yönü veya yatırım sinyali değildir.'

// M10.0: AI direction call in the analysis panel only (never on weekly cards or Congress). Text + arrow, not colour alone.
export const DIRECTION_LABELS: Record<PredictionDirection, string> = { up: 'Yükseliş', down: 'Düşüş' }
export const DIRECTION_ARROWS: Record<PredictionDirection, string> = { up: '↑', down: '↓' }
export const PREDICTION_TAG = 'Tahmin · yapay zekâ yorumu'
export const INTERP_TAG = 'Yorum · yapay zekâ tahmini · doğrulanmamış'
export const LEGACY_PREDICTION_NOTE =
  'Bu analiz tahmin bölümü eklenmeden önce üretildi; yön tahmini içermiyor; analiz yeniden üretildiğinde eklenir.'

// M8.6: visual importance scale. Thresholds live only here (docs/review/M8.6_notes.md).
// Applied to the ROUNDED score so the shown number and its level always agree.
export const IMPORTANCE_MEDIUM_MIN = 40
export const IMPORTANCE_HIGH_MIN = 55
export type ImportanceLevel = 'low' | 'medium' | 'high'
export const importanceLevel = (score: number): ImportanceLevel => {
  const n = Math.round(score)
  return n >= IMPORTANCE_HIGH_MIN ? 'high' : n >= IMPORTANCE_MEDIUM_MIN ? 'medium' : 'low'
}
export const IMPORTANCE_LEVEL_LABELS: Record<ImportanceLevel, string> = { low: 'Düşük', medium: 'Orta', high: 'Yüksek' }

// M5.4: Kongre işlemleri. Uyarı metni sabittir; API'den gelmese de her zaman gösterilir.
export const CONGRESS_NOTICE =
  'Bildirimler gecikmeli ve eksik olabilir; kişinin gerçek zamanlı ve eksiksiz portföyünü göstermez; yatırım sinyali değildir. Bir işlemin yapılmış olması fiyatın gelecekteki yönünü kanıtlamaz.'

export const TX_TYPE_LABELS: Record<string, string> = {
  purchase: 'Alım',
  sale: 'Satım',
  partial_sale: 'Kısmi satım',
  exchange: 'Takas',
  other: 'Diğer',
}

export const OWNER_LABELS: Record<string, string> = {
  self: 'Üyenin kendisi',
  spouse: 'Eş',
  joint: 'Ortak',
  dependent_child: 'Bakmakla yükümlü çocuk',
  unknown: 'Bilinmiyor',
}

export const PARSE_STATUS_LABELS: Record<string, string> = {
  parsed: 'Ayrıştırıldı',
  needs_manual_review: 'Elle kontrol gerekli',
  failing: 'PDF indirilemiyor (download_failed)',
  not_parsed: 'Henüz işlenmedi',
}

// M7.0: özet başlığın tekrarıysa (boşluk/büyük-küçük harf farkı hariç) gösterilmez; yerine metin üretilmez.
const norm = (s: string) => s.replace(/\s+/g, ' ').trim().toLocaleLowerCase('tr-TR')
export const summaryRepeatsTitle = (title: string, summary: string) => norm(summary) === '' || norm(summary) === norm(title)

// M7.0: YYYY-MM-DD gününü n gün kaydırır (UTC).
export const shiftIsoDay = (d: string, n: number) => {
  const t = new Date(`${d}T00:00:00Z`)
  t.setUTCDate(t.getUTCDate() + n)
  return t.toISOString().slice(0, 10)
}

// Takvim günü (YYYY-MM-DD): saat dilimi kaydırması ve sahte saat olmadan.
export const fmtIsoDay = (d?: string | null) =>
  d ? new Date(`${d}T00:00:00Z`).toLocaleDateString('tr-TR', { dateStyle: 'medium', timeZone: 'UTC' }) : '—'

// M10.13: per-feed warning. "empty" = the feed answered but nothing could be read (format/address may have changed).
export function unitWarning(u: UnitStatus): string | null {
  if (u.status === 'ok') return null
  const what = u.status === 'empty' ? 'boş döndü (hiç kayıt okunamadı)' : 'okunamadı'
  const streak = u.consecutive_problems > 1 ? ` ${u.consecutive_problems} çalıştırmadır üst üste` : ' son çalıştırmada'
  const lastOk = u.last_ok_at ? `son başarılı okuma ${fmtDate(u.last_ok_at)}` : 'kayıtlı geçmişte başarılı okuma yok'
  return `Uyarı: "${u.key}" akışı${streak} ${what}; ${lastOk}.${u.message && u.status !== 'empty' ? ` Ayrıntı: ${u.message}` : ''}`
}

/** M10.19: iddia düzeyi metin kontrolü etiketi (yalnız atıf yapılan kaynağın başlığı/kısa özeti). Gösterilmeyecekse null. */
export function textCheckLabel(kind?: string): { text: string; warn: boolean } | null {
  switch (kind) {
    case 'consistent': return { text: 'Metin: uyumsuzluk yok', warn: false }
    case 'names_missing': return { text: 'Metin: ad kaynakta yok', warn: true }
    case 'numbers_missing': return { text: 'Metin: sayı kaynakta yok', warn: true }
    case 'no_text': return { text: 'Metin: kontrol edilemedi', warn: false }
    default: return null
  }
}

// M10.26: insan değerlendirmesi etiketleri
export const HUMAN_LABEL_TEXT: Record<HumanLabelValue, string> = {
  supported: 'Destekleniyor',
  unsupported: 'Desteklenmiyor',
  bad_language: 'Bozuk Türkçe',
  undecided: 'Karar veremedim',
}

export const REVIEW_LAYER_TEXT: Record<string, string> = {
  interpretation: 'Yorum',
  watch_item: 'İzleme maddesi',
  prediction: 'Tahmin',
  guard_removed: 'Korumanın çıkardığı yorum',
}

// M10.30: tahmin takibi
export const PREDICTION_STATUS_TEXT: Record<string, string> = {
  pending: 'Vadesi bekleniyor',
  resolved: 'Sonuçlandı',
  untrackable: 'İzlenemez',
  no_data: 'Fiyat yok',
}
export const DIRECTION_TEXT: Record<string, string> = { up: 'Yükseliş', down: 'Düşüş' }
export const fmtPct = (v: number | null) => (v === null ? '—' : `${v > 0 ? '+' : ''}${v.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}%`)
