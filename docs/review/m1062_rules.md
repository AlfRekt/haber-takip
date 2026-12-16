# M10.62 — Türü boş olaylar: blog, piyasa özeti ve analist notu kuralları (2026-12-16, CEO)

Kurulun sözleri (2026-12-16): "Evet, görev aç" (M10.61 önerisinin 1. adımı). Yerel model, yeni tür ve DB yazımı bu dilimde yok.
Betikler: `docs/review/m1062/measure.py` (kesinlik), `docs/review/m1062/weekly_impact.py` (rapor etkisi). Çıktılar:
`measure.txt`, `dry_type_changes.txt`, `weekly_impact.txt` (aynı klasör). Başlıklar kısaltılmıştır.

## 1. Kurallar (`backend/app/ingestion/classify.py`)

Hepsi **yalnız içerik kuralları tür veremediğinde** çalışır. Dolu tür hiçbir zaman değişmez (M10.60 tasarımı).

| Kural | Kaynak | Sinyal | Tür / kind |
|---|---|---|---|
| `commentary.company_blog` | yalnız `company_pr` | **yayın kanalı (URL)** blog + başlıkta bülten/ürün sözcüğü yok | commentary / document |
| `roundup.wire_column` | yalnız `news_aggregated` | "MORNING BID", "GLOBAL MARKETS-", "Asia stocks/shares/markets", "US Equity Investors" | roundup / document |
| `roundup.multi_index` | yalnız `news_aggregated` | iki **farklı** endeks adı (Nasdaq / Dow / S&P 500) | roundup / document |
| `commentary.analyst_rating` | yalnız `news_aggregated` | "kept/maintains its Buy…", "stock/share target" | commentary / document |
| `commentary.bank_view` | yalnız `news_aggregated` | banka/aracı kurum adı + tone/view/stance/target/rating (2 sinyal) | commentary / document |

**Blog kanalı neden URL?** Yayıncı adı yetmiyor: Microsoft Source ve NVIDIA Newsroom akışları hem blog hem basın bülteni
yayımlıyor (ör. türsüz #465 "Microsoft announces quarterly dividend" news.microsoft.com/source/2026/… üzerinde).

- **Blog sayılan kanallar:** blog.google (Google blog akışının tamamı), blogs.nvidia.com, blogs.microsoft.com, blogs.windows.com,
  linkedin.com (yönetici paylaşımları), news.microsoft.com/source/…/features, microsoft.com/<dil>/(research|education|security|
  microsoft-cloud), commandline/quantum/techcommunity.microsoft.com, microsoft.github.io.
- **Blog sayılmayan (bülten) kanallar:** nvidianews.nvidia.com, ir.amd.com, apple.com/newsroom, news.microsoft.com/source/<yıl>/…,
  news.microsoft.com/<duyuru>, microsoft.ai/news, news.xbox.com. Apple Newsroom kör örneklemde yoktu. Bu yüzden eklenmedi.
- **Blog kanalında da olay kalanlar:** başlıkta announc*, launch*, unveil*, introduc*, availab*, acquir*/acquisition/merger,
  dividend, results/earnings, appoint*, "comes to", "out now", "meet the new", expand* ya da ürün fiili (`_PRODUCT_VERB`:
  ships, open-source, rolls out…) varsa. Daraltma gerekçeleri: türü dolu bültenler #91/#311/#1188 (bölüm 2), "Microsoft to
  expand Maia chip" (#35, gerçek duyuru), "NVIDIA and AWS Bring Vera Rubin to General Availability" (#370).
- **Toplama anında da aynı kural:** `official_rss` artık `classify_source(…, url)` kullanıyor. Yeni blog yazıları belge olarak
  gelir ve `reclassify` ile tutarlı kalır. Düzenleyici akışlar için sonuç `classify_title` ile aynı.
- `reclassify`: URL yalnız **tek kaynaklı** olayda verilir. Birleşmiş olayda bülten de olabilir, o yüzden blog kuralı uygulanmaz.
- Piyasa özeti yedeği yorum kurallarından **sonra** çalışır. Böylece zaten yorum belgesi olan #270/#751 roundup'a geçmez.

**Korunan kararlar:** M7.2/M7.5 ("Why … stock is down today" ve sektör hisse haberleri olay kalır) ile M3.2 ("… comes to … app"
türsüz olay) testlerle korunuyor.

## 2. Ölçüm (salt okunur, `measure.py`)

**M10.61 kör etiketleriyle kesinlik (100 öğe):**

| Kural | Değiştirdiği | Kör etiket `not_event` | Gerçek olay |
|---|---|---|---|
| commentary.company_blog | 22 | 22 | 0 |
| roundup.wire_column | 4 | 4 | 0 |
| roundup.multi_index | 1 | 1 | 0 |
| commentary.analyst_rating | 2 | 2 | 0 |
| commentary.bank_view | 1 | 1 | 0 |
| **Toplam** | **30** | **30** | **0** |

Blog kuralı kör örneklemin company_pr tabakasındaki 23 blog yazısının 22'sini yakalıyor. Kaçan U081 "The latest AI news we
announced in November 2026": "announced" bülten sözcüğü korumasına takılıyor, olay kalıyor. Kör etiketi gerçek olay olan iki
company_pr öğesi (U001 MAI Transcribe, microsoft.ai; U072 Nano Banana 3 "comes to") **olay kalıyor**. Kesinlik 30/30
(Wilson %95 GA %89–%100).

**Dolu türlü canlı olaylar (147):** yeni kalıplarla 1 eşleşme (#682 export_control "Nvidia stock target cut at Citi on stricter
U.S. export control"). **Tür değişen 0.**

**Son 30 günün türü dolu company_pr bültenleri (21 kaynak):** blog kuralı eşleşmesi **0**. Daraltmadan önce 3'tü (#91 "Out Now",
#311 "Open Source", #1188 "Meet the new"). Tür kapısı yüzünden bunların türü zaten değişmiyordu, ama kural daraltıldı.

## 3. Gerçek DB kuru çalıştırma

`python -m app.ingestion.reclassify --type-changes-only` (gerçek DB'nin kopyasında, `--apply` yok): **151 değişiklik**, hepsi
türü boş `event` → `document`.

| Geçiş | Sayı |
|---|---|
| - / event → commentary / document (`company_blog`) | 138 |
| - / event → roundup / document (`wire_column`) | 8 |
| - / event → commentary / document (`analyst_rating`) | 2 |
| - / event → commentary / document (`bank_view`) | 2 |
| - / event → roundup / document (`multi_index`) | 1 |

Dolu tür değişen: 0. Kopyaya uygulanınca ikinci kuru çalıştırma: **0**.

**Haftalık rapor (varsayılan dönem 10–16 Ara):** 274 → **230** olay (44 çıkar). İlk 5 / 10 / 20'den çıkan: **0 / 0 / 0**. İlk 5
aynı (#996, #1091, #1021, #1330, #1320). Çıkanların en yükseği #1245 (36,5, 28. sıra), kalan 43'ü taban puan 33,5.

**Kaybolacak olası gerçek olaylar (CEO okuması; M10.61'e göre okumam hoşgörülü olabilir).** Hepsi taban puanlı ve ilk 20'nin dışında:

| # | Başlık | Not |
|---|---|---|
| 1297 | Gemini Decision 2: A frontier decision model | model duyurusu (blog biçiminde) |
| 1346 | Advancing frontier cyber defense with Gemini Titanium | olası model/ürün duyurusu |
| 896 | Bringing the Gemini agent to businesses everywhere | ürün yaygınlaşması |
| 980 | Accurate, robust transcription for real-world audio | olası model duyurusu |
| 28 | OCP Global Summit: … NVIDIA Opens Vera Rubin Architecture … | mimari açılımı |
| 310 | NVIDIA Strengthens US Quantum Leadership With Groq 3 LPX Breakthrough … | teknik duyuru |
| 103 | Bringing Salesforce to Copilot … (Nadella, LinkedIn) | ortaklık işareti |
| 1287 | Microsoft joins New Mexico's push to become a quantum computing hub | yatırım/ortaklık |
| 880 | Bringing a Google quantum computer to MIT's campus | küçük ortaklık |
| 1268, 1189, 809/819/822 | Lyria 4; Gemini Live upgrade; Nano Banana 3 (3 yazı) | **aynı konunun türlü olayı kalıyor** (#1269, #446, #821) |

Yani 9 tekil olası olay, 5 yazının konusu da ayrı bir türlü olayda zaten var. Kör örneklemde blog kuralının kesinliği 22/22. Bu,
138 yazıda ~0–20 gerçek olay kaybı ile tutarlı (GA üst sınırı ~%15).

## 4. Uygulama (kurul kararı, 2026-12-17)

Kurulun sözleri: "9 olası olay hariç (Önerilen)". 151 değişiklikten #1297, #1346, #896, #980, #28, #310, #103, #1287, #880 hariç
tutuldu, kalan 142 uygulandı.

- **Kalıcı hariç tutma:** `classify.KEEP_AS_EVENT_URLS` adında 9 kaynak URL'sinden oluşan bir liste var; `is_company_blog` bu
  adresler için yanlış döner. Olay kimliği yerine URL seçildi: DB yeniden kurulsa da geçerli, toplama ve `reclassify` aynı
  listeyi görüyor, şema değişikliği yok. Yalnız blog kuralını kapatıyor: olaylar türsüz `event` kalır, tür atanmaz. Test:
  `test_board_kept_blog_urls_stay_events`, `test_reclassify_keeps_board_excluded_blog_event`.
- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1062-apply.20261217-002027.db` (`integrity_check` ok, 1377 olay).
- **Kuru çalıştırma** (gerçek DB, kilit yok, aynı bayraklar): 142. 151'lik listeden eksik olanlar tam bu 9, fazla 0, satırlar
  birebir aynı (`m1062/dry_pre_apply.txt`).
- **`--apply`:** 142 güncellendi (`m1062/apply_output.txt`). İkinci kuru çalıştırma **0** (`m1062/dry_post_apply.txt`).
  `integrity_check` ok.
- **API doğrulaması** (canlı `GET /api/report/weekly?demo=false`, 10–16 Ara): yedekte 277 olay (dünden beri yeni haber geldi),
  şimdi **237**. İlk 20 **aynı sırada**. Dönem içindeki hariç olaylar (#980, #1287, #1297, #1346) raporda. Dokuzu da
  `GET /api/events/{id}` ile `kind=event`, tür boş (`m1062/weekly_impact_applied.txt`).
- Geçişler: 129 blog, 8 + 1 piyasa özeti, 2 + 2 analist notu.

## 5. Sınırlamalar

- `KEEP_AS_EVENT_URLS` elle bakılan bir liste. Aynı yazı başka bir URL ile gelirse (ör. sorgu parametresiyle) blog kuralı
  yine uygulanır.

- Kanal listesi canlı DB'de görülen URL'lerden çıkarıldı. Yeni bir blog alt alanı (ör. başka bir microsoft.com yolu) olay
  olarak kalır. Bu güvenli yönde bir hata.
- Bülten sözcüğü koruması başlığa bakıyor. "Bringing X to Y" biçimli ürün yazıları belgeye döner (yukarıdaki liste).
- Piyasa özeti / analist kalıpları canlı DB'de az örnekle (≤8) doğrulandı.
- Çok kaynaklı company_pr olaylarında blog kuralı çalışmaz (URL verilmez).
