import type { VerificationStatus } from './types'

export const VERIFICATION_LABELS: Record<VerificationStatus, string> = {
  confirmed_by_primary_source: 'Birincil kaynakla doğrulandı',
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
}

export const fmtDate = (iso: string) =>
  new Date(iso + (iso.endsWith('Z') ? '' : 'Z')).toLocaleString('tr-TR', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })

export const LEVEL_LABELS: Record<string, string> = {
  high: 'Yüksek (≥70)',
  medium: 'Orta (40–70)',
  low: 'Düşük (<40)',
}
