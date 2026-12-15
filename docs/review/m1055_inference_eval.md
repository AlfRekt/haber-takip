# M10.55: İşaretli çıkarım, senaryolar ve uydurma karar koruması — ölçüm

_2026-12-15/16, CEO. Gerçek DB yalnız `mode=ro` ile okundu; ölçümde hiçbir analiz kaydedilmedi. Model yerel Ollama `qwen3:8b`, `num_ctx` 4096, sıcaklık 0._

## 1. Ne değişti (son durum)

**İstem `ollama-15`** (`backend/app/analysis/prompts.py`, `ollama-14` üzerine):
- Kural 4: kaynakta yazmayan niyet/amaç/neden/olası sonuç **yalnız ayrı `inferences` alanında** yazılabilir. Şartlar: çekinceli, `evidence` dayandığı kaynak ifadesi, kaynağa atıf yok ("kaynak belirtiyor", "başlığa göre" yasak). `interpretations` içinde niyet/neden yine yasak.
- Kural 9: mümkünse bir `scenario_positive` ve bir `scenario_negative`, "Eğer … -rsa, … -abilir" kalıbında, alıntılanan olguya dayalı.
- Model şemasında yeni zorunlu alan `inferences` (1–2 öğe; `text`, `refs`, `evidence`).
- Bağlam payı için kural 13, 16 ve 17 kısaltıldı. En uzun olay #244: ~2.494 → ~2.486 tahmini token (sınır 2.596).
- Tahmin istemi (`PREDICTION_SYSTEM`) **değişmedi**.

**Şema / servis / arayüz:**
- `Interpretation.kind` için yeni değer `inference` (eski kayıtlar etkilenmez, `SCHEMA_VERSION` aynı).
- `ollama.parse_content`: `inferences` öğelerini `kind="inference"` olarak alır. Alan yoksa eski çıktı da geçerlidir.
- Arayüz: "3. Yapay zekâ yorumu" bölümünde ayrı başlık **"Yapay zekâ çıkarımı (kaynakta yazmıyor)"**. Olgu ve kaynak iddiası bölümlerinden ayrıdır.

**Korumalar** (`strict.py`, `service.py`):
- `intent_cause_problem(text, evidence, kind)`: `inference` türünde niyet/neden serbest. Yalnız kaynağa atıf (`göre`, `belirt-` (`belirtisi` hariç), `bildiril-`, `öne sürül`, `ifade ed`…) çıkarılır.
  - Çekince zorunluluğu `unqualified_sentences` ile tüm yorumlarda olduğu gibi sürer.
  - Diğer türlerde niyet/neden eskisi gibi çıkarılır.
  - Ek düzeltme: `INTENT` kalıbı "amacıyla"yı (ç→c) kaçırıyordu, `amac[ıi]` eklendi.
- **Yeni `fabricated_outcome`** (dar kapsam, yalnız faiz kararı). Bir yan tümcede şu ikisi birlikteyse öğe çıkarılır:
  - çekincesiz/koşulsuz bir faiz kararı yazılmış ("faiz … sabit tut/kal/bırak", "artır/yükselt", "indir/düşür"),
  - atıf yapılan kaynakta hem faiz sözcüğü hem **aynı yönde** karar fiili yok (hold/held/unchanged/steady… · raise/hike… · cut/lower…).
  - Kaynak gerçek örnekler: A11/#18, A27 ve M10.54 #916 (uydurma); #1021 (kaynak "Fed raises interest rates": doğru, geçmeli).
  - "onayladı/reddetti" gibi başka fiiller gerçek veride uydurma olarak görülmediği için eklenmedi. "değiştir-" ilk taslakta vardı, "değiştirmesi" yanlış pozitif riski yüzünden çıkarıldı.
  - Uygulandığı yerler: yorumlar (alıntının kaynağına karşı) ve tahmin (gerekçe + karşı argüman, atıf yapılan kaynaklara karşı). İzleme maddelerine uygulanmaz ("faizleri artırıp artırmayacağı" yanlış pozitif olurdu).

**Tasarım gerekçesi:**
- İlk deneme `kind="inference"` idi: model çıkarım türünü hiç (0) ya da 1 kez kullandı.
- Ayrı ve zorunlu alan (`minItems 1`) çıkarım üretmenin tek güvenilir yoluydu (§3).
- Senaryolar mevcut `scenario_*` türleriyle modelden geliyor. Yeni arayüz bölümü gerekmedi.
- Büyük şema/arayüz değişikliği yok: bir enum değeri, bir başlık, model JSON şemasında bir alan.

## 2. Yöntem

- **Olaylar:** M10.54'ün 18 olayı (#916, #917, #1092, #358, #476, #668, #617, #577, #1021, #996, #8, #130, #1004, #594, #417, #244, #682, #941).
- **Koşu:** her istem için olay başına tek koşu. Sıcaklık 0 olduğu için M10.54'te iki koşu birebir aynıydı.
- **Ham çıktı tam saklandı** (`docs/review/m1055/*.json`). Aynı ham çıktı farklı koruma sürümleriyle yeniden denetlenebiliyor (`m1055_eval.py reground`).
  - `old_ollama14.json`: `ollama-14` + eski korumalar.
  - `old_ollama14_final_guards.json`: aynı ham çıktı + yeni korumalar.
  - `new_ollama15_final_guards.json`: son `ollama-15` + yeni korumalar.
  - Ara denemeler: `new_ollama15_iter1..4.json`.
- **Betikler:** `m1055_eval.py`, `summ.py`, `stored_check.py`, `shot.mjs`.

## 3. İstem denemeleri (hepsi 18 olay, yeni korumalarla)

| Deneme | Değişiklik | Ham çıkarım | Kalan çıkarım | Boş yorum | Kalan yorum toplamı | Kalan senaryo |
|---|---|---|---|---|---|---|
| iter1 | `kind="inference"` + senaryo isteği | 0 | 0 | 1 | 43 | 11 |
| iter2 | + "nedeniyle" içeren kurgu örnek | 4 | 2 | 4 | 34 | 6 |
| iter3 | örnek çıkarıldı | 1 | 1 | 3 | 34 | 6 |
| iter4 | ayrı `inferences` alanı, isteğe bağlı | 2 | 0 | 2 | 38 | 11 |
| **iter5 (son)** | `inferences` zorunlu, 1–2 öğe | **34** | **16** | **1** | **56** | **10** |

- **iter2 neden geri çekildi:** "nedeniyle" örneği neden-sonuç dilini diğer türlere de yaydı. Bu türlerde niyet çıkarmaları 13'e çıktı.
- **Sonuç:** 8B model, zorunlu olmayan çıkarım alanını neredeyse hiç kullanmıyor.

## 4. Sonuçlar: eski ve yeni

| Ölçüt | `ollama-14` + eski koruma | `ollama-14` + yeni koruma | **`ollama-15` + yeni koruma** |
|---|---|---|---|
| Hata / bağlama sığmayan | 0 | 0 | 0 |
| Boş yorum bölümü | 3/18 | 3/18 | **1/18** (#130) |
| Boş tahmin | 3/18 | 4/18 | 4/18 |
| Yorum: ham → kalan | 56 → 32 | 56 → 32 | 101 → 56 |
| Çıkarım: ham → kalan | – | – | 34 → 16 |
| Senaryo (olumlu + olumsuz): ham → kalan | 2 → 1 | 2 → 1 | 19 → 10 |
| Tahmin: ham → kalan | 18 → 15 | 18 → 14 | 18 → 14 |
| Kalan tahmin gerekçesinde çekince | 2 | 2 | 2 |
| Süre medyanı / en uzun (sn) | 12,9 / 57,5 (ilk çağrı ısınma) | aynı | 17,1 / 22,4 |

- **Süre:** +4 sn medyan. Zorunlu çıkarım alanı daha uzun çıktı demek.
- **Boş tahmin farkı 3 → 4:** #916'nın uydurma "faizlerin sabit kalacağı" tahmini yeni korumayla çıkarıldı (doğru çıkarma).

### Koruma çıkarma nedenleri (18 olay toplamı)

| Neden | ollama-14 / eski | ollama-14 / yeni | ollama-15 / yeni |
|---|---|---|---|
| Yorum: alıntı kaynakta yok | 3 | 3 | 4 |
| Yorum: dil denetimi | 8 | 8 | 9 |
| Yorum: niyet/neden-sonuç (+ çıkarımda kaynağa atıf) | 9 | 9 | 8 |
| Yorum: kaynakta olmayan kavram | 2 | 2 | 12 |
| Yorum: özel isim / süreç / çekincesiz | 0 / 0 / 1 | 0 / 0 / 1 | 3 / 1 / 0 |
| Yorum: tekrar (aynı metin) | 1 | 1 | 8 |
| **Tahmin: uydurma faiz kararı (yeni)** | – | **1** (#916) | **1** (#916) |
| Tahmin: diğer (dil, kavram, isim) | 3 | 3 | 3 |
| İzleme maddesi: kavram / dil / isim | 2 / 1 / 0 | 2 / 1 / 0 | 2 / 1 / 1 |

**34 ham çıkarımın akıbeti (öğe tek tek denetlendi):**
- Kalan: 16.
- Aynı metin başka yorumda zaten var: 6.
- Kavram: 5 (ör. "suçsuz", "ihlal" kaynakta yok).
- Dil: 3 (2'si "Southeast Asian", 1'i çift çekince).
- Alıntı: 1, süreç: 1, isim: 1 ("Çin", #682).
- Kaynağa atıf: 1. #916 "bildirisi … düşüreceğini **belirtirse**": koşullu bir kaynak içeriği varsayımı. Çıkarılması savunulabilir ama sınırda.

## 5. Elle dayanak kontrolü: kalan 16 çıkarımın tamamı

Ölçütler:
- **İşaretli:** ekranda "Yapay zekâ çıkarımı" başlığı altında mı.
- **Dayanak:** alıntı kaynakta kelimesi kelimesine var mı.
- **Çekinceli** mi, **atıfsız** mı.
- **Değerlendirme (A/B/C, CEO, başlığa ve varsa özete göre):**
  - A: alıntılanan olgudan makul ölçüde çıkıyor.
  - B: dayanak var ama çıkarım genel ya da zayıf sıçrama.
  - C: dil bozuk veya ekonomik olarak yanlış okuma.

| # | Çıkarım (kısaltılmış) | İşaretli / alıntı / çekince / atıfsız | Değ. |
|---|---|---|---|
| 916 | FED bildirisi enflasyonu kontrol hedefliyorsa tüketici harcamaları azalabilir | ✓ / ✓ / ✓ / ✓ | B (bildiri içeriği bilinmiyor) |
| 917 | Öngörüler büyümeyi desteklerse yatırımcılar daha çok sermaye aktarabilir | ✓✓✓✓ | B (genel) |
| 917 | Öngörüler riskli görünürse sermaye başka ülkelere gidebilir | ✓✓✓✓ | B (sıçrama) |
| 358 | Anlaşmalar geçerliyse NVIDIA'nın kârı artabilir | ✓✓✓✓ | A |
| 358 | Anlaşmalar geçerliyse Megaspeed'in sermayesi artabilir | ✓✓✓✓ | C (alıcının sermayesi alımla artmaz) |
| 476 | Kredi süreci yeniden başlarsa sektör yatırımları artabilir | ✓✓✓✓ | A |
| 476 | Kredi durmaya devam ederse "yatırımcıların güvenini zedelenebilir" | ✓✓✓✓ | C (dil) |
| 617 | Hesaplama firması yasaklar nedeniyle bu işi yapamazsa Çinli firmanın eğitimi yavaşlayabilir | ✓✓✓✓ | A |
| 1021 | Faiz artışı ilgiyi azaltmazsa piyasalar "daha az etkilenmiş olabilir" | ✓✓✓✓ | C (dolambaçlı, anlamsız) |
| 1021 | Piyasalar faiz artışı sonrası düşerse teknoloji şirketlerinin gelirleri etkilenebilir | ✓✓✓✓ | B (hisse düşüşü gelir etkilemez) |
| 996 | "Uzay teknolojileri sektörü … yatırımları nedeniyle artabilir" | ✓✓✓✓ | C (anlam/dil) |
| 8 | Finansal sonuçlar yatırımcıların riskli yatırım yapmasına yol açabilir | ✓✓✓✓ | B (sonuç içeriği bilinmiyor) |
| 417 | Borçlanma uzun vadeli finansal planın parçası olabilir | ✓✓✓✓ | A (gerçek niyet çıkarımı) |
| 417 | Borçlanma yeni yatırımlara olanak tanıyabilir | ✓✓✓✓ | A |
| 682 | Daha sıkı ihracat kısıtlamaları NVIDIA'nın uluslararası pazar stratejilerini değiştirebilir | ✓✓✓✓ | A |
| 941 | Düzenlemeler ihracata olumsuz "etki yapsa" gelirler azalabilir | ✓✓✓✓ | C (dil: "yaparsa") |

**Özet:**
- İşaretli, kelimesi kelimesine alıntılı, çekinceli ve kaynağa atfedilmemiş: **16/16** (korumalar bunu zorunlu kılıyor).
- İçerik değerlendirmesi: **A 6, B 5, C 5**. Yani kalan çıkarımların **~%31'i** ekranda kusurlu görünecek.
- 16 çıkarımın 11'i aslında **koşullu senaryo** ("Eğer …"). Gerçek niyet/neden çıkarımı az: #417 (2), #617, #682.
- Değerlendirme tek kişinin (CEO agent) okumasıdır. Makaleler açılmadı, yalnız başlık/özet okundu.

## 6. Senaryolar

**Sayı:** kalan senaryo 1 → 10 (olumlu 9, olumsuz 1). Model olumsuz senaryoyu az yazıyor (ham 5).

**Biçim:**
- Hepsi "Eğer …" koşulu taşıyor; belirsizlik böylece açık.
- Hepsinin alıntısı (dayandığı olgu) var.

**Kalite sorunları:**
- #917, #244: anlamca zayıf.
- #941 "etki yapsa": dil hatası.
- #916 "ekonomi artabilir": dil hatası.
- Koruma senaryoda ayrıca "olumlu/olumsuz yön tutarlılığı" denetlemiyor.

## 7. Uydurma sonuç

**18 olay, son sürüm** (korumadan geçen 14 tahmin ve tüm yorumlar elle okundu):
- Yeni koruma 1 uydurma yakaladı: #916 "Bildiride faizlerin sabit kalacağı belirtilir". Kaynak yalnız "issues FOMC statement" diyor.
- Yanlış pozitif: 0. #1021 "Federal Reserve faizleri artırdı" kaynakta var ve geçti.
- **Kaçırılanlar** (kapsam dışı, faiz kararı değil), ekranda görünür:
  1. #8 "Sonuçlar şirketin gelirlerini ve kârlarını artırır". Kaynak yalnız "8-K — Finansal sonuçlar".
  2. #996 tahminde niyet "planlıyor / yatırım yapma planını gösteriyor". Niyet koruması tahmine uygulanmıyor (M10.0 tasarımı).
  3. Karşı argümanda atıf: #577 "…artabileceğini belirtmektedir", #1092 "…belirtilmiş olabilir".
- Bunlar M10.54'te de vardı. Tahmin istemi bu görevde değişmedi.

**Kayıtlı analizlere uygulama** (`stored_check.py`; gerçek DB salt okunur):
- Denetlenen 151 öğe (39 AI analizi, #41 dahil): yorumlar, tahminler, korumanın daha önce çıkardıkları.
- Yeni korumanın yakaladığı: **2**.
  - **A11/#18 tahmini** "FOMC bildirisiyle faiz oranlarını sabit tutma kararı aldı": M10.50 etiketi **unsupported** ("Fed faizi artırdı, sabit tutmadı; koruma kaçırdı"). Doğru yakalama, şu an ekranda görünüyor.
  - **A27/#916** aynı cümle: zaten eski korumayla çıkarılmıştı, etiketi yok.
- **M10.50 etiketiyle karşılaştırma:** faiz içeren 11 etiketli öğenin "supported" olanlarının hiçbiri (A11 ve A22 yorumları, izleme maddeleri) yeni korumaya takılmadı. Yanlış pozitif 0.
- A22'de "faizleri artırarak … büyümeyi yavaşlatmaya karar verdi" (unsupported) yakalanmadı. Faiz artışı kaynakta var; uydurma olan "büyümeyi yavaşlatma kararı" kısmı, kural kapsamı dışında.
- **Not:** M10.50 etiketleri **Review Analyst agent'ının** etiketleridir, insan etiketi değildir.
- **"amacıyla" düzeltmesi:** kayıtlı yorumlarda yeni bir çıkarma yok.
- **Kayıtlı analizlere yazılmadı.** A11 ekranda eski hâliyle kalıyor (koruma yalnız yeni üretimde çalışır).

## 8. Analiz #41 (otomatik analiz, ölçüm sırasında)

- Zamanlanmış otomatik analiz, çalışma ağacındaki değişiklikle **#41 (olay #1292), `ollama-15/ctx4096`, 2026-12-15 21:01 UTC** üretti.
- Bu saatte kod son hâlindeydi: son düzenleme 20:06 UTC'den önce, sürüm adı tüm denemelerde `ollama-15`.
- **#41'in içeriği:**
  - 4 yorum: why_it_matters, affected, scenario_positive, scenario_negative.
  - Çıkarım yok: model yazmadı ya da korumalar çıkardı.
  - 1 tahmin: down.
- Kurul kararı: "yeniden üretilsin (yedekten sonra)". Salt okunur yeniden üretim: girdi özeti aynı, yorumlar ve tahmin birebir aynı (sıcaklık 0). Yazma önbellek isabeti olacağından DB'ye dokunulmadı.
- Kurul kararı: `ollama-15` kalsın.

## 9. Ekran görüntüleri

- Dosyalar: `docs/review/m1055_event417_{1280,390}_{light,dark}.png`. "3. Yapay zekâ yorumu" bölümü; "Yapay zekâ çıkarımı (kaynakta yazmıyor)" başlığı ve 2 çıkarım görünüyor.
- Nasıl üretildi:
  - Gerçek DB'nin **kopyası** (`PAPERCLIP_TASK_SCRATCH_DIR`) üzerinde ayrı backend 8001 çalıştırıldı.
  - #417 için `ollama-15` analizi **yalnız kopyaya** yazıldı. Gerçek DB'de en büyük analiz kimliği 40 kaldı, sonra #41 otomatik analizden geldi.
  - Ekran: Vite 5174, headless Edge/CDP.
  - Geçici Vite ayarı silindi.

## 10. Sınırlar

- 18 olay, tek etkin koşu. Küçük istem değişiklikleri sonuçları belirgin oynatıyor (iter1–5), oranlar kaba.
- A/B/C değerlendirmesi tek agent okumasıdır.
- Uydurma koruması yalnız faiz kararını kapsar.
- Bağlam payı: en uzun olayda ~110 token boşluk kaldı.
