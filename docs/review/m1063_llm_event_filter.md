# M10.63 — Türü boş olaylar: yerel model ile "olay mı, değil mi" denemesi (2026-12-17, CEO + Review Analyst)

Kurulun sözleri (2026-12-17): "devam edelim kaldığımız yerden" (M10.61 önerisinin 2. adımı). **DB yazımı yok**, `backend/.env`
değişmedi, zamanlanmış görev yok, yeni model yok (yalnız `qwen3:8b`), harici AI yok. Betikler `docs/review/m1063/` (git'te);
ham çıktılar (`*.jsonl`, `*.json`, `*.txt`, kör set, anahtar, etiketler) git dışı.

## 1. Sınıflandırıcı (varsayılan KAPALI)

- `backend/app/analysis/event_filter.py`: girdi yalnız **başlık + ilk 3 kaynağın yayıncısı ve kaynak türü**. Haber gövdesi ya da
  özeti gönderilmiyor; yayıncı özeti DB'de saklanmıyor. Çıktı `event` / `not_event` / `unsure` + güven + tek cümlelik gerekçe.
  Ollama JSON şemasıyla alınıyor, sıcaklık 0, tohum 0, `think` kapalı, çıktı en çok 200 token.
- Sağlayıcı değiştirilebilir: `EventFilter` arayüzü. Ollama uygulaması mevcut `OllamaProvider` istemcisini kullanıyor (yalnız
  127.0.0.1, vekil yok, yönlendirme yok, yeniden deneme yok, timeout `OLLAMA_TIMEOUT_SECONDS`).
- **Hata yönetimi:** şemaya uymayan, kesilmiş ya da bozuk çıktı `unsure` olur ve olay **olay olarak kalır**. Sunucuya
  ulaşılamazsa hata yükselir, çalıştırma durur.
- **Kapsam (`reclassify.llm_filter_eligible`):** canlı, türü boş `event`. Kurallar da tür ya da belge vermemeli
  (`reclassify` ile aynı girdi seçimi, yeni yardımcı `rule_classification`). Hiçbir kaynağı `KEEP_AS_EVENT_URLS` içinde
  olmamalı. Dolu tür filtreye hiç girmiyor.
- **Önerilen karar eşiği (`should_demote`):** yalnız `not_event` + `high` belgeye dönmeye aday, gerisi olay kalır.
- **Ayar:** `LLM_EVENT_FILTER_ENABLED=false` (`.env.example`, `config.py`). Kapalıyken `filter_from_settings` None döner.
  **Toplama yoluna bağlanmadı.** Yalnız elle çalışan, salt okunur bir araç var:
  `python -m app.tools.llm_event_filter --out x.jsonl [--ids …]`. Araç DB'yi `mode=ro` ile açıyor. Çalışırken
  `auto_analyze.lock` tutuyor, böylece GPU otomatik analizle paylaşılmıyor (kilit doluysa çalışmıyor).
- Testler: `backend/tests/test_m1063_event_filter.py` (11; sahte HTTP, gerçek model yok).

## 2. Ölçüm (sızıntısız)

**İstem bir kez yazıldı ve hiç değiştirilmedi (`event-filter-1`).** Dev yarısındaki sonuç zaten iyiydi, ayar gerekmedi.
Böylece test yarısı ve yeni kör set istem ayarına hiç girmedi.

- **M10.61 seti (99 karar verilebilir öğe):** 30'u M10.62 kurallarıyla belgeye döndü (`converted`), 69'u hâlâ türü boş.
  69 öğe altın etikete göre tabakalı ve tohum 1063 ile ikiye bölündü: dev 34 (13 olay / 21 değil), test 35 (14 / 21).
- **Yeni kör set (HABA-106, Review Analyst):** M10.61 olayları hariç 527 türü boş olaydan aynı yöntemle 60 öğe (tohum 1063).
  59'u karar verilebilir (24 olay / 35 değil). Etiketler aynı kurallarla verildi, kaynak sayfası açılmadı. V040 bugün kurallar
  nedeniyle uygun değil, ama ölçüme dahil edildi.

| Küme | Kesinlik (belgeye dönen gerçekten olay değil) | Duyarlılık (olay olmayanı bulma) | **Gerçek olayı "olay değil" deme** | unsure |
|---|---|---|---|---|
| dev (34, ayar kümesi) | 17/17 (%100) | 17/21 (%81) | 0/13 | 1 |
| **test (35, dokunulmamış)** | 16/18 (%89; GA %67–%97) | 16/21 (%76) | **2/14 (%14; GA %4–%40)** | 0 |
| **yeni kör (59)** | 23/25 (%92; GA %75–%98) | 23/35 (%66) | **2/24 (%8; GA %2–%26)** | 0 |
| **test + yeni kör (94)** | **39/43 (%91; GA %78–%96)** | **39/56 (%70; GA %57–%80)** | **4/38 (%11; GA %4–%24)** | 0 |
| M10.62 ile belgeye dönen 30 (ek) | — | 21/30 (%70) | — (hepsi olay değil) | 0 |

GA: Wilson %95.

**En pahalı hata: gerçek olayı "olay değil" deme (4 öğe, hepsi `not_event/high`):**

| # | Kör etiket (güven) | Başlık (kısaltılmış) | Model gerekçesi (özet) |
|---|---|---|---|
| 669 (U064) | legal_regulatory (orta) | Trump claimed Nvidia's Jensen Huang was 'exonerated' but AG Blanche leaves open the possib… | iddia/açıklama, somut gelişme yok |
| 837 (U036) | legal_regulatory (orta) | JD Vance Says US Told Nvidia CEO Jensen Huang He Is Not Under Investigation: how 16 outlets… | açıklama, somut gelişme yok |
| 1319 (V006) | export_control (orta) | NVDA, AVGO, MU, AMD Jump Overnight: China Reportedly Says Trump Is Open To More Chip Exports… | fiyat hareketi başlığı |
| 1116 (V057) | legal_regulatory (düşük) | Nvidia, Microsoft Reportedly Rally Big Tech to Fight Washington's Potential Open-Weight AI… | olası düzenleme, somut değil |

Ortak kalıp: **resmî kişilerin açıklamaları** ve **fiyat hareketi başlığına gömülmüş haber**. İstemde "eylemsiz açıklama =
olay değil" kuralı var. Kör etiketçi ise bu açıklamaları soruşturma durumu ya da politika sinyali olarak olay saydı. Dördünün
de kör güveni orta ya da düşük, yani sınır öğeler.

**Güven eşiği ayırt etmiyor:** tüm çalıştırmalarda (dev, test, yeni kör, belgeye dönen 30, canlı; toplam 753 karar) `not_event` kararlarının 335/335'inde ve `event` kararlarının 414/414'ünde `high` dedi. "Yalnız
yüksek güven" eşiği pratikte ham karara eşit. Güven alanı bir koruma sağlamıyor.

**Kaçan olay-değiller** (olay kalıyor; zararsız yön): şirket bülteni gibi görünen küçük ürün/ekosistem duyuruları (Apple Music,
NVIDIA SimReady, ISG raporu), "X stock soaring" fiyat haberleri, yöneticinin uyarı açıklamaları.

**Maliyet:** ~0,9 sn/öğe (canlı çalıştırmada en uzun 1,4 sn; dev çalıştırmasının ilk çağrısı 9,7 sn, model belleğe alınırken). GPU belleği 5,2 GiB (`/api/ps size_vram`,
qwen3:8b, ctx 4096; otomatik analizle aynı model ve bağlam, yeniden yükleme yok). 595 olay ~9 dk.

## 3. Gerçek DB kuru çalıştırma (yazmadan)

`python -m app.tools.llm_event_filter --out docs/review/m1063/live_dry.jsonl` (salt okunur DB, `auto_analyze.lock` tutuldu):

- **Uygun olay 595** (türü boş canlı olay 604; 9'u kurul listesi ya da kural nedeniyle hariç). Sonuç: **olay 338, olay değil 254,
  emin değil 3.** Belgeye dönmeye aday **254 (%43)**.
- Kesinlik %91 (GA %78–%96) ise 254 adayın içinde **~23 gerçek olay (kaba aralık ~10–56)** kaybolur.
- **Haftalık rapor** (varsayılan görünüm, 11–17 Ara; `weekly_impact.py`): **208 → 123 olay (85 çıkar). İlk 5: 0, ilk 10: 0,
  ilk 20: 1 çıkar** — #1056 "Satoshi's $50 Billion in Bitcoin Never Moved, and His Code Style Points to Microsoft" (18. sıra,
  puan 42,5; analiz yazısı, olay değil). Görev ölçütü "ilk 20 değişmemeli" **tam karşılanmıyor**: 1 öğe çıkıyor, ama o öğe
  olay değil. Çıkanların geri kalanı 22. sıra ve sonrası, neredeyse hepsi taban puan 33,5.
- **Rapordan çıkacak olası gerçek olaylar (CEO okuması; M10.61'e göre okumam hoşgörülü olabilir):** #1319 ve #1116/#1031 (kör
  etiketi olay; #1031 aynı haberin kopyası), #1010 "Megaspeed Says Chinese Businessman's Activity Was 'Unrelated…'" (şirket
  açıklaması), #1306/#1331/#1363/#1337 "Huang admits to more affairs…" (kapalı oturum ifadesi; skandalın yeni gelişmesi
  olabilir), #1236 "TensorRT-LLM & NeMo RL … Vera Rubin" (teknik duyuru), #1076 "…Probably Right for NVIDIA to Be Hit with
  Multi-Billion…" (olası ceza yorumu), #1308 "Nvidia freeze hands China's AI chip market to Huawei" (analiz ya da olay).
  Tam liste: `m1063/weekly_impact.txt`.
- **Kurul kararıyla çakışma:** M7.2/M7.5 ve M10.60'ta kurul "fiyat hareketi haberleri olay kalsın" dedi ("eski karar kalsın").
  Model bunları olay değil sayıyor: 254 adayın **42'sinin** gerekçesi fiyat hareketi. Bunların 4'ü korunan "Why … Stock Is
  Up/Down Today" kalıbında (#69, #582, #727, #1376). Açılırsa bu karar fiilen değişir. Kurul eski kararı korumak isterse
  bu kalıplar filtreden kuralla hariç tutulmalı. Bu ek bir iştir, bu dilimde yapılmadı.

## 4. Değerlendirme

- Model **kurallardan çok daha geniş** yakalıyor: kalan türü boş kümenin %43'ü. Kuralların ayıramadığı yorum, analiz, rehber ve
  liste yazıları büyük ölçüde temizleniyor. Kesinlik iyi (%91), ama M10.62 kurallarından (30/30) belirgin biçimde düşük.
- Bedeli, belgeye dönen ~11 yazıdan biri gerçek olay. Kayıplar çoğunlukla Huang/Lutnick skandalının **açıklama** türü
  gelişmeleri, yani tam da kurulun izlediği konu. Bunlar taban puanlı, ilk 20'nin dışında, ve aynı konunun türlü olayları
  raporda kalıyor. Yine de "kaynaksız kayıp" değil, gerçek bilgi kaybı.
- Güven alanı işe yaramıyor. Eşik önerisi (yalnız `high`) korunuyor, ama koruma sağladığı varsayılmamalı.

## 5. Sınırlamalar

- Altın etiketler tek kör okuyucunun, yalnız başlıkla verdiği kararlar. Sınır öğelerde (açıklamalar, "reportedly")
  okuyucular arası uyum ölçülmedi.
- Test kümeleri küçük. Gerçek olay kaybı oranının GA'sı %4–%24.
- Canlı kuru çalıştırma anlık görüntü (604 türü boş olay, 2026-12-17). Toplama sürdükçe küme değişiyor.
- İstem İngilizce ve tek sürüm. Açıklama/fiyat haberi kalıpları için istem iyileştirmesi denenmedi; denenirse yeni bir dev/test
  ayrımı gerekir, çünkü bu kümeler artık görüldü.
- Toplama yolu bağlantısı ve `--apply` yolu **yok**. Her ikisi de kurul onayı ve ayrı iş ister.

## 6. M10.63b — bir iyileştirme turu (2026-12-17)

Kurulun sözleri (2026-12-17): "Şimdi uygulama, bir tur iyileştir (Önerilen)". (a) Filtre kapalı kalır. (b) Mevcut kayıtlara
uygulanmaz. DB yazımı yok.

### 6.1 Değişiklikler (ön koşul; istem DEĞİŞMEDİ, hâlâ `event-filter-1`)

Değişiklikler `backend/app/ingestion/classify.py` içinde. `reclassify.llm_filter_eligible` olay başlığına ve **her kaynak
başlığına** bakıyor; eşleşen olay filtreye hiç girmiyor. Bu ön koşullar tür ya da kind vermez, olay olarak kalır.

- **`PRICE_MOVE_HEADLINE`** (kurul maddesi 1): "Why … stock/shares …", "stocks/shares" + 60 karakter içinde hareket fiili
  (M10.60 `_STOCK_MOVE` listesi; "wake-up" gibi tireli kullanım hariç), 3+ büyük harfli sembol listesi ("NVDA, AVGO, MU, AMD
  Jump …"). "Stocks Slide x% as …" zaten M10.60 kuralıyla belgeye dönüyor, filtreye hiç gelmiyor.
- **`STATEMENT_HEADLINE`** (kurul maddesi 2): says/said, tells/told, warns, testify/testimony, admits, denies, confirms,
  acknowledg*, claims, urges, vows, reportedly.

**Madde 2'de neden ön koşul seçildi?** İki seçenek **ayar kümesinde** (dev + test + V = 128 öğe; nihai sayı değil) karşılaştırıldı
(`m1063/compare_b.py`). Fiyat ön koşulu her ikisinde de var:

| Seçenek | Kesinlik | Duyarlılık | Gerçek olay kaybı |
|---|---|---|---|
| C: yalnız fiyat ön koşulu | 51/54 | 51/77 (%66) | 3/51 |
| **A: + açıklama ön koşulu (seçilen)** | **44/44** | **44/77 (%57)** | **0/51** |
| B: istemde açıklama = olay kuralı (`exp_prompt.py`) | 44/45 | 44/77 (%57) | 1/51 (#267) |
| D: A + B | 39/39 | 39/77 (%51) | 0/51 |

A, B ile aynı duyarlılıkta daha az kayıp veriyor. Ayrıca kuralla çalışıyor, açıklanabilir ve istemi değiştirmiyor. İstem
değişmeyince yeni kör set ölçümü de temiz kalıyor.

### 6.2 Nihai ölçüm: yeni, dokunulmamış kör set (HABA-107, 80 öğe)

`sample_b.py`: tohum 10632. Evren, önceki 160 öğe hariç 474 türü boş olay; yöntem aynı. Review Analyst 80 öğenin hepsini
etiketledi: 33 olay / 47 olay değil, karar verilemez 0, güven yüksek 25 / orta 41 / düşük 14. Ölçüm **sistemin tamamı** için
yapıldı: ön koşula takılan öğe olay kalır (`measure.py --system`).

| | Sayı (Wilson %95 GA) |
|---|---|
| Kesinlik (belgeye dönen gerçekten olay değil) | **22/25 (%88; GA %70–%96)** |
| Duyarlılık (olay olmayanı bulma) | 22/47 (%47; GA %33–%61) |
| **Gerçek olayı "olay değil" deme** | **3/33 (%9; GA %3–%24)** |
| unsure | 0/80 |
| Ön koşul / kural nedeniyle filtre dışı | 15/80 |

**Kayıplar (3):**

| # | Kör etiket (güven) | Başlık (kısaltılmış) | Neden ön koşul yakalamadı |
|---|---|---|---|
| 578 (W003) | event_no_type: 10-Q gecikmesi | Nvidia Is Plunging on Expected Delay of 10-Q Filing. Experts Weigh in… | "stock/shares" sözcüğü yok |
| 219 (W012) | event | White House downplays security risk of Jensen Huang's affair… | "downplays" listede yok |
| 1236 (W077) | event: product_tech | NVIDIA TensorRT-LLM & NeMo RL Become the Engines That Accelerate Vera Rubin… | açıklama değil, teknik sonuç |

**Hedef karşılanmadı.** Ayar kümesindeki 0/51 kayıp yeni sette 3/33 oldu. Ön koşullar bilinen kayıpları kapattı, ama yeni kayıplar
başka kalıplardan çıktı. Kayıp oranı %11'den %9'a indi; GA'lar örtüşüyor, yani fark anlamlı değil. M10.62 düzeyi (30/30, kayıp 0)
uzakta. Duyarlılık da %70'ten %47'ye düştü, çünkü ön koşullar yorum yazılarını da filtre dışında tutuyor. Kaçan olay-değillerin
8'i ön koşul yüzünden kaçtı ("Why Nvidia Stock Just Dropped Again", "JPMorgan Says …").

### 6.3 Canlı kuru çalıştırma (yazmadan; `live_dry_b.jsonl`, `weekly_impact_b.txt`)

- Uygun olay **595 → 459**. Ön koşul 136 olayı filtre dışında tutuyor; ilk turun 254 adayından 64'ü artık korunuyor. Aynı
  öğelerde model kararı değişmedi (0 fark; sıcaklık 0).
- **Belgeye dönmeye aday: 190.** Tahmini gerçek olay kaybı ~23 (190 × %12; kaba aralık 8–57).
- **Haftalık rapor** (11–17 Ara): 208 → **146** (62 çıkar). İlk 5: 0, ilk 10: 0, ilk 20: **1** (#1056, Satoshi/Bitcoin analiz
  yazısı; olay değil).
- **Korunanlar** (ilk turda kayıp ya da olası kayıptı): #669, #837, #1319, #1116/#1031, #1010 (Megaspeed açıklaması),
  "Huang admits…" haberleri, dört "Why AMD stock … today".
- **Hâlâ olası kayıplar (CEO okuması, hoşgörülü olabilir):** #1236 (kör etiketi olay), #1308 "Nvidia freeze hands China's AI chip
  market to Huawei", #1076 "…Probably Right for NVIDIA to Be Hit with Multi-Billion…", #578 ve #219 (kör etiketi olay; rapor
  döneminin dışında).

### 6.4 Testler

`tests/test_m1063_event_filter.py`: 22 test (11 yeni: fiyat ve açıklama ön koşulları, "wake-up" ve "Up to … Stock Awards" yanlış
eşleşmeleri, kaynak başlığından dışlama). Backend tam takım: **1604 geçti / 7 seçilmedi**.

### 6.5 Değerlendirme ve öneri

Bu turda öngörülebilir kayıplar kapandı. Ama 8B model başlıktan "olay mı" ayrımını yaklaşık 10 yazıda bir hatayla yapıyor,
ve hata kalıpları dağınık. Her kalıbı kuralla kapatmak, M10.60–62'deki kural yoluna geri dönmek demek. **Önerim: filtre kapalı
kalsın ve mevcut kayıtlara uygulanmasın.** Kod salt okunur ölçüm aracı olarak kalabilir. Raporun alt sıralarındaki taban puanlı
türsüz yazılar ilk 20'yi etkilemiyor. Bunlar sorun olursa daha ucuz bir yol, arayüzde "türsüz / taban puan" öğelerini ayrı
göstermek olabilir. Bu ayrı bir karar ve ayrı bir dilim ister; açılmadı.

## 7. Kurul kararı (2026-12-17)

Kurulun sözleri: **"Kapalı kalsın (Önerilen)"**.

- Yerel model filtresi KAPALI kalıyor (`LLM_EVENT_FILTER_ENABLED=false`). Mevcut kayıtlara uygulanmadı, DB'ye hiçbir şey
  yazılmadı.
- Kod yalnız salt okunur ölçüm aracı olarak kalıyor: `python -m app.tools.llm_event_filter`. Toplama yoluna bağlı değil,
  `--apply` yolu yok.
- Ham çıktılar (`docs/review/m1063/*.json|*.jsonl|*.txt`, `blind_items.md`, `key/`, `labels/`, `b/`) git dışı. Git'te yalnız
  betikler var.
