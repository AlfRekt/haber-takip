# M10.57: Daha güçlü yerel model denemesi — `qwen3:14b` ve `qwen3:8b`

_2026-12-16, CEO. Kurul onayı: "Yalnız qwen3:14b". Gerçek DB yalnız `mode=ro` ile okundu; hiçbir analiz kaydedilmedi. `backend/.env`, `collect-due.cmd` ve zamanlanmış görev değişmedi._

## 1. Yöntem

- **Modeller:** `qwen3:8b` (taban, kurulu) ve `qwen3:14b` (Ollama resmî kütüphanesi, Q4_K_M, 9,3 GB; Apache 2.0). Ollama 0.40.22, RX 6700 XT 12 GB, Vulkan.
- **Aynı koşullar:** istem `ollama-15` + M10.56 korumaları (modele özgü ayar **yok**), `num_ctx` 4096, sıcaklık 0, `think:false`. Kod, çalışma ağacının kopyası `docs/review/m1057/wt/` (ölçüm başında `backend/app` ile birebir aynı; paylaşılan ağaç değişse de ölçüm sabit kalsın diye).
- **Olaylar:** M10.56'daki aynı 18 olay. Olay başına tek koşu. İki model sırayla (önce 8B, sonra 14B) çalıştırıldı; ikisi aynı anda bellekte değildi.
- **Model seçimi:** `OLLAMA_MODEL` ortam değişkeni yalnız ölçüm sürecinde verildi; `.env` okunmaya devam etti.
- **Kör değerlendirme:** Review Analyst (HABA-98). 55 öğe: ekranda görünen çıkarım, senaryo ve tahmin gerekçeleri, olay başına iki analiz (X/Y), karışık sıra, model adı yok. Rubrik M10.56 §1 (A iyi / B zayıf / C kusurlu); tahmin gerekçeleri de aynı rubrikle.
- **Çakışma önlemi:** ölçüm boyunca `backend/auto_analyze.lock` ölçüm betiğinde tutuldu. 12:00 turunda otomatik analiz "başka bir çalıştırma sürüyor; atlandı" yazıp çıktı (`backend/ingest.log`); o turda aday da yoktu. Sonraki turlar normal.
- Betikler ve ham çıktılar: `docs/review/m1057/` (git dışı): `m1057_eval.py`, `run_{8b,14b}.json|.log|.ps.txt`, `blind.py`, `blind_items.md`, `blind_ratings.md`, `blind_key.json`, `unblind.py`.

## 2. Kaynak kullanımı ve süre

| | `qwen3:8b` | `qwen3:14b` |
|---|---|---|
| `ollama ps` boyutu (bağlam 4096) | 5,6 GB | **9,7 GB** |
| İşlemci payı | %100 GPU | **%100 GPU — CPU'ya taşma yok** |
| İlk analiz (model yükleme dahil) | 59,5 sn | 123,0 sn |
| Sonraki 17 analiz: medyan / en uzun | 15,9 / 20,9 sn | **29,7 / 45,5 sn** |
| Hata / bağlama sığmayan | 0 | 0 |

- **Otomatik analiz turu (15 dk, en çok 3 analiz):** 14B ile en kötü durum ≈ 123 + 2 × 45 ≈ 3,5 dk. Sığar. Sağlayıcı zaman aşımı (180 sn) soğuk yüklemeyi karşılıyor ama payı küçük (123 sn). 14B'ye geçilirse `auto_analyze.EST_SECONDS` (15–60 sn) güncellenmeli.
- Kartın toplam bellek kullanımı (masaüstü dahil) ölçülmedi; yalnız `ollama ps` değeri var.

## 3. Ekranda kalanlar (korumalardan sonra, 18 olay)

| Ölçüt | `qwen3:8b` | `qwen3:14b` |
|---|---|---|
| Çıkarım | 13 | 9 |
| Senaryo (olumlu + olumsuz) | 9 (8 + 1) | **0** |
| Tahmin gerekçesi | 14 | 10 |
| Diğer yorumlar (why / affected / mechanism) | 30 | 20 |
| Boş yorum bölümü | 1/18 | 3/18 |
| Çıkarım/senaryosu hiç olmayan olay | 6/18 | **12/18** |
| Boş tahmin | 4/18 | **8/18** |
| Korumaların çıkardığı öğe | 57 | 58 |

- 14B'nin ham taslağında da senaryo yok denecek kadar az (olumlu 0, olumsuz 1; 8B: 14 + 5). Yani bunu korumalar çıkarmadı; model yazmadı.
- **Çıkarma nedenleri (en sık):**
  - 8B: kavram 12, dil 9, niyet 8, benzerlik 8, alıntı 4, tahmin 4.
  - 14B: **alıntı 18** (yorumun gösterdiği alıntı kaynakta birebir yok), tahmin 8, yönsüz 7, özel isim 6, benzerlik 5, kavram 4. Dil korumasına takılan **0** (8B: 9).
- 14B'nin 8 tahmin çıkarmasının 5'i, kaynaktaki adın Türkçe karşılığına takıldı (ör. "Federal Reserve" → "Amerikan Merkez Bankası", "Adalet Bakanı"). Bunların bir kısmı korumanın yanlış pozitifi olabilir; elle doğrulanmadı.

## 4. Kör değerlendirme (Review Analyst, HABA-98)

| | n | A (iyi) | B (zayıf) | C (kusurlu) |
|---|---|---|---|---|
| `qwen3:8b` | 36 | 2 (%6) | 19 (%53) | 15 (%42) |
| `qwen3:14b` | 19 | 3 (%16) | 7 (%37) | 9 (%47) |
| — çıkarım 8B / 14B | 13 / 9 | 1 / 0 | 7 / 4 | 5 / 5 |
| — senaryo 8B / 14B | 9 / 0 | 1 / — | 5 / — | 3 / — |
| — tahmin 8B / 14B | 14 / 10 | 0 / 3 | 7 / 3 | 7 / 4 |

C nedenleri, modele göre:

| Neden | 8B | 14B |
|---|---|---|
| Tutarlılık / ekonomik yanlış okuma (alıcı-satıcı karışması, satışın kapasite artırması…) | 8 | **0** |
| Dayanaksız olgu (başlıkta olmayan sonuç, başlığın yanlış okunması) | 1 | 3 |
| Dil (çift çekince "-ebileceğini ima edebilir", bozuk yüklem, yanlış çeviri) | 6 | 6 |

- 14B'nin 3 A notunun üçü de tahmin gerekçesi (#130, #594, #244): tutarlı mekanizma ve yön.
- 14B'nin C'lerinin 6'sı dil: 4'ü çift çekince kalıbı.

## 5. Değerlendirme

- **Kalite oranı iyileşmedi:** C %42 → %47 (14B'de n=19; fark örneklem içinde, anlamlı değil).
- **Ekonomik muhakeme daha iyi görünüyor:** M10.56'nın asıl sorunu olan yanlış ekonomik ilişki 14B'de 0 (8B'de 8). Tahmin gerekçelerinde A oranı %0 → %30. Örneklem küçük olduğu için bu bir sinyal, kanıt değil.
- **Kapsam belirgin biçimde kötüleşti:** senaryo yok, olayların üçte ikisinde çıkarım/senaryo yok, boş tahmin iki katı. Ekranda görünen öğe sayısı 36 → 19.
- **Neden (çıkarım):** istem ve korumalar 8B'ye göre ayarlandı. 14B, alıntıyı birebir kopyalamıyor (18 çıkarma), senaryo isteğini uygulamıyor ve özel adları Türkçeye çeviriyor. Bunlar modele özgü istem ayarıyla düzelebilir. Bu görevde denenmedi; ayrı iş.
- **Maliyet:** 14B ~1,9 kat yavaş, ~4 GB daha fazla VRAM. Otomatik analiz turuna sığıyor.

## 6. Öneri ve kurul sorusu

**Öneri: 8B kalsın.** Aynı istemle 14B, kusurlu oranı düşürmedi ve ekranda yarı yarıya az içerik üretti. Kod/ayar değişikliği önerilmiyor (`.env.example` dahil).

Kurul için seçenekler:
- (a) **8B kalsın** (önerim). 14B modeli diskte kalır (9,3 GB) ya da silinir; kurul söylesin.
- (b) **14B için istem uyarlama denemesi** (ayrı görev): alıntıyı birebir kopyalama, senaryo zorunluluğu, kaynak adını çevirmeme. Aynı 18 olay ve aynı kör rubrikle ölçülür. Gerekçe: ekonomik muhakeme sinyali umut verici.
- (c) 14B'ye bu hâliyle geçilsin (önermiyorum).

**Kurul kararı (2026-12-16):** "8B kalsın, 14B kalsın". Otomatik analiz `qwen3:8b` ile devam ediyor. `qwen3:14b` diskte kalıyor (9,3 GB), silinmiyor ve kullanılmıyor. Kod, `.env` ve DB değişmedi.

## 7. Sınırlar

- 18 olay, olay başına tek koşu (sıcaklık 0). Tek kör değerlendirici (Review Analyst agent; insan değil); kaynak makaleler açılmadı.
- Körlük tam değil: 14B'nin senaryosu yok ve öğe sayısı az. Senaryo öğeleri ve öğe sayısı analizin modelini ele verebilir.
- Kör anahtar ilk çalıştırmanın geçici klasöründe kaybolduğu için `blind.py` ile yeniden üretildi. Betik sabit tohumlu (1057) ve girdiler aynı; yeniden üretilen öğe dosyası değerlendiriciye verilenle bayt bayt aynı çıktı (`cmp`), dolayısıyla anahtar da aynıdır.
- 8B taban yeni koşuldur (M10.56'daki `ollama-15` + korumalar sonucu ile aynı kod). Yalnız çıkarım + senaryo sayılınca 8B'de C 8/22 = %36; M10.56'daki "`ollama-15` + yeni korumalar" sonucu da 22 öğede %36 idi. Bu kez tahmin gerekçeleri de değerlendirmeye dahil.
- VRAM değeri `ollama ps`'ten; kartın toplam kullanımı ölçülmedi.
