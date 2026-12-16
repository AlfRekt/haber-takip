# Birleştirme önerisi kararları — 2026-12-16 (HABA-99, M10.58, CEO)

Kurul yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03). Bu tur için kurulun sözleri (2026-12-16): "önerindeki sırayla ilerleyelim".

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1058_merge_review_20261216_135354.db` (sqlite `backup()`, `integrity_check` = ok). İlk yazımdan önce alındı. `ingest.lock` ve `auto_analyze.lock` yoktu. Son toplama turu 13:45'te bitmişti.
- Başlangıç (yeniden ölçüldü): 12 `pending`, 145 `rejected`. Görev metni 10 diyordu; S295 ve S296 16 Ara 08:30'da eklenmiş. 12'sinin hepsi ekranda (iki tarafı da canlı olay).
- Kuru çalıştırma: `GET /api/grouping/review` her çift için korunacak (`into`) ve taşınacak (`other`) olayı gösterdi. Plandaki yönlerle birebir aynıydı (S279 #67 ← #195, S282 #595 ← #694).
- Uygulama sırası: önce iki birleştirme (`POST …/{id}/merge`), sonra liste yeniden çekildi (beklenen 10 kimlik doğrulandı), sonra 9 ret tek tek (`POST …/{id}/reject`). Toplu ret ucu kullanılmadı.
- Sonuç: 2 birleştirme, 9 ret, 1 beklemede. DB: 1 `pending` (S283), 154 `rejected`. Daha önce reddedilmiş hiçbir öneri yeniden açılmadı.

Karar ölçütü (önceki turlarla tutarlı): Sonraki yazı yeni bir gelişme taşımıyorsa ve aynı gelişmeyi yeniden aktarıyorsa birleştirilir. Yeni bir gelişme (ayrı oturum, yeni açıklama, yeni soruşturma), takip veya yorum yazısı ("Time to buy?", "renews focus") ya da günlük/haftalık piyasa özeti ise reddedilir. Emin olunamayan çift beklemede kalır.

## Birleştirilenler (2) — geri alınamaz

| Öneri | Olaylar (korunan ← taşınan) | Kaynaklar | Gerekçe |
|---|---|---|---|
| S279 | #67 ← #195 | #67: "Market Chatter: Hackers Breach US Air Force Cloud Platform Powered by Microsoft, Amazon, Oracle, Alphabet" (Yahoo/Finnhub, 27 Kas 12:21). #195: "Microsoft (MSFT) Drawn Into US Air Force Cloud One Breach Questions" (Yahoo/Finnhub, 29 Kas 18:06) | Aynı olay: US Air Force Cloud One ihlali. #195 aynı ihlali Microsoft açısından aktarıyor ve başlığında yeni bir gelişme (açıklama, soruşturma, yaptırım) yok. Sonuç: #67'de 2 kaynak, puan 33.5, `single_source`. |
| S282 | #595 ← #694 | #595: "Nvidia misses quarterly filing deadline for first time in 20 years…" (Livemint, 5 Ara 01:42). #694: "Nvidia misses filing deadline as investigation widens" (Yahoo, 7 Ara 13:53) + "Nvidia Is Supposed to Submit Its 10-Q Filing by Dec. 9…" (Yahoo, 8 Ara 17:41; M10.40'ta #694'e katılmıştı) | Aynı gelişme: Nvidia'nın 10-Q son tarihini kaçırması. 9 Ara'lık uzatılmış son tarih bu gecikmenin devamı. Asıl 10-Q (#943, 9 Ara) ayrı kayıt olarak duruyor. Sonuç: #595'te 3 kaynak, `single_source`. |

## Reddedilenler (9) — `/reopen` ile geri alınabilir

| Öneri | Olaylar | Kaynaklar | Gerekçe |
|---|---|---|---|
| S280 | #151 ↔ #508 | #151: "Lutnick and Huang are testifying…" / "Chips, China, espionage: Nvidia boss to face scrutiny…" (28–30 Kas, 7 kaynak). #508: "Read Nvidia CEO Jensen Huang's opening statement to the Senate Banking Committee tomorrow" (CBS News, 3 Ara) | #151 ifadenin duyurusu ve önizlemesi. #508 açılış konuşmasının metni, yani ifadenin içeriği ve yeni bir gelişme. Oturumun kendisi ayrı olay (#563). |
| S281 | #463 ↔ #637 | #463: "Lutnick to testify on Nvidia scandal after Senate GOP's subpoena threat" (Fox News, 2 Ara; Malay Mail 3 Ara). #637: "Trump's Commerce Chief Lutnick Says 'I Have Nothing to Hide.' His December 17 Hearing…" (Yahoo, 6 Ara) | #463 Lutnick'in ifade vermeyi kabul etmesi. #637 dört gün sonraki yeni açıklaması ve oturum önizlemesi. |
| S284 | #595 ↔ #846 | #846: "Update: Technology Helps Lift US Equity Indexes as Fed Kicks Off Policy Meeting, Nvidia's Quarterly Filing Deadline Approaches" (Yahoo, 8 Ara) | #846 günlük piyasa özeti ve birçok habere değiniyor. Son tarih haberinin kaynağı değil. |
| S286 | #768 ↔ #889 | #768: "Nvidia's secret 2020 China deal over $6.9 billion Mellanox acquisition revealed…" (Hindustan Times, 7 Ara). #889: "DOJ Case Renews Focus On What Nvidia Knew Of Alleged Smuggling" (NDTV Profit, 9 Ara) | Farklı konular: Mellanox anlaşması ve Megaspeed davası. #889'un #828/#883 ile eşleşmesi M10.45'te zaten reddedilmişti (S287/S288). |
| S289 | #889 ↔ #1004 | #1004: "Embattled Nvidia CEO faces new Congress grilling" (Bangkok Post, 10 Ara) | #1004 yeni bir Kongre oturumu (House Intelligence). #889 dava yorumu. Farklı gelişmeler. |
| S291 | #733 ↔ #1050 | #733: "US Equity Markets End Lower Amid Nvidia Concerns, Tesla-SpaceX Merger Talks End" (Yahoo, 7 Ara). #1050: "Stock Market Tumbles Amid Hawkish Fed, Nvidia Woes; Tesla Dives As SpaceX Talks End: Weekly Review" (Yahoo, 11 Ara) | İkisi de farklı günlere ait piyasa özeti (günlük ve haftalık). Tek bir olay değiller. |
| S294 | #990 ↔ #1148 | #990: "Nebius Sinks 7% as Nvidia Flags Neocloud Financing Delays: Cramer Says…" (Yahoo, 10 Ara). #1148: "CoreWeave, IREN and Nebius Slump After Nvidia Flags Neocloud Funding Delays. Time to Buy?" (Yahoo, 14 Ara) | #1148 dört gün sonra yazılmış yatırım yorumu ("Time to Buy?"). M10.45'teki S287 kararıyla aynı ölçüt: takip/yorum yazısı olaya kaynak yapılmaz. |
| S295 | #1094 ↔ #1320 | #1094: "Commerce officials say Nvidia CEO Jensen Huang's clout with Trump slowed export control probes…" (CBS News, 12 Ara). #1320: "Nvidia's Huang Faces Fresh Scrutiny As New York Reportedly Probes Board Oversight — Lutnick Defends Export Controls" (Yahoo, 16 Ara) | #1320 yeni bir gelişme: New York'un yönetim kurulu denetimini soruşturduğu haberi. |
| S296 | #1292 ↔ #1320 | #1292: "Nvidia Spent Years Fighting To Keep China Sales Alive. Now It's Halting Shipments…" (Yahoo + IBTimes, 15 Ara) | Farklı gelişmeler: Çin sevkiyatlarının durdurulması ve New York soruşturması. |

## Beklemede (1)

| Öneri | Olaylar | Kaynaklar | Neden beklemede |
|---|---|---|---|
| S283 | #597 ↔ #825 | #597: "Nvidia delays SEC quarterly report as it investigates 'material weaknesses' in its internal controls" (CBS News, 5 Ara). #825: "Nvidia Stocks Fall 5.72% as Delayed 10-Q Flags Material Weaknesses in Controls" (Yahoo, 8 Ara) | Belirsiz. #825 ya 5 Ara'daki gecikme bildiriminin geç aktarımı ya da 8 Ara'daki ayrı bir fiyat hareketi. Başlık iki okumaya da uyuyor ve kaynak metni ayırt etmeye yetmiyor. Birleştirme geri alınamadığı için bekletildi. |

## Sonradan gelen öneri (16 Ara 13:30) — S297 reddedildi

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1058_s297_reject_20261216_170925.db` (`integrity_check` = ok). Kilit dosyası yoktu.

| Öneri | Olaylar | Gerekçe |
|---|---|---|
| S297 | #1322 ↔ #1330 | #1330: "EU General Court Rules in Nvidia's Favour Over Antitrust Review of Run:ai Acquisition" (16 Ara). #1322: "Jensen Huang's Affairs With Foreign Women Spark 'Blackmail' Fears in Congress…" (16 Ara). Ortak olan yalnız Nvidia ve tarih; konular tamamen farklı. |

Son durum: 1 `pending` (S283), 155 `rejected`.

## Not (bu turun kapsamı dışında, karar verilmedi)

- Nvidia 10-Q gecikmesi birçok olaya dağılmış durumda: #576, #577, #578, #595, #597, #756, #762, #775, #786, #859 ve diğerleri. #595 ile #597 aynı gün ve aynı gelişme, ama aralarında bir öneri yok. Toplu yeniden gruplama bu görevin kapsamı dışında; yalnız not edildi.
