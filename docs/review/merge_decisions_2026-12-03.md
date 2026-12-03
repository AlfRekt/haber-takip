# Birleştirme önerisi kararları — 2026-12-03 (HABA-75, CEO)

Kurul yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03).

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_review_20261203_112935.db` (sqlite `backup()`, `integrity_check` = ok). Yedek, tüm POST işlemlerinden önce alındı.
- Başlangıç: DB'de 118 `pending`; `GET /api/grouping/review` 116 gösterdi (S64 ve S73'ün bir tarafı olan #319 canlı olay değil, bu yüzden ekranda yok. Bu iki öneriye dokunulmadı).
- Sonuç: 12 birleştirme, 63 ret, 9 bekleyen (ekranda). DB'de: 11 `pending` (9 + S64/S73), 63 `rejected`.
- Yöntem: Her çift için iki olayın başlığı, tarihi, şirketi ve kaynak yayıncısı tek tek okundu. Kayıtlı özetlerin çoğu yalnız başlıktan ibaret. İki birincil kaynak doğrudan okundu: #244 ve #273 için NVIDIA Newsroom, 2026-11-30 tarihli resmî açıklamalar. #273'ün açıklaması İsrail için 200.000+ GPU ve 2030 hedefini, #244'ünki ise ürün konum doğrulamasını içeriyor. Eşik ya da küme düzeyinde karar verilmedi.
- Sıra: Birleştirme yalnız iki canlı olay arasında yapılabildiği için zincirler doğru sırayla uygulandı. Kalan öneriler, birleştirmeler sonrasında yeniden çekilip güncel çiftlerine göre kontrol edildikten sonra reddedildi.

## Birleştirilenler (12) — geri alınamaz

| Öneri | Olaylar (korunan ← taşınan) | Gerekçe |
|---|---|---|
| S51 | #281 ← #299 | Aynı gün, aynı NVIDIA uyum/izleme programı duyurusunun haberleri. |
| S42 | #250 ← #281 | #281, #250'deki resmî açıklamanın haberi; aynı duyuru. |
| S32 | #244 ← #250 | Birebir aynı başlık ve saat; resmî açıklamanın yeniden yayımı. |
| S57 | #244 ← #320 | Aynı resmî açıklamanın 31 dk sonraki özeti. |
| S38 | #273 ← #278 | Birebir aynı başlık ve saat; İsrail altyapı açıklamasının yeniden yayımı. |
| S52 | #273 ← #316 | Aynı gün, aynı İsrail altyapı duyurusu. |
| S78 | #273 ← #381 | Ertesi gün aynı duyurunun haberi; 200.000 GPU/2030 rakamı resmî açıklamada var. |
| S79 | #273 ← #385 | #381 ile aynı ajans metni; aynı duyuru. |
| S80 | #273 ← #388 | Aynı duyurunun aynı rakamlı haberi. |
| S24 | #183 ← #220 | Aynı gün, aynı ajans önizlemesi: NVIDIA CEO'sunun Kongre sorgusu. |
| S91 | #413 ← #428 | Aynı gelişme: DOJ celbi haberi (biri hisse tepkisini vurguluyor). |
| S102 | #433 ← #435 | Aynı gelişme: Ticaret Bakanı'nın ifadeden çekilmesi ve Senato başkanının açıklaması. |

Zincir sonucu: #299 → #281 → #250 → #244; #320 → #244.

## Reddedilenler (63) — geri alınabilir (`POST /api/grouping/suggestions/{id}/reopen`)

Çiftler ret anındaki (birleştirmeler sonrası güncel) hâlleridir.

| Öneri | Olaylar | Gerekçe |
|---|---|---|
| S1 | #44–#46 | Apple'ın iki farklı ürün duyurusu. |
| S7 | #44–#45 | Apple'ın iki farklı ürün duyurusu. |
| S8 | #45–#46 | Apple'ın iki farklı ürün duyurusu. |
| S2 | #130–#199 | Yeni ABD kısıtı ile Kongre soruşturma hazırlığı ayrı gelişmeler. |
| S3 | #131–#199 | Sevkiyat durdurma ile Kongre soruşturması ayrı. |
| S4 | #154–#199 | Çin'de sunucu ilanı raporu ile Kongre soruşturması ayrı. |
| S5 | #156–#199 | Kaçakçılık bağlantısı raporu ile Kongre soruşturması ayrı gelişmeler. |
| S6 | #168–#199 | Sevkiyat durdurma ile Kongre soruşturması ayrı. |
| S10 | #130–#154 | Kısıt kararı ile Çin'deki ilan raporu ayrı. |
| S11 | #131–#154 | Sevkiyat durdurma ile ilan raporu ayrı. |
| S12 | #130–#156 | Kısıt kararı ile kaçakçılık raporu ayrı. |
| S13 | #131–#156 | Sevkiyat durdurma ile kaçakçılık raporu ayrı. |
| S14 | #154–#156 | İki farklı rapor: ilan fiyatı ile kişi/şirket bağlantısı. |
| S17 | #154–#168 | İlan raporu ile sevkiyat durdurma ayrı. |
| S18 | #156–#168 | Kaçakçılık raporu ile sevkiyat durdurma ayrı. |
| S20 | #144–#184 | Siyasi destek açıklaması ile piyasa yorumu ayrı. |
| S21 | #168–#214 | Sevkiyat durdurma ile rakiplere fırsat analizi ayrı. |
| S22 | #199–#214 | Kongre soruşturması ile pazar analizi ayrı. |
| S25 | #168–#225 | Sevkiyat durdurma ile Gigabyte hisse tartışması ayrı. |
| S26 | #199–#225 | Kongre soruşturması ile Gigabyte gelişmesi ayrı. |
| S27 | #214–#225 | Pazar analizi ile Gigabyte gelişmesi ayrı. |
| S28 | #184–#231 | Farklı tarihli, farklı şirketlere dair iki piyasa yorumu. |
| S29 | #199–#244 | Kongre soruşturması ile şirketin uyum programı duyurusu ayrı. |
| S30 | #214–#244 | Pazar analizi ile uyum programı duyurusu ayrı. |
| S31 | #225–#244 | Gigabyte gelişmesi ile uyum programı ayrı. |
| S33 | #168–#265 | Sevkiyat durdurma ile Gigabyte'ın müşteri tespiti ayrı. |
| S34 | #199–#265 | Kongre soruşturması ile Gigabyte tespiti ayrı. |
| S35 | #214–#265 | Pazar analizi ile Gigabyte tespiti ayrı. |
| S37 | #244–#265 | Uyum programı ile Gigabyte tespiti ayrı. |
| S44 | #183–#293 | Duruşma önizlemesi ile izleme/uyum önlemi haberi ayrı. |
| S63 | #293–#323 | Uyum önlemi ile ifade takvimi ayrı. |
| S67 | #154–#327 | İlan raporu ile ihracat kısıtı ayrı. |
| S68 | #156–#327 | Kaçakçılık raporu ile ihracat kısıtı ayrı. |
| S70 | #199–#327 | Kongre soruşturması (29 Kas) ile kısıt kararı (27 Kas) ayrı. |
| S71 | #295–#338 | İsrail altyapı planı ile yeni model ailesi lansmanı ayrı. |
| S72 | #317–#342 | Farklı ortaklarla iki ayrı iş birliği. |
| S74 | #325–#343 | Farklı şirketlerin farklı ürün/program duyuruları. |
| S75 | #184–#345 | Piyasa yorumu ile ilgisiz eğlence haberi. |
| S76 | #231–#345 | Piyasa yorumu ile ilgisiz eğlence haberi. |
| S77 | #295–#356 | İsrail planı ile bir ortağın sunucu lansmanı ayrı. |
| S81 | #293–#391 | Uyum önlemi ile siyasi destek açıklaması ayrı. |
| S82 | #323–#391 | İfade takvimi ile siyasi destek açıklaması ayrı. |
| S83 | #317–#412 | Farklı ortaklarla iki ayrı iş birliği. |
| S84 | #342–#412 | Farklı ortaklarla iki ayrı iş birliği. |
| S85 | #293–#413 | Uyum önlemi ile DOJ celbi ayrı. |
| S86 | #323–#413 | İfade takvimi ile DOJ celbi ayrı. |
| S87 | #391–#413 | Siyasi destek açıklaması ile DOJ celbi ayrı. |
| S92 | #293–#433 | Uyum önlemi ile bakanın ifadeden çekilmesi ayrı. |
| S93 | #323–#433 | CEO'nun ifade takvimi ile bakanın çekilmesi ayrı gelişmeler. |
| S94 | #391–#433 | Siyasi destek ile bakanın çekilmesi ayrı. |
| S95 | #413–#433 | DOJ celbi ile bakanın çekilmesi ayrı. |
| S103 | #295–#441 | İsrail planı ile açık kaynak AI rekabet analizi ayrı. |
| S104 | #338–#441 | Model lansmanı ile rekabet analizi ayrı. |
| S105 | #356–#441 | Ortak sunucu lansmanı ile rekabet analizi ayrı. |
| S106 | #293–#463 | Uyum önlemi ile bakanın ifadeye dönmesi ayrı. |
| S107 | #323–#463 | CEO ifade takvimi ile bakanın ifade kararı ayrı. |
| S108 | #391–#463 | Siyasi destek ile bakanın ifade kararı ayrı. |
| S109 | #413–#463 | DOJ celbi ile bakanın ifade kararı ayrı. |
| S111 | #433–#463 | Çekilme ile celp tehdidi sonrası geri dönüş ardışık ama ayrı gelişmeler. |
| S113 | #391–#466 | Genel piyasa bülteni ile tekil gelişme ayrı. |
| S114 | #413–#466 | Genel piyasa bülteni ile DOJ celbi ayrı. |
| S116 | #433–#466 | Genel piyasa bülteni ile bakanın çekilmesi ayrı. |
| S118 | #463–#466 | Genel piyasa bülteni ile bakanın ifade kararı ayrı. |

## Bekleyenler (9) — kurula bırakıldı

| Öneri | Olaylar | Neden emin değilim |
|---|---|---|
| S9 | #130–#131 | Aynı gün (27 Kas), yeni ABD kısıtı ve Asya sevkiyat durdurma muhtemelen aynı karar; yalnız başlıktan doğrulanamadı. |
| S15 | #130–#168 | Aynı kısıt kararının sonucu olabilir; tarih bir gün farklı, kaynak düşük güvenilirlikte. |
| S16 | #131–#168 | İkisi de Asya'ya sunucu sevkiyatının durması; büyük olasılıkla aynı ama doğrulanmadı. |
| S65 | #130–#327 | Aynı gün iki "yeni ABD ihracat kısıtı" haberi; aynı karar olabilir. |
| S66 | #131–#327 | Kısıt kararı ile sevkiyat durdurma bağlantısı belirsiz. |
| S69 | #168–#327 | Aynı kısıt kararı olabilir; doğrulanmadı. |
| S36 | #225–#265 | Aynı sabah Gigabyte hakkında iki haber; aynı açıklamanın iki yönü olabilir. |
| S19 | #151–#183 | Görüş yazısı ile duruşma önizlemesi; aynı duruşma ama farklı türde içerik. |
| S61 | #183–#323 | Kongre sorgusu önizlemesi ile Senato Bankacılık ifade takvimi aynı duruşma olabilir. |

Ekranda olmayan iki bekleyen öneri: S64 ve S73 (#319 ile). Bunlara dokunulmadı.

## Gözlem (karar değil)

- #293 ve #295, birleştirilen #244 ve #273 duyurularının haberleri gibi görünüyor ama bu olaylarla aralarında öneri yok. Bu nedenle ayrı kaldılar. Bunları bağlamak yeni bir gruplama işi gerektirir ve bu görevin kapsamı dışında.
