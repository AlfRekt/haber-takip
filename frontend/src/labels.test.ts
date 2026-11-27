import { describe, expect, it } from 'vitest'
import { SOURCE_TYPE_HINTS, SOURCE_TYPE_LABELS } from './labels'

describe('press_release_wire kaynak türü', () => {
  it('Türkçe etiket ve bağımsız teyit sayılmadığını söyleyen açıklama içerir', () => {
    expect(SOURCE_TYPE_LABELS.press_release_wire).toBe('Basın bülteni dağıtıcısı (şirket açıklaması)')
    expect(SOURCE_TYPE_HINTS.press_release_wire).toMatch(/şirketin kendi açıklaması/i)
    expect(SOURCE_TYPE_HINTS.press_release_wire).toMatch(/bağımsız teyit sayılmaz/i)
  })

  it('bilinmeyen türde etiket ve açıklama yoktur (ham tür gösterilir)', () => {
    expect(SOURCE_TYPE_LABELS.some_future_type).toBeUndefined()
    expect(SOURCE_TYPE_HINTS.some_future_type).toBeUndefined()
  })
})
