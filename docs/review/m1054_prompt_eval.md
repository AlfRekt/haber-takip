# M10.54: Analiz istemi düzeltmesi, eski ve yeni istemin ölçümü

_2026-12-15, CEO. Gerçek DB yalnız `mode=ro` ile okundu. Hiçbir analiz kaydedilmedi. Model yerel Ollama `qwen3:8b`, `num_ctx` 4096._

## 1. Yöntem

- **Olay kümesi (18 olay):**
  - İlk otomatik analizler: #916, #917, #1092.
  - M10.52'de tahmini boş çıkan olaylar: #358, #476, #668, #617, #577, #1021, #996, #8, #130, #1004. #640 artık belge olduğu için alınmadı.
  - Sağlıklı olaylar (kayıtlı analizde tahmin var): #594, #417, #244, #682, #941.
- **Yol:** her olay için `service.prepare` → `OllamaProvider.analyze` → `service.ground_detailed` (bugünkü korumalar, değişmedi). Sonuç `event_analyses`'e yazılmadı.
  - Eski istem `git show HEAD:backend/app/analysis/prompts.py` ile alındı (`ollama-13`).
  - Yeni istem çalışma ağacındaki `ollama-14`.
- **Koşu sayısı:** olay başına 2 koşu (seed 0 ve 1), 18 × 2 istem × 2 = 72 koşu.
  - **Sınır:** istemde `temperature=0`, bu yüzden iki koşu 36/36 durumda birebir aynı çıktıyı verdi. Gerçekte koşular bağımsız değil; olay başına tek ölçüm sayılmalı.
- **Dosyalar:**
  - Betikler: `docs/review/m1054/m1054_eval.py`, `summ.py`.
  - Ham çıktılar: `outputs_final.json` (eski + yeni son sürüm), `outputs_iter1.json` (yeni istemin ilk denemesi).

## 2. Yapılan istem değişiklikleri (`backend/app/analysis/prompts.py`, `ollama-14`)

**Tahmin istemi (`PREDICTION_SYSTEM`):**
- "gelir, talep, maliyet, hukuki risk or rekabet" listesi kaldırıldı. Yerine şu kural geldi: "haberin bu şirkete ulaştığı TEK yol, kaynakta yazandan".
  - Karar cümlesindeki "revenue, demand, costs…" listesi de kaldırıldı.
  - Yerine iki kurgu örnek kondu (Acme / Beta, gerçek olay adı yok). Örnekler kesin kalıbın nasıl biteceğini gösteriyor.
- "Gerekçe YALNIZ seçilen yönü savunur; karşı yön YALNIZ strongest_counter'a" kuralı açıkça yazıldı.
- Yasaklar listesine eklendi: "girdide yazmayan sonuç/karar/olgu yazma (merkez bankası faizi artırdı/indirdi/sabit tuttu vb.)".

**Yorum istemi (`SYSTEM`):**
- Çekince örneklerinden "olası" çıkarıldı.
- "olası olarak" açıkça yasaklandı.
- Niyet/amaç yasağına "intentions" ve "amacıyla", "strateji" örnekleri eklendi.
- 18. kural eklendi: "kaynakta olmayan sonuç/olgu yazma; kurallardaki örnekler kurgu (Acme), kopyalama".

**Dokunulmayanlar:** korumalar (`guards`, `strict`, `predcheck`, `concepts`) değişmedi.

### İlk deneme neden geri çekildi (`outputs_iter1.json`)

İlk sürümde mekanizma listesi kaldırıldı, ama yerine örnek konmadı. Bunun iki sonucu oldu:

1. **Model kesin kalıbı bıraktı.** 17 ham tahmin gerekçesinin **11'i çekinceliydi** ("…baskı altına alabilir"). Eski istemde bu sayı 18'de 1'di. Korumalar tahminde çekinceyi denetlemiyor. Bu yüzden çekinceli tahminler ekrana çıkacaktı, bu da CLAUDE.md §5'e aykırı.
2. **#244 bağlama sığmadı.** Yorum istemi ~700 karakter uzamıştı. #244 "Girdi bağlama sığmıyor (~2615 token + 1500 > 4096)" hatası verdi, analiz hiç üretilemedi. Eski istem bu olayda sınıra çok yakındı.

Son sürümde yorum istemi kısaltıldı: eskiden yalnız +212 karakter uzun (~70 token). Tahmin istemine kurgu örnekler eklendi. Aşağıdaki sayılar son sürümle ölçüldü.

## 3. Sonuçlar (son sürüm, 36 + 36 koşu, 18 olay × 2 özdeş koşu)

| Ölçüt | Eski `ollama-13` | Yeni `ollama-14` |
|---|---|---|
| Hata / bağlama sığmayan | 0 | 0 |
| **Boş tahmin** (korumadan geçen tahmin yok) | **18 / 36** | **6 / 36** |
| **Boş yorum** | **10 / 36** | **6 / 36** |
| Yorum: ham → kalan | 112 → 52 | 112 → 64 |
| Tahmin: ham → kalan | 36 → 18 | 36 → 30 |
| Ham tahmin gerekçesinde çekince (seed 0) | 1 / 18 | 2 / 18 |
| Korumadan geçen tahminde çekince (seed 0) | 0 / 9 | 1 / 15 (#617 "tehdit edebilir"; düzenli ifade 2 sayıyor, ikincisi #417'deki "dönüştürülebilir", çekince değil) |
| Gerekçe "hisse değer kazanır / baskı altında kalır" ile bitiyor (seed 0) | 16 / 18 | 17 / 18 |
| Süre medyanı / en uzun | 11,9 / 28,7 sn | 12,2 / 26,5 sn |

### Koruma çıkarma nedenleri (36 koşu toplamı)

| Neden | Eski | Yeni |
|---|---|---|
| Tahmin: kalite, yön çelişkisi ("Hukuki risk azalır, hisse baskı altında kalır") | 6 | **0** |
| Tahmin: kalite, mekanizma listesi | 2 | **0** |
| Tahmin: kaynakta olmayan kavram | 8 | 2 |
| Tahmin: kaynakta olmayan özel isim | 2 | 2 |
| Tahmin: dil (İngilizce bölge adı, #130) | 0 | 2 |
| Yorum: dayanaksız niyet/neden-sonuç | 26 | 18 |
| Yorum: dil denetimi | 24 | 16 |
| Yorum: alıntı kaynakta yok | 2 | 6 |
| Yorum: kaynakta olmayan kavram | 6 | 4 |
| İzleme maddesi: kavram / isim / dil | 10 / 4 / 2 | 4 / 0 / 2 |

### Ham model metninde hedef kalıplar (36 koşu)

| Kalıp | Eski | Yeni |
|---|---|---|
| "olası olarak" | 10 | **0** |
| "sabit tut…" | 2 | 0 (ama bkz. §4, aynı iddia başka sözcüklerle) |
| niyet/amaç sözcüğü (amacıyla, hedefl…, niyet, strateji) | 10 | 4 |

### Olay bazında (P = tahmin kaldı, Yn = kalan yorum sayısı; iki koşu aynı)

| Olay | Eski | Yeni |
|---|---|---|
| #916 | – Y3 | P Y0 |
| #917 | – Y3 | P Y2 |
| #1092 | P Y0 | P Y3 |
| #358 | – Y2 | P Y3 |
| #476 | – Y2 | P Y2 |
| #668 | – Y1 | P Y1 |
| #617 | P Y2 | P Y1 |
| #577 | – Y2 | P Y3 |
| #1021 | P Y2 | P Y2 |
| #996 | – Y1 | P Y2 |
| #8 | – Y2 | P Y2 |
| #130 | P Y0 | – Y0 |
| #1004 | – Y0 | – Y0 |
| #594 | P Y3 | P Y2 |
| #417 | P Y2 | P Y2 |
| #244 | P Y0 | P Y4 |
| #682 | P Y0 | – Y2 |
| #941 | P Y1 | P Y1 |

Yeni istemde 11 boş bölüm doldu, 3 bölüm boşaldı:
- **Dolanlar (11):**
  - Tahmin, 8 olay: #916, #917, #358, #476, #668, #577, #996, #8.
  - Yorum, 3 olay: #1092, #244, #682.
- **Boşalanlar (3):**
  - #916 yorum: niyet ve alıntı.
  - #130 tahmin: model yine "Southeast Asian" yazdı.
  - #682 tahmin: başlık "U.S. export control" diyor, model "Çin"i ekledi. Koruma doğru çalıştı.
- **Azalanlar:** #617 yorum 2 → 1, #594 yorum 3 → 2.
- **İki istemde de boş:** #1004 (tahmin ve yorum), #130 yorum.

## 4. Kalan sorunlar (elle okunarak, seed 0)

Korumadan geçen 15 yeni tahminin gerekçeleri tek tek okundu. Aşağıdakiler kaynakla desteklenmiyor ya da kusurlu. **Bunlar ekranda görünür hâle gelir.** Eski istemde aynı olayların çoğunda tahmin zaten çıkarılıyordu.

1. **#916, uydurma olgu (en ciddi).** "Bildiride faizlerin sabit kalacağı belirtilir, hisse baskı altında kalır."
   - Kaynak yalnız "Federal Reserve issues FOMC statement" diyor.
   - A11/#27'deki yanlış farklı sözcüklerle tekrar ediyor. İstemdeki açık yasak 8B modeli durdurmadı.
   - Eski istemde aynı iddia yön çelişkisi yüzünden çıkarılıyordu. Yeni istemde çelişki olmadığı için **korumadan geçiyor**.
   - Kavram koruması "sabit kal-" sonucunu bilmiyor.
2. **#8, desteksiz sonuç.** "Sonuçlar şirketin gelirlerini ve karlarını artırır." Kaynak yalnız "8-K: Finansal sonuçlar". Eski istem "beklentilerin üzerinde" yazıyordu ve kavram koruması onu çıkarıyordu.
3. **#996, tahminde niyet.** "…hızlandırmayı planlıyor … yatırım yapma planını gösteriyor." Niyet koruması yalnız yorumlara uygulanıyor, tahmine uygulanmıyor (M10.0 tasarımı).
4. **#617, çekinceli tahmin.** "…üstünlüğünü tehdit edebilir." Kesin kalıp yok, korumalar tahminde çekince aramıyor.
5. **#417, bozuk Türkçe.** "Tahvillerin dönüştürülebilir olması hisse baskı altında kalır."
6. **Yorumlarda en sık çıkarma nedeni hâlâ niyet/neden-sonuç** (18). Model "… nedeniyle", "için" yapısını kullanmaya devam ediyor.
7. **#594, yanlış okuma.** "Vineland Residents Sued…" başlığı sakinlerin dava açtığını söylüyor. Model "yerel halka karşı açılan dava" yazıyor ve bu yorum korumadan geçiyor.

Sonuç: yeni istem boş bölümleri ve hedeflenen kalıpları belirgin biçimde azaltıyor. Ama "kaynakta olmayan sonuç" (#916, #8) istemle çözülmedi. Bu tür tahminler artık daha sık **görünür** olacak. Bu, istem düzeltmesiyle değil, koruma tarafında ele alınabilir. Kurul kararı gerekir; bu görevde korumalara dokunulmadı.

## 5. Önbellek ve otomatik üretim etkisi

- `PROMPT_VERSION` `input_hash`'e giriyor (`service.py:116`). Yeni istemle mevcut 23 analiz "bayat" görünür. M10.52 §3d'deki bilinen davranış: bant "kaynaklar değişti" diyor.
- `auto_analyze.candidates` yalnız **bu sağlayıcıyla hiç analizi olmayan** olayları seçiyor (`EventAnalysisRow.provider == "ollama"`, istem sürümüne bakmıyor). Bu yüzden **toplu yeniden üretim olmaz**.
  - Yeni test bunu doğruluyor: `tests/test_m1051_auto_analyze.py::test_prompt_version_change_does_not_trigger_bulk_regeneration`.
  - Kod düzeltmesi gerekmedi.
- **Yeni istem zaten etkin:** zamanlanmış `collect-due.cmd` çalışma ağacındaki kodu çalıştırıyor. Değişiklik commit edilmemiş olsa da bir sonraki otomatik analiz `ollama-14` kullanır.
  - Bu yalnız henüz analizi olmayan yeni olayları etkiler.
  - Eski analizler değişmez. Yeniden üretim yalnız olay ekranındaki düğmeyle yapılabilir.

## 6. Sınırlar

- 18 olay, tek etkin ölçüm (sıcaklık 0, iki koşu özdeş). Oranlar kaba.
- "Çekince", "kalıp", "olası olarak" sayımları düzenli ifadeyle yapıldı. "Kaynakta olmayan sonuç" yalnız seed 0'daki 15 tahmin elle okunarak bulundu, yorumlar tek tek okunmadı.
- Bağlam payı daraldı: yorum istemi ~70 token uzadı. #244 sığıyor, ama daha çok kaynaklı olaylarda "Girdi bağlama sığmıyor" hatası eskisinden biraz önce görülebilir.
