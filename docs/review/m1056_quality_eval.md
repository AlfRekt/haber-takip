# M10.56: Çıkarım ve senaryo kalitesi — ölçüm

_2026-12-16, CEO. Gerçek DB yalnız `mode=ro` ile okundu; ölçümde hiçbir analiz kaydedilmedi. Model yerel Ollama `qwen3:8b`, `num_ctx` 4096, sıcaklık 0._

## 1. Rubrik (önce yazıldı, sonra ölçüldü)

Her ekranda görünen **çıkarım** ve **senaryo** öğesi tek başına, olay başlığı/kaynak başlığı ve (varsa) yayıncı özetine bakılarak değerlendirilir.

Beş ölçüt:
1. **Somut:** kim (şirket/sektör/ülke), hangi mekanizma (talep, satış, maliyet, arz, finansman, yatırım, rekabet, düzenleme), hangi yön.
2. **Dayanaklı:** kaynaktaki olguya bağlı; kaynakta olmayan olay/sonuç olmuş gibi yazılmıyor (koşul cümlesindeki olası gelişme serbest).
3. **Tutarlı:** olumlu senaryo hedef için olumlu, olumsuz senaryo olumsuz; koşul ile sonuç arasında anlaşılır bir mantık bağı var; ekonomik olarak yanlış okuma yok.
4. **Yeni:** aynı olaydaki bir yorumu, başka bir çıkarımı/senaryoyu ya da başlığı tekrar etmiyor.
5. **Dil:** düzgün, anlaşılır Türkçe; tek çekince.

Not:
- **İyi (A):** beş ölçütün hepsini karşılıyor.
- **Zayıf (B):** kusur yok ama 1 veya 4 zayıf: genel ("piyasaları etkileyebilir"), mekanizma ya da yön belirsiz, büyük sıçrama, ya da kısmen tekrar.
- **Kusurlu (C):** 2, 3 veya 5 bozuk: uydurma olay/sonuç, yön çelişkisi, ekonomik yanlış okuma, anlamsız/bozuk cümle, ya da bir yorumun/öğenin açık tekrarı.

Bir öğe birden fazla sınıfa uyuyorsa en kötü olan seçilir.

## 2. Denenen değişiklik (`ollama-16`, yalnız ölçümde; çalışma ağacında **kalmadı**)

- **Ayrı model çağrısı** (M10.2 gibi): ana istem yalnız `why_it_matters / affected / mechanism` ve izleme maddeleri yazar. Üçüncü çağrı (`SCENARIO_SYSTEM`) 1–2 çıkarım ve tam 2 senaryo yazar.
- **Yapılandırılmış senaryo:** `condition` (-rsa), `result` (-abilir), `target`, `effect` (good/bad). Metni kod birleştirir: "<Koşul>, <sonuç>."; tür `effect` alanından gelir.
  - "Eğer" öneki kaldırıldı: "Eğer Faiz oranları …" gibi büyük harfli sözcük özel isim korumasına takılıyordu (iter1'de 16 çıkarım/senaryo, çoğu senaryo).
- **Kurgu (Acme) iyi/kötü örnek çiftleri:** genel ("piyasaları etkileyebilir"), başlık tekrarı, uyumsuz fiil ("güvenilirliği zorlaşabilir"), yön çelişkili senaryo.
- Kod yedeği: `docs/review/m1056/ollama16_code/` (git dışı).

## 3. Kalan korumalar (çalışma ağacında; istem `ollama-15` ile)

Yalnız `inference` ve `scenario_*` türlerine uygulanır (`strict.py`, `service.py`). M10.53/M10.55 korumalarına dokunulmadı; yeni korumalar onlardan **sonra** çalışır.

| Kod | Ne çıkarır | Gerçek örnek |
|---|---|---|
| `polarity` | Senaryonun sonucu etiketin tersi: açık sözcük ("olumlu/pozitif", "olumsuz/negatif") ya da açık isim+yön çifti ("maliyetleri azalabilir" olumsuz senaryoda). Ayrıca koşul: kısıtlama/yasak/yaptırım/dava ARTARSA olumlu, KALKARSA olumsuz senaryo. | Analiz #41'in iki senaryosu (ikisi de yakalanıyor); iter2 #668 ve #682 |
| `vague` | Yalnız "etkileyebilir" diyor, hiçbir yön (artma/azalma, kolaylaşma…) yok | iter1 #916 "ABD ekonomik büyüme hızını etkileyebilir." |
| `similar` | Daha önce gösterilen bir yorumla sözcük kökü benzerliği ≥ %60 (Jaccard). Olumlu/olumsuz senaryo çifti birbirine karşı denetlenmez (ayna cümle bilerek). | iter1 #130 olumsuz senaryo = çıkarım |

**Yanlış pozitif ölçümü:**
- İlk sürümde `similar` ayna senaryo çiftini de çıkarıyordu (#996, #130 olumsuz senaryo). Çiftler denetimden muaf tutuldu.
- Kör notlarla: `ollama-15` çıktısında korumanın çıkaracağı 4 öğe B 2, C 2 aldı; A çıkarılmadı.
- Kayıtlı 41 analizde (salt okunur) yalnız #41'in 2 senaryosu yakalandı.

## 4. Sonuçlar (18 olay, korumalardan sonra ekranda kalanlar)

| Ölçüt | `ollama-15` (M10.55 taban) | `ollama-16` iter3 (son deneme) |
|---|---|---|
| Hata / bağlama sığmayan | 0 | 0 |
| Boş yorum bölümü | 1/18 | 0/18 |
| Boş tahmin | 4/18 | 4/18 (tahmin istemi aynı) |
| Çıkarım + senaryo görünen | 26 (16 + 10) | 67 (34 + 33) |
| Çıkarım/senaryosu hiç olmayan olay | 6 | 0 |
| Olumsuz senaryo görünen | 1 | 16 |
| Diğer yorumlar (why/affected/mechanism) görünen | 30 | 29 |
| Süre medyanı / en uzun (sn) | 17,1 / 22,4 | 18,9 / 24,9 (3 çağrı) |

Deneme sırası (hepsi 18 olay):
- iter1: ayrı çağrı + "Eğer" öneki → 16 senaryo özel isim korumasına takıldı, kalan senaryo 17.
- iter2: önek düzeltmesi, iki kötü örnek daha → kalan senaryo 27; `polarity` 2 çelişki yakaladı.
- iter3: iyi/kötü tanımına "maliyet/risk düşerse iyi" eklendi → kalan senaryo 33, çelişki 0.
- Ana yorumlarda niyet/neden çıkarması 6 → 17 arttı (ana istemdeki çıkarım izni kaldırılınca model niyeti yine yazdı, koruma çıkardı); görünen yorum sayısı değişmedi.

## 5. Kör değerlendirme (Review Analyst, HABA-96)

- 93 öğe (taban 26 + yeni 67), karışık sırada, sürüm adı yok. "Eğer" öneki körlük için kaldırıldı.
- Notlar: `docs/review/m1056/blind_ratings.md`; anahtar: `blind_key.json` (değerlendirme bitince eklendi). Açma betiği: `unblind.py`.

| | n | A (iyi) | B (zayıf) | C (kusurlu) |
|---|---|---|---|---|
| `ollama-15` | 26 | 3 (%12) | 13 (%50) | 10 (%38) |
| `ollama-16` iter3 | 67 | 6 (%9) | 33 (%49) | 28 (%42) |
| — çıkarım | 16 → 34 | 2 → 2 | 8 → 18 | 6 → 14 |
| — senaryo | 10 → 33 | 1 → 4 | 5 → 15 | 4 → 14 |
| `ollama-15` + yeni korumalar | 22 | 3 (%14) | 11 (%50) | 8 (%36) |

Yeni sürümde C nedenleri (değerlendirici):
- **Tutarlılık/ekonomik yanlış okuma (15):** sabit kuponlu tahvilde "faiz düşerse", müşteri/tedarikçi karışması (#617), "yeni borç finansal riski azaltır", "faiz satış maliyetini artırır".
- **Dayanaksız olgu (11):** NVIDIA'nın Çin'de üretimi (#668); şirketin kendi uyum programını "ABD kısıtlaması" sanma (#244); "artırmış olabilir" ile olmamış sonuç.
- **Dil (8):** "Amazon.com, … gelirlerinde azalma olabilir", "bildirimi geçerse", "durdurulsaydı … artabilir".
- B'nin en sık nedeni: genel "yatırımcı güveni artabilir/azalabilir" (mekanizma yok) ve ayna senaryolar.

## 6. Değerlendirme ve karar

- **Hedef tutmadı.** Kusurlu oran %38 → %42 (değişmedi, örneklem küçük), iyi oran %12 → %9.
- Yeni sürüm boş bölümleri kapattı ve olumsuz senaryo üretti, ama ekranda görünen kusurlu öğe sayısını **10 → 28** artırdı.
- Neden: kusurların çoğu sözcük düzeyinde değil, 8B modelin ekonomik muhakemesinde (yanlış ilişki, yanlış mekanizma, kaynakta olmayan olgu). Ayrı çağrı ve yapılandırılmış alanlar biçimi düzeltti (yön çelişkisi 0), içeriği düzeltmedi. Dar sözcük korumaları bu kusurları güvenilir biçimde yakalayamaz.
- **Uygulanan:** istem ve sağlayıcı `ollama-15`'e geri alındı (çalışma ağacında 11:06–11:09 yerel saat arası `ollama-16` vardı; o arada zamanlanmış tur olmadı, DB'de `ollama-16` kaydı yok, en büyük analiz kimliği hâlâ 41).
- **Kalan:** 3 dar koruma (`polarity`, `vague`, `similar`). `ollama-15` çıktısında kusurlu oranı %38 → %36 (küçük), #41 türü yön çelişkisini yakalıyor.
- Bu korumalar `prompt_version`'ı değiştirmez; kayıtlı analizlere uygulanmaz (yalnız yeni üretim).

**Kurul için seçenekler:**
- (a) **`ollama-15` + yeni korumalar** (şimdiki durum). Az ama aynı oranda kusurlu çıkarım; 6/18 olayda çıkarım/senaryo yok.
- (b) **`ollama-16`.** Her olayda çıkarım ve iki senaryo; kusurlu oranı aynı, görünen kusurlu öğe ~3 kat.
- (c) **Daha güçlü yerel model** (ör. daha büyük Qwen) aynı 18 olay ve aynı kör rubrikle. Asıl sorun model muhakemesi olduğu için en olası iyileşme yolu bu; GPU belleği ve süre ölçülmeli. Ayrı görev ister.

## 7. Sınırlar

- 18 olay, olay başına tek koşu (sıcaklık 0). Tek kör değerlendirici (Review Analyst agent; insan değil); makaleler açılmadı.
- Değerlendirici M10.55'teki CEO okumasından daha katı (aynı `ollama-15` öğeleri: CEO %31 C, kör değerlendirme %38 C).
- Körlük tam değil: yeni sürümün olay başına daha çok öğesi var.
- `ollama-16` için ana yorumlar da değiştiği için "diğer yorumlar" bağlamı iki sürümde farklıdır.
