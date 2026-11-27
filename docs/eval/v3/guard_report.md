# M3.8 — Koruma ölçümü (üç grup, koruma ailesi bazında)

**TP** doğru engellenen hata · **FN** hatalı olduğu hâlde geçen · **FP** doğru olduğu hâlde yanlışlıkla silinen. Etiketler Claude (model) tarafından verildi, bağımsız insan değil. Hata sayısını düşürmek tek başına başarı sayılmaz.

## 1) M3.7'nin kendi çıktıları (donmuş 171 ifade: 75 hatalı, 96 doğru; 20 ifade etiketlenemedi)

### M3.7 koruması ↔ M3.8 koruması

| Koruma ailesi | M3.7 TP / FN / FP | M3.8 TP / FN / FP |
|---|---|---|
| dil / çekince / çeviri | 31 / 13 / 0 | 44 / 1 / 0 |
| kavram dayanağı (kaynakla eşleşme) | 8 / 2 / 3 | 11 / 0 / 1 |
| niyet / neden-sonuç / kesin çıkarım | 9 / 3 / 2 | 10 / 0 / 1 |
| alıntı doğrulama | 6 / 0 / 0 | 6 / 0 / 0 |
| ad / sayı | 1 / 0 / 4 | 1 / 0 / 0 |
| tekrar | 2 / 0 / 0 | 2 / 0 / 0 |
| **TOPLAM** | **57 / 18 / 9** | **74 / 1 / 2** |

## 2) M3.8'in yeni model çıktıları (ollama-6; 67 hatalı, 124 doğru ifade)

### Koşu sırasındaki koruma (ilk geçiş) ↔ düzeltilmiş son koruma (AYNI ham çıktılar; düzeltmeler v3 sonuçları görüldükten SONRA yapıldı → iyimser)

| Koruma ailesi | ilk geçiş TP / FN / FP | son TP / FN / FP |
|---|---|---|
| dil / çekince / çeviri | 22 / 9 / 0 | 22 / 9 / 0 |
| kavram dayanağı (kaynakla eşleşme) | 11 / 5 / 4 | 10 / 3 / 1 |
| niyet / neden-sonuç / kesin çıkarım | 9 / 1 / 5 | 13 / 0 / 1 |
| alıntı doğrulama | 10 / 0 / 0 | 10 / 0 / 0 |
| **TOPLAM** | **52 / 15 / 9** | **55 / 12 / 2** |

- Yeni ifadelerde bozuk Türkçe (E6) yakalama: ilk geçiş 35/48, son 36/48 (dil kalıpları M3.7 çıktılarından türetilmişti: ilk geçiş sayısı, kalıpların GÖRÜLMEMİŞ ifadelere genellemesini gösterir)

## 3) Sentetik vakalar (22 hatalı, 21 doğru; düzeltmeler bilindikten sonra elle yazıldı → iyimser)

### M3.8 koruması

| Koruma ailesi | M3.8 TP / FN / FP |
|---|---|
| dil / çekince / çeviri | 5 / 0 / 0 |
| kavram dayanağı (kaynakla eşleşme) | 10 / 0 / 0 |
| niyet / neden-sonuç / kesin çıkarım | 6 / 0 / 0 |
| çekince | 1 / 0 / 0 |
| **TOPLAM** | **22 / 0 / 0** |
