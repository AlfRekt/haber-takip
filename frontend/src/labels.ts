import type { VerificationStatus } from './types'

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

export const KIND_LABELS: Record<string, string> = {
  event: 'Olaylar',
  document: 'Resmî belgeler (10-K, 10-Q vb.)',
  indicator: 'Göstergeler (EIA verisi)',
}

export const VERIFICATION_HINTS: Record<string, string> = {
  confirmed_by_primary_source:
    'Resmî belge/veri kaynağında bulundu. Belgenin varlığını gösterir; içerdiği beyanların veya ilişkili haber iddialarının doğruluğunu doğrulamaz.',
}

export const LEVEL_LABELS: Record<string, string> = {
  high: 'Yüksek (≥70)',
  medium: 'Orta (40–70)',
  low: 'Düşük (<40)',
}
