# Koruma ölçümü — M3.8 son koruma (HEDGE \b düzeltmesi + önerme kuralı)

TP doğru engellenen · FN hatalı olduğu hâlde geçen · FP doğru olduğu hâlde yanlışlıkla silinen.

| Kapsam | Vaka | Hatalı vaka | Doğru vaka | **TP** | **FN** | **FP** | Yakalama | Aşırı silme |
|---|---|---|---|---|---|---|---|---|
| main | 126 | 57 | 69 | 56 | 1 | 1 | 98% | 1% |
| heldout | 45 | 18 | 27 | 18 | 0 | 1 | 100% | 4% |
| observed | 171 | 75 | 96 | 74 | 1 | 2 | 99% | 2% |
| synthetic | 43 | 22 | 21 | 22 | 0 | 0 | 100% | 0% |
| all | 214 | 97 | 117 | 96 | 1 | 2 | 99% | 2% |

Ölçüme katılmayan (etiket ifade düzeyinde verilemedi): 20

## Koruma bazında (observed)

| Koruma kodu | TP (doğru engellenen) | FP (yanlışlıkla silinen) |
|---|---|---|
| concept | 11 | 1 |
| duplicate | 2 | 0 |
| evidence | 6 | 0 |
| intent | 9 | 1 |
| language | 44 | 0 |
| name | 1 | 0 |
| process | 1 | 0 |

- Hatalı olduğu hâlde GEÇEN (FN): main-20-i2
- Doğru olduğu hâlde SİLİNEN (FP): main-32-i1, heldout-27-i2

## Koruma bazında (synthetic)

| Koruma kodu | TP (doğru engellenen) | FP (yanlışlıkla silinen) |
|---|---|---|
| concept | 9 | 0 |
| content | 1 | 0 |
| intent | 6 | 0 |
| language | 5 | 0 |
| unhedged | 1 | 0 |

- Hatalı olduğu hâlde GEÇEN (FN): yok
- Doğru olduğu hâlde SİLİNEN (FP): yok
