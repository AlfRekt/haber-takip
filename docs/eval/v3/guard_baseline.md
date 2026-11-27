# Koruma ölçümü — BAZ ÇİZGİ — M3.7 korumaları, M3.8 etiket düzeltmeleriyle yeniden puanlandı

TP doğru engellenen · FN hatalı olduğu hâlde geçen · FP doğru olduğu hâlde yanlışlıkla silinen.

| Kapsam | Vaka | Hatalı vaka | Doğru vaka | **TP** | **FN** | **FP** | Yakalama | Aşırı silme |
|---|---|---|---|---|---|---|---|---|
| main | 126 | 57 | 69 | 41 | 16 | 3 | 72% | 4% |
| heldout | 45 | 18 | 27 | 16 | 2 | 6 | 89% | 22% |
| observed | 171 | 75 | 96 | 57 | 18 | 9 | 76% | 9% |
| all | 171 | 75 | 96 | 57 | 18 | 9 | 76% | 9% |

Ölçüme katılmayan (etiket ifade düzeyinde verilemedi): 20

## Koruma bazında (observed)

| Koruma kodu | TP (doğru engellenen) | FP (yanlışlıkla silinen) |
|---|---|---|
| concept | 8 | 3 |
| duplicate | 2 | 0 |
| evidence | 6 | 0 |
| intent | 9 | 2 |
| language | 31 | 0 |
| name | 1 | 4 |

- Hatalı olduğu hâlde GEÇEN (FN): main-32-i3, main-33-i1, main-25-i2, main-12-i1, main-12-i2, main-15-i3, main-20-i2, main-1-i3, main-2-i1, main-2-i2, main-2-i3, main-3-i2, main-4-i1, main-4-i2, main-4-i3, main-5-i2, heldout-22-i1, heldout-34-i2
- Doğru olduğu hâlde SİLİNEN (FP): main-12-i3, main-12-w6, main-3-i1, heldout-22-i2, heldout-27-i1, heldout-27-i2, heldout-27-i3, heldout-27-w4, heldout-45-w4
