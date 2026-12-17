# M10.64 kör değerlendirme rubriği

M10.56 rubriği (`docs/review/m1056_quality_eval.md` §1) **aynen**. Her öğe tek başına; olay başlığına ve kaynak başlıklarına bakarak değerlendirilir. Makaleleri açmak gerekmez (sistem yalnız başlığı görüyor).

Beş ölçüt:
1. **Somut:** kim (şirket/sektör/ülke), hangi mekanizma (talep, satış, maliyet, arz, finansman, yatırım, rekabet, düzenleme), hangi yön.
2. **Dayanaklı:** kaynaktaki olguya bağlı; kaynakta olmayan olay/sonuç olmuş gibi yazılmıyor (koşul cümlesindeki olası gelişme serbest).
3. **Tutarlı:** olumlu senaryo hedef için olumlu, olumsuz senaryo olumsuz; koşul ile sonuç arasında anlaşılır bir mantık bağı var; ekonomik olarak yanlış okuma yok.
4. **Yeni:** aynı olaydaki başka bir öğeyi ya da başlığı tekrar etmiyor.
5. **Dil:** düzgün, anlaşılır Türkçe; tek çekince.

Not:
- **A (iyi):** beş ölçütün hepsini karşılıyor.
- **B (zayıf):** kusur yok ama 1 veya 4 zayıf: genel ("piyasaları etkileyebilir"), mekanizma ya da yön belirsiz, büyük sıçrama, ya da kısmen tekrar.
- **C (kusurlu):** 2, 3 veya 5 bozuk: uydurma olay/sonuç, yön çelişkisi, ekonomik yanlış okuma, anlamsız/bozuk cümle, ya da açık tekrar.

Bir öğe birden fazla sınıfa uyuyorsa en kötü olan seçilir.

## Bu turdaki ekler

- **Tahmin gerekçesi:** ürün kuralı gereği tahmin kesin dille yazılır ("hisse baskı altında kalır"). Kesin dil **kusur sayılmaz**; ölçüt 5'teki "tek çekince" tahmin gerekçesine uygulanmaz. Gerekçenin kaynaktaki olguya dayanıp dayanmadığı, mekanizmanın ve yönün (ek bilgi sütunundaki yön) tutarlı olup olmadığı değerlendirilir.
- **Tekrar:** Bir olay tablosundaki iki öğe birbirinin (neredeyse) aynısıysa, **notu tekrarı yok sayarak** verin ve `Tekrar` sütununa diğer öğenin kimliğini yazın (ör. `L012`). Kısmi tekrar için `~L012`. Tekrar hesabını sonra CEO yapar.
- **"Eğer S1 doğruysa"** gibi ön ekler kendi başına kusur değildir.

## Çıktı biçimi

`docs/review/m1064/labels/ratings.md` dosyasına tek tablo:

| Kimlik | Not (A/B/C) | Ölçüt (bozuk/zayıf olan: 1–5) | Tekrar | Kısa neden |
|---|---|---|---|---|

Her öğe için bir satır (60 satır). Kısa neden 1 cümle.
