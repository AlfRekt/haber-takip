# M10.52 — Bazı analizlerin boş dönmesinin nedeni (inceleme)

_2026-12-15, CEO. Salt okunur: gerçek DB yalnız `mode=ro` ile okundu, analiz yeniden üretilmedi, model çağrılmadı, kod değişmedi._

## 1. Kapsam ve yöntem

- `event_analyses`: 23 satır; 2'si DEMO (dışarıda). DEMO olmayan 21 satır → olay/sağlayıcı başına en yeni **19 analiz** (hepsi `ollama` / `qwen3:8b`).
  İstem sürümleri: `ollama-13` 12, `ollama-12` 5, `ollama-11` 1, `ollama-7` 1.
- Bu 19 olaydan 3'ü (#327, #608, #640) sonradan belge türüne geçmiş; `latest()` bunlar için `NotAnalyzable` veriyor, yani **ekranda görünen 16 analiz** var.
- Her analizde bölüm sayıları ve `unknowns` içindeki `origin="guard"` kayıtları (koruma gerekçesi + çıkarılan metin) sayıldı.
- Şüpheli koruma kararları **bugünkü kodla** yeniden denendi (`ungrounded_terms`, `ungrounded_concepts`; salt okunur oturum, model çağrısı yok).
- Komut dosyaları görev çalışma dizininde (repo dışı): `scan.py`, `guards.py`, `src.py`, `regrd.py`, `stale.py`.

## 2. "Boş" ne demek

**Hiçbir analiz tamamen boş değil.** Olgular, kaynak iddiaları, karşı argümanlar ve bilinmeyenler modelden değil koddan üretiliyor (`providers/ollama.py:163`), bu yüzden hep dolu. Boş kalabilen bölümler modelin ürettiği iki bölüm:

| Bölüm | Boş (19 analiz) | Ekranda görünen 16 analizde | Bugünkü istemle (`ollama-13`, görünen 10) |
|---|---|---|---|
| 4. Tahmin | **11** (+1 eski kayıt, tahmin alanı yok) | **10** (+1 eski) | **7 / 10** |
| 3. Yapay zekâ yorumu | 4 | 2 (#130, #151, eski istem) | 0 / 10 |
| 7. İzlenecek gelişmeler | 0 (en az 1 madde) | 0 | 0 |
| Olgu / iddia / karşı argüman / bilinmeyen | 0 | 0 | 0 |

Kullanıcının ekranda gördüğü "boş" iki şey:

1. **"3. Yapay zekâ yorumu" başlığı altında hiçbir şey yok.** Yorum yoksa arayüz bölümü mesajsız bırakıyor (`frontend/src/AnalysisPanel.tsx:262-283`; olgu/iddia bölümlerinde "… yok" mesajı var, burada yok). Açıklama ancak "6. Bilinmeyenler" bölümünde "Koruma çıkardı" rozetleriyle var.
2. **"4. Tahmin" bölümünde yalnız "Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi" yazıyor.** Tahminin modelce üretilip korumalarca çıkarıldığı söylenmiyor (`AnalysisPanel.tsx:289-290`, `service.py:365`).

Ekran görüntüsü alınmadı: iki durum da koddan ve DB'den kesin olarak belli.

## 3. Kök neden

### 3a. Boş tahminler (11): hepsi korumalardan

- 11 analizin hepsinde model **tam bir tahmin öğesi üretti** ve servis katmanındaki tahmin denetimi (`service.py:332-365`) bunu çıkardı. Her birinde `Tahmin (<şirket>)` etiketli bir koruma kaydı var.
- Model boş liste döndürmedi. Tahmin çağrısı da hiç başarısız olmadı: "Tahmin adımı başarısız oldu" metni hiçbir kayıtta yok.
- Model her olayda yalnız 1 tahmin öğesi üretiyor. Koruma tek öğeyi düşürünce bölüm tamamen boş kalıyor.

| Analiz / olay | Koruma | Gerekçe | Değerlendirme (bugünkü kodla) |
|---|---|---|---|
| a20 / #617 | kavram | "kara para", "saklama (custody)" | **Yanlış pozitif:** "yasaklanan/yasaklama" içinde `aklama` ve `saklama` eşleşiyor (yeniden denendi, hâlâ çıkıyor) |
| a22 / #1021 | özel isim | "Reserve" | **Yanlış pozitif:** kaynak "Fed raises interest rates" diyor; "Federal Reserve" ↔ "Fed" eşleşmesi yok (hâlâ çıkıyor) |
| a9 / #151 | özel isim | "Kongresi" | Eski kod; M10.21'de düzeltildi, bugün çıkmıyor (yeniden denendi) |
| a19 / #668 | kavram | "suçlama" | Sınırda: model "suçsuz olduğunu savunuyor" diyor, kaynak "'No Evidence' … Probe". `\bsuç\w*` "suçsuz"u da yakalıyor |
| a21 / #577 | özel isim | "SEC" | Kurala uygun: başlıkta "key financial filing" var, SEC adı geçmiyor |
| a10 / #8 | kavram | "beklentiye göre sonuç" | Doğru: 8-K başlığı "beklentilerin üzerinde" demiyor |
| a23 / #996 | kavram | "beklentiye göre sonuç" | Doğrulanamadı: kavram büyük olasılıkla `strongest_counter` metninde, o metin saklanmıyor (yalnız `rationale` saklanıyor) |
| a16 / #358, a13 / #640 | kalite | mekanizma listesi ("gelir, talep ve rekabet/maliyet") | Kurala uygun, ama **istem kaynaklı**: tahmin istemi aynı listeyi veriyor (`prompts.py:111` "gelir, talep, maliyet, hukuki risk or rekabet") ve model listeyi kopyalıyor |
| a17 / #476 | kalite | yön çelişkisi ("Hukuki risk azalır, hisse baskı altında kalır") | Doğru |
| a7 / #130 | kalite | İngilizce bölge adı (Southeast Asian) | Kurala uygun (M10.50b'de kurul bu tür öğelere "supported" dedi; tahmin korumasında kural aynı kalıyor) |

Dağılım: **kavram 4, özel isim 3, kalite 4.** Kesin yanlış pozitif 2 (a20, a22), eski kodda kalan 1 (a9), sınırda 1 (a19), istem kaynaklı 2 (a16, a13). Geri kalanlar korumanın doğru çalıştığı durumlar.

### 3b. Boş yorumlar (4)

| Analiz / olay | İstem | Neden | Ekranda |
|---|---|---|---|
| a7 / #130 | ollama-12 | 4 yorumun 4'ü "alıntı kaynakta yok" | evet (bayat işaretli) |
| a9 / #151 | ollama-12 | 4/4 "alıntı kaynakta yok" | evet (bayat işaretli) |
| a6 / #327 | ollama-11 | 3/3 "alıntı kaynakta yok" | hayır (olay artık belge) |
| a12 / #608 | ollama-13 | 3/3 dil denetimi: "olası olarak" | hayır (olay artık belge) |

- "Alıntı kaynakta yok" nedeni M10.21'de bulundu, M10.22'de (`ollama-13`) azaltıldı. Bugünkü istemle görünen 10 analizin hiçbirinde yorum bölümü boş değil.
- **"olası olarak" en sık dil hatası:** 3 analizde 5 yorum bu yüzden çıkarıldı. Kaynağı istem: yorum istemi çekince sözcüğü olarak "olası"yı öneriyor (`prompts.py:22` "olabilir, olası, muhtemelen"), model de "olası olarak" yazıyor ve bunu `glossary.py:61` reddediyor.
- Kısmi çıkarmalarda da `aklama` hatası görülüyor: a17/#476'da "duraklama" yüzünden bir yorum düştü ("kara para"). M10.48/M10.50'deki bulguyla aynı hata.

### 3c. Hata / zaman aşımı / şema

- Şema hatası, zaman aşımı veya bağlantı hatasında analiz **kaydedilmiyor** (`service.py:407-425`). Kullanıcı ekranda hata mesajı görüyor, boş analiz görmüyor. Hata yalnız konsola `log.warning` ile yazılıyor ve dosyaya düşmüyor (`ingest.log` yalnız toplama logu), bu yüzden **kaç kez olduğu ölçülemedi.**
- Tahmin ayrıştırmasında şemaya uymayan öğe **sessizce atlanıyor** (`providers/ollama.py:64-79`, `continue`). Kayıtlı 11 vakanın hepsinde koruma kaydı olduğu için bu yol bu vakaların nedeni değil. Ama olursa iz bırakmaz.

### 3d. Yan bulgu: yanıltıcı "bayat" bandı

Eski istemli 6 görünür analizin hepsi (`ollama-7`/`-12`) `stale` olarak işaretli. Bant "olayın kaynakları değişti" diyor, oysa çoğunda değişen şey istem sürümü (`input_hash` istem sürümünü de kapsıyor). Analizler boş değil, ama kullanıcı yanlış nedeni okuyor.

## 4. Dağılım özeti

- Tamamen boş analiz: **0**.
- En sık "boş": **tahmin bölümü, 11 analiz, hepsi koruma çıkarması.** Bugünkü istemde 10 görünür analizin 7'sinde tahmin yok.
- Yorum bölümü boş: 4 analiz (3'ü eski istemde alıntı hatası, 1'i "olası olarak"). Ekranda görünenler yalnız eski istemli 2 analiz.
- Kaydedilmeyen hatalar: ölçülemedi (kayıt yok).

## 5. Öneriler (kod yazılmadı; sıra önerisi)

1. **Arayüzde açık durum mesajı (düşük risk, en çok etki):** yorum yoksa "Model N yorum üretti; korumalar hepsini çıkardı (bkz. 6. bölüm)" yazsın. Tahmin bölümünde, koruma çıkardıysa, gerekçesiyle birlikte "Model bir tahmin üretti; korumalar şu nedenle göstermedi: …" yazsın. Veri `unknowns`'ta zaten var, yalnız arayüz değişikliği.
2. **`aklama`/`saklama` desenini sözcük başına bağlamak** (`concepts.py:36`, `:67`): "yasaklama/duraklama" yanlış pozitifini kapatır (a20 tahmini, a17 ve a20 yorumları). M10.48'den beri bilinen hata.
3. **"Fed" ↔ "Federal Reserve" eşdeğerliği** özel isim korumasına (`guards.py:148` yanındaki eşdeğer listesi) (a22).
4. **Tahmin istemi:** `prompts.py:111` içindeki mekanizma listesini kaldırıp tek örnekle değiştirmek. Model listeyi kopyalıyor (a16, a13). Yorum istemi: "olası" çekince olarak önerilmesin ya da "olası olarak" açıkça yasaklansın (`prompts.py:22`).
5. **`suç\w*` deseni "suçsuz"u dışlasın** (a19; sınırda, kurul kararı).
6. **İz kaydı:** tahminde sessizce atlanan öğeler için ve sağlayıcı hataları için kalıcı iz (dosya logu ya da `unknowns` kaydı). Koruma kaydında `strongest_counter` da saklansın (a23 doğrulanamadı).
7. **Bayat bandı:** istem sürümü değiştiyse "analiz eski istemle üretildi" yazsın.

Önerilen sıra: **1 → 2+3 (tek küçük koruma dilimi) → 4.** 4. madde ölçüm ister (yeniden üretim + değerlendirme) ve M10.51 otomatik üretimle birlikte planlanmalı. M10.51'e not: otomatik üretim açılırsa bugünkü oranla tahminlerin ~%70'i boş görünecek. 1. madde M10.51'den önce yapılmalı.

## 6. Sınırlar

- Örneklem küçük (19 analiz, görünen 16); oranlar kaba.
- Hata/zaman aşımı sıklığı ölçülemedi (kalıcı log yok).
- a9, a10, a7 eski kayıtlarında tahmin `removed_text` boş (M10.27 öncesi). Gerekçe metni var.
- Ham model çıktısı yeniden üretilmedi: koruma kayıtları kök nedeni göstermeye yetti.
