# M10.50 — `#/review` öğelerinin etiketlenmesi (Review Analyst)

> Etiketler **agent etiketidir**, kurul etiketi değil. `human_labels` tablosuna kurul kararıyla ("human_labels'a yazsın", 2026-12-15) yazıldı ve her notu `[Review Analyst]` ile başlıyor. Kurul bir etiketi `#/review` ekranından değiştirebilir; ekran aynı öğe için tek kayıt tutar.

- Tarih: 2026-12-15. Görev: HABA-89.
- **Yedek** (ilk yazımdan önce, sqlite `backup()`, `integrity_check` = ok, o anda `human_labels` = 0 satır): `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1050_labels_20261215_155115.db`
- Yazım yolu: yalnız `POST /api/review/labels` (öğenin `/items`'tan gelen tam metniyle). SQL yazımı yok. Başka tabloya dokunulmadı.
- **Yazılan etiket: 142 / 142. Atlanan: 0** (başlangıçta hiçbir öğe etiketli değildi; betik yazmadan önce her öğe için `label` boş mu diye yeniden kontrol etti).
- Doğrulama: yazımdan sonra `/items` içinde 142 öğe etiketli, 142 not `[Review Analyst]` ile başlıyor.
- **M10.50b (kurul kararı, 2026-12-15: "supported sayılsın"):** yalnız bölge adı İngilizce kalmış 4 öğe (A6-izleme#0, A7-izleme#0, A7-koruma#2, A7-koruma#4) `bad_language` → `supported` olarak API ile yeniden yazıldı. Not: "Kurul kararı: İngilizce bölge adı tek başına bad_language sayılmaz." Başka etiket değişmedi. Yeniden yazımdan önceki yedek (`backup()`, `integrity_check` = ok): `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1050b_relabel_20261215_160039.db`.

## `/api/review/summary` (M10.50b sonrası, güncel)

| Katman | supported | unsupported | bad_language | undecided | toplam |
|---|---|---|---|---|---|
| interpretation (yorum) | 13 | 9 | 3 | 3 | 28 |
| watch_item (izleme) | 41 | 4 | 3 | 6 | 54 |
| prediction (tahmin) | 3 | 4 | 1 | 0 | 8 |
| guard_removed (koruma çıkardı) | 11 | 19 | 12 | 10 | 52 |
| **toplam** | **68** | **36** | **19** | **19** | **142** |

İlk yazımdaki dağılım (kurul kararından önce): 64 / 36 / 23 / 19.

- Korumanın çıkardığı 52 öğeden **11**'i destekli: koruma bu öğelerde **fazla katı** davranmış (yanlış pozitif, ~%21).
- Korumadan geçen 90 öğeden **24**'ü desteksiz (17) ya da bozuk dilli (7). Bunlar korumanın **kaçırdıkları** (~%27).

## Neye dayanarak karar verildi

- Kaynağın saklanan başlığı ve kısa özeti her öğede okundu. Karar başlık ve özetle verilemediğinde öğenin kendi kaynak URL'si açıldı. Her kaynak için en fazla bir sayfa açıldı; arama yapılmadı, paywall veya erişim engeli aşılmadı. Makale metni saklanmadı.
- **Makale okunarak karar verilen öğe: 113** (16 analiz). **Yalnız başlık/özetle karar verilen: 29** (4 analiz). Bu 4 analizde makale okunamadı:
  - A1 (The Economic Times) ve A19, A20 (Times Now): site otomatik okumayı reddetti.
  - A9 (Bangkok Post): S2 bir lisans/ödeme kapısına (`tollbit`) yönlendirdi. Yönlendirme izlenmedi. S3–S5 aynı ajans haberinin kopyaları olduğu için ayrıca açılmadı.
- Okunan sayfalar: storm.mg (A4–A7 S1), NVIDIA Newsroom (A8 S2), SEC 8-K ana belgesi (A10; ekler okunmadı), federalreserve.gov FOMC bildirisi (A11), NBC News (A22). Ayrıca dokuz finnhub bağlantısı yönlendirdiği makalelerde okundu (A7 S3 ve A12–A18, A21): Yahoo Finance, TIKR, IBTimes/Reuters, Motley Fool ve Business Wire.
- Bir makale okunduysa o analizdeki öğelerin notunda "makale okundu" yazar; öğe yalnız başlıkla da kararlaştırılabilecek olsa bile.

## Etiket kuralı (uygulanan)

- `supported`: kaynak ifadeyi söylüyor ya da doğrudan ima ediyor. Çekinceli, tek adımlı bir sonuç kabul edildi. Kaynakta olmayan bir sonuç (yeni davranış, yeni neden, yeni sayı) kabul edilmedi.
- `unsupported`: kaynak bunu söylemiyor, farklı söylüyor ya da ifade olgu, sayı veya neden ekliyor. Bu karar okunan kaynağa göre verildi.
- `bad_language`: kırık Türkçe, yüklemsiz cümle, çift çekince ('-ebilir olası', 'olası olarak') veya anlamı bozan çevrilmemiş İngilizce. Kurul kararıyla (M10.50b) içerik destekliyse İngilizce bölge adı tek başına `bad_language` sayılmaz.
- `undecided`: metin kesik, ifade çok genel ya da okunabilen kaynak karar için yetmiyor.
- İzleme maddeleri: konusu olay ya da olayın açık bir sonucuysa ve kaynakta olmayan bir olguyu varsaymıyorsa `supported`. Belirsizse `undecided`. Kaynakta olmayan bir olguyu (iş birliği, yeni düzenleme, üretim) varsayıyorsa `unsupported`.

## CEO ön etiketleriyle uyuşma (`m1048_review_prelabels.md`)

**120 / 142 uyuştu (%85). 22 öğede fark var.** İlk yazımda 124/142 idi; kurul kararıyla değişen 4 öğe CEO'nun `bozuk dil` önerisinden ayrıldı. Diğer 18 farkın 15'i makale okununca ortaya çıktı. CEO ön etiketleri yalnız başlık/özete dayanıyordu.

| Öğe | CEO | Review Analyst | Neden |
|---|---|---|---|
| A1-yorum#0 | desteklenmiyor | undecided | Başlık bu sonucu söylemiyor, ama makale okunamadı. Başlığın tek başına çürütmediği bir iddia için `undecided` kuralı uygulandı. |
| A4-koruma#0 | destekleniyor | unsupported | Makalede NVIDIA'nın yeni pazar stratejisi yok. Koruma doğru çıkarmış. |
| A4-koruma#1 | kararsız | unsupported | Kesik olsa da görünen kısım kaynakta olmayan bir amaç ekliyor (diğer bölgelerde pazar payı). |
| A7-izleme#1 | destekleniyor | unsupported | S3 makalesi NVIDIA–CoreWeave iş birliği anlatmıyor. |
| A8-izleme#0 | bozuk dil | supported | "hangi teknolojilerin etkilenmesi muhtemel" dilbilgisi olarak kabul edilebilir (ad cümlesi). |
| A9-izleme#0 | kararsız | bad_language | Özne karışık (değerlendiren Kongre mi NVIDIA mı); dil, desteği yargılamayı engelliyor. |
| A9-koruma#5 | destekleniyor | undecided | Öncül destekli ve korumanın 'Kongresi' gerekçesi yanlış. Ama 'hukuki risk artar' başlıklarda yok, metin kesik, makale okunamadı. |
| A13-yorum#0 | kararsız | unsupported | Makale yeni teknoloji yatırımından söz etmiyor. |
| A13-koruma#0 | kararsız | unsupported | "binlerce" kaynaktaki "1.000'in üzerinde"yi abartıyor. Makaleye göre satışın çoğu Blackwell'in yerini alıyor. |
| A17-izleme#1 | kararsız | unsupported | Kredi GPU satın alımı için; "çip üretimi" yok. |
| A17-izleme#2 | destekleniyor | undecided | Makale Endonezyalı bir firmayı anlatıyor; ABD teknoloji sektörüne güven konusu yok. |
| A18-tahmin#0 | desteklenmiyor | supported | Makale düzenleyici bulguları ve yönetim kurulu soruşturmasını ana risk olarak anıyor, yani hukuki risk mekanizması destekli. |
| A18-koruma#1 | desteklenmiyor | supported | Makale Çin ihracat soruşturmasını anıyor. Koruma yalnız başlığa baktığı için fazla katı. |
| A18-koruma#2 | desteklenmiyor | supported | Aynı neden. |
| A20-koruma#1 | destekleniyor | undecided | Pazar payı etkisi başlıkta yok; makale okunamadı. |
| A21-izleme#1 | kararsız | unsupported | Makalede yeni düzenleme yok (yalnız SEC incelemesi ve geç bildirim kuralı). |
| A22-yorum#1 | kararsız | supported | Makale faiz artışı sonrası riskli varlıklarda sert satış bildiriyor. |
| A22-koruma#2 | kararsız | unsupported | Makale: faiz artışı enflasyonu kontrol altına almak için yapıldı; "büyümeyi yavaşlatmaya karar verdi" yok. |
| A6-izleme#0, A7-izleme#0, A7-koruma#2, A7-koruma#4 | bozuk dil | supported | Kurul kararı (M10.50b): içerik destekli; İngilizce bölge adı tek başına bad_language sayılmaz. |

## Gözlenen kalıplar (yalnız öneri; görev açılmadı)

1. **Birincil kaynakla çelişen tahmin, korumadan geçmiş (en ciddi bulgu).** A11 tahmini "Fed faizi sabit tuttu" diyor. Fed'in 16 Eylül 2026 bildirisi ise hedef aralığı 1/4 puan **artırdı** (3-3/4–4 %). Kaynakta yalnız başlık saklandığı için korumanın bunu yakalaması mümkün değildi. A8 (kısıtlar "azaltılacak" denmiş, kaynak genişletildiğini söylüyor), A12 (maliyet ↔ değer karışıklığı) ve A14 (imzalı anlaşma "bekleniyor" denmiş, alıcı/satıcı karışık) tahminleri de desteksiz. 8 tahminin 4'ü desteksiz, 1'i bozuk dilli.
2. **Yalnız başlığa bakan korumalar.** Kavram ve özel isim korumaları yalnız başlıkta ve kısa özette arama yapıyor. A18'de 'Çin', A21'de 'SEC' makalede geçiyor ama başlıkta yok; bu yüzden üç ifade gereksiz yere çıkarıldı ya da yanlış gerekçeyle çıkarıldı. İzin verilen daha uzun özet saklamak ya da bu öğeleri "başlıkta yok" diye ayrı işaretlemek düşünülebilir.
3. **Yanlış gerekçeyle yapılan çıkarmalar.** Bazı öğelerde çıkarma kararı doğru ama gerekçe yanlış. `aklama` deseni 'duraklama/yasaklama' sözcüklerinde eşleşiyor (A17-g1, A20-g1, A20-g3; M10.48'de de bulundu). 'Kongresi' (A9-g5) ve 'Reserve' (A22-g2) kaynaktaki 'US Congress' ve 'Fed' ile eşleşmiyor. 'SEC' (A21-g1) aslında makalede var.
4. **Fazla katı niyet ve alıntı korumaları.** Destekli 11 çıkarmanın 3'ü niyet/amaç korumasından (A8-g0, A15-g0, A18-g0), 2'si alıntı uyuşmazlığından (A7-g0, A11-g0), 1'i kalıp mekanizma denetiminden (A16-g0), 1'i 'performans' kavramından (A22-g1) 2'si başlıkta 'Çin' olmamasından (A18-g1/g2) ve 2'si İngilizce bölge adı/alıntı denetiminden (A7-g2, A7-g4; kurul kararıyla destekli) geliyor.
5. **Yinelenen yanlış okumalar.** İhracat kısıtı "ABD pazarı" etkisi gibi yorumlanıyor (A4, A5: 7 öğe). İlişki yönü ters çevriliyor: davacı/davalı (A14), alıcı/satıcı (A16), bağımlı taraf (A20). Zaman da karışıyor: "sevk ediyor" yerine "üretecek" (A13).
6. **Dil.** Kalıplar 'olası olarak', '-ebilir olası', 'azalabilir olabilir', yüklemsiz 'nasıl etkilenmesi' ve İngilizce bölge adları ('Southeast Asian', 'Brazil'). Korumalar bunların çoğunu yakalıyor. Korumadan geçen 7 bozuk dilli öğenin 3'ü izleme maddesi ('nasıl etkilenmesi', özne karışıklığı); izleme maddelerinde dil denetimi zayıf görünüyor.
7. **Okunamayan kaynaklar.** Economic Times, Times Now ve Bangkok Post otomatik okumayı engelliyor. 29 öğe bu yüzden yalnız başlıkla değerlendirildi; 7 `undecided` bu gruptan.

## Tanım sorusu — KARARLANDI (M10.50b)

**Soru:** İçeriği kaynakla birebir uyumlu, yalnız bölge adı İngilizce kalmış öğeler nasıl etiketlenmeli? Bunlar 4 öğe: A6-izleme#0, A7-izleme#0, A7-koruma#2, A7-koruma#4. Ben bunları `bad_language` etiketledim. Bu, uygulamanın dil kuralıyla ve CEO ön etiketleriyle tutarlı.

Ama talimattaki tanım "dil, desteği yargılamayı engelliyorsa" diyor ve bu öğelerde anlam açık. Seçenekler:

- **(a) `bad_language` kalsın:** yayımlanabilir Türkçe ölçülür. Destek oranı biraz düşük görünür.
- **(b) `supported` olsun:** yalnız kaynak desteği ölçülür. Dil sorunu notta kalır.

**Kurul kararı (2026-12-15): "supported sayılsın"** → seçenek (b) uygulandı; 4 öğe `supported` olarak yeniden yazıldı.

## Öğe öğe etiketler

Biçim: `A<analiz>-<katman>#<dizin>` · **etiket** · gerekçe (notun kısaltılmış hâli). Tam notlar `human_labels.note` alanında.


### A1 · olay #51 · US probed Megaspeed over export control violations in 2024, sought Nvidia sales records

- `A1-yorum#0` · **undecided** · Başlık yalnız ABD'nin Nvidia satış kayıtlarını istediğini söylüyor; NVIDIA'nın kendi ihracat politikasını daha sık izleyeceği başlıkta yok, makale okunamadığı için karar verilemedi.
- `A1-izleme#0` · **supported** · Başlıktaki Megaspeed soruşturmasının sonucunu izlemek; doğrudan bağlı.
- `A1-izleme#1` · **supported** · Nvidia ve ihracat denetimi başlıkta var; yeni olgu eklemeyen izleme maddesi.
- `A1-izleme#2` · **supported** · Genel ama başlıktaki ihracat kısıtı konusuyla bağlı.
- `A1-koruma#0` · **undecided** · Metin kesik; öncül başlıkla uyumlu, sonucu görünmüyor.
- `A1-koruma#1` · **undecided** · Metin kesik; değerlendirilemez.

### A4 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- `A4-yorum#0` · **unsupported** · Kurallar Singapur, Malezya, Tayland, Endonezya ve Brezilya satışlarını kapsıyor; makalede ABD pazarındaki faaliyetin etkilendiği yok.
- `A4-izleme#0` · **supported** · Başlıktaki yeni ihracat kısıtlarının finansal etkisi; doğrudan bağlı.
- `A4-izleme#1` · **supported** · Başlıkta 'Regional Market Shifts' var; bölgesel etkiyi izlemek doğrudan bağlı.
- `A4-izleme#2` · **undecided** · Belirsiz izleme maddesi; makalede sektörde 'yeni strateji' yok.
- `A4-koruma#0` · **unsupported** · Makalede NVIDIA'nın yeni pazar stratejisi geliştirdiği/geliştirmesi gerektiği yok (yalnız ortaklara Çinli olmayan müşteri payı şartı var). Koruma bu öğede doğru.
- `A4-koruma#1` · **unsupported** · Metin kesik ama görünen kısım bile kaynakta olmayan bir amaç ekliyor (diğer bölgelerde pazar payını artırmak); makalede yok.

### A5 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- `A5-yorum#0` · **unsupported** · 'ABD pazarında' çerçevesi yanlış: kurallar Güneydoğu Asya ve Brezilya'ya satışları kapsıyor.
- `A5-izleme#0` · **unsupported** · Aynı yanlış okuma: ABD pazarındaki gelir değil, yurt dışı satış lisansı söz konusu.
- `A5-izleme#1` · **bad_language** · 'nasıl etkilenmesi' yüklemsiz; ayrıca 'ABD pazarı' yanlış çerçeve.
- `A5-izleme#2` · **undecided** · Pazar payı artırma adımları kaynakta yok; izleme maddesi olarak varsayıma dayalı.
- `A5-tahmin#0` · **supported** · Gerekçe makaleyle uyumlu: bazı ülkelere satış lisansa bağlandı; 'engelleyebilir' çekinceli. Yön modelin görüşü.
- `A5-koruma#0` · **unsupported** · 'ABD pazarında faaliyet' yanlış okuma; cümle de kırık.
- `A5-koruma#1` · **unsupported** · Sektörün ABD'de rekabet avantajını kaybetmesi kaynakta yok.

### A6 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- `A6-izleme#0` · **supported** · İçerik özetle destekli (Güneydoğu Asya ve Brezilya); bölge adları İngilizce. **Kurul kararı (M10.50b): `supported`** (İngilizce bölge adı tek başına bad_language sayılmaz; ilk etiket bad_language idi).
- `A6-izleme#1` · **supported** · Özet: yeni kurallar lisans gerektiriyor.
- `A6-izleme#2` · **supported** · Özet ve makale bölgesel operasyonların etkilendiğini söylüyor; maliyeti izlemek yeni olgu eklemiyor.
- `A6-tahmin#0` · **bad_language** · İngilizce bölge adı ve 'Brezilya ülkesindeki' bozuk; ayrıca kaynak veri merkezi işletmecilerine satışı söylüyor, NVIDIA'nın kendi veri merkezi operasyonlarını değil.
- `A6-koruma#0` · **bad_language** · 'etkileşebilir olası' bozuk Türkçe; anlam belirsiz.
- `A6-koruma#1` · **bad_language** · 'azalabilir olası' çift çekince + İngilizce adlar; içerik özetle uyumlu.
- `A6-koruma#2` · **bad_language** · 'artırabilir olası' bozuk; maliyet artışı kaynakta da yok.

### A7 · olay #130 · Nvidia, CoreWeave Face New U.S. Restrictions on China AI Chip Access

- `A7-izleme#0` · **supported** · İçerik S1 özetiyle uyumlu; 'Southeast Asian' İngilizce. **Kurul kararı (M10.50b): `supported`** (İngilizce bölge adı tek başına bad_language sayılmaz; ilk etiket bad_language idi).
- `A7-izleme#1` · **unsupported** · S3 makalesi CoreWeave'i kısıttan etkilenecek bulut sağlayıcısı olarak anıyor; NVIDIA–CoreWeave iş birliği anlatılmıyor.
- `A7-izleme#2` · **supported** · S3: Çin'e AI çip erişimine yeni ABD kısıtları; diğer şirketlerin etkilenmesi doğrudan konu.
- `A7-koruma#0` · **supported** · S3 başlığı ve makalesi Çin'e yönelik yeni kısıtları doğruluyor; çekinceli. Koruma fazla katı.
- `A7-koruma#1` · **bad_language** · 'olası olarak azalabilir' bozuk + İngilizce ad.
- `A7-koruma#2` · **supported** · İçerik S1 özetiyle destekli; 'Southeast Asian' İngilizce. **Kurul kararı (M10.50b): `supported`** (İngilizce bölge adı tek başına bad_language sayılmaz; ilk etiket bad_language idi).
- `A7-koruma#3` · **bad_language** · 'olası olarak' bozuk + İngilizce ad.
- `A7-koruma#4` · **supported** · İçerik S1 özetiyle uyumlu (kesik); İngilizce bölge adı. **Kurul kararı (M10.50b): `supported`** (İngilizce bölge adı tek başına bad_language sayılmaz; ilk etiket bad_language idi).

### A8 · olay #244 · NVIDIA Announces Expanded National Security and Export Controls Compliance Programs

- `A8-yorum#0` · **unsupported** · NVIDIA Newsroom: tek dış şart ABD dışı 'neocloud' sağlayıcılarına; ABD'de faaliyet gösteren şirketlerin ihracat süreçlerinin etkileneceği yok.
- `A8-yorum#1` · **supported** · S3 özeti ve Newsroom: amaç satış ve dağıtım üzerinde gözetimi güçlendirmek.
- `A8-yorum#2` · **supported** · Koşullu ve çekinceli; Newsroom amaç olarak kaçakçılık ve sapmayla mücadeleyi söylüyor.
- `A8-izleme#0` · **supported** · Dilbilgisi kabul edilebilir ('etkilenmesi muhtemel'); program kapsamını izlemek doğrudan bağlı.
- `A8-izleme#1` · **supported** · Doğrudan bağlı.
- `A8-tahmin#0` · **unsupported** · Kaynak programların GENİŞLETİLDİĞİNİ söylüyor; 'kısıtların azaltılmasıyla gelir artar' kaynakla çelişiyor.
- `A8-koruma#0` · **supported** · S3 özeti amacı açıkça söylüyor (gözetimi güçlendirmek). Niyet koruması fazla katı.
- `A8-koruma#1` · **bad_language** · 'nasıl etkilenmesi olası' yüklemsiz; koruma doğru.

### A9 · olay #151 · Lutnick and Huang are testifying about Trump’s Nvidia scandal. Here’s what Congress needs to ask

- `A9-izleme#0` · **bad_language** · 'NVIDIA'nın ... değerlendirmesi' öznesi karışık (değerlendiren Kongre mi NVIDIA mı belli değil); dil desteği yargılamayı engelliyor.
- `A9-izleme#1` · **supported** · Genel izleme maddesi; yeni olgu yok.
- `A9-koruma#0` · **undecided** · Metin kesik; öncül (Kongre ifadesi) S7 özetiyle uyumlu, sonuç görünmüyor.
- `A9-koruma#1` · **bad_language** · 'azalabilir olabilir' bozuk; satış düşüşü kaynakta da yok.
- `A9-koruma#2` · **undecided** · Metin kesik ve yapı bozuk ('artırmak ve'); değerlendirilemez.
- `A9-koruma#3` · **undecided** · Kaynaklar 'scrutiny/grilling/scandal' diyor; resmî 'soruşturma' ve yasal sorumluluk makale okunamadığı için doğrulanamadı.
- `A9-koruma#4` · **undecided** · 'Soruşturma' kaynak başlıklarında yok (scrutiny, grilling); makale okunamadı, resmî bir soruşturma olup olmadığı belirlenemedi.
- `A9-koruma#5` · **undecided** · Öncül destekli (S7: Senato komitesinde ifade; başlıklar 'US Congress'). Korumanın 'Kongresi' gerekçesi yanlış pozitif. Ama 'hukuki risk artar' başlıklarda yok ve metin kesik.

### A10 · olay #8 · NVIDIA Corp.: 8-K — Finansal sonuçlar

- `A10-yorum#0` · **undecided** · 8-K yalnız sonuç bülteni ve CFO yorumunu ek olarak sunuyor; ifade boş/genel, rekabet konumu için içerik yok.
- `A10-yorum#1` · **bad_language** · Özne-yüklem uyuşmuyor ('hisse sahipleri ... değişiklik olabilir').
- `A10-yorum#2` · **unsupported** · 8-K ana belgesinde sektör yatırımlarının yönüne dair hiçbir şey yok.
- `A10-izleme#0` · **supported** · Doğrudan bağlı.
- `A10-izleme#1` · **supported** · Genel ama makul izleme maddesi.
- `A10-izleme#2` · **supported** · Genel ama makul izleme maddesi.
- `A10-koruma#0` · **unsupported** · 'Beklentilerin üzerinde' 8-K ana belgesinde yok (yalnız bülteni ek olarak sunuyor); koruma doğru.

### A11 · olay #18 · Federal Reserve issues FOMC statement

- `A11-yorum#0` · **supported** · Fed bildirisi bir faiz kararı (hedef aralık 25 baz puan artırıldı); çekinceli.
- `A11-yorum#1` · **bad_language** · Özne-yüklem uyuşmuyor ('ABD ekonomisi, ... değişiklik olabilir').
- `A11-izleme#0` · **supported** · Doğrudan bağlı.
- `A11-izleme#1` · **supported** · Doğrudan bağlı.
- `A11-izleme#2` · **supported** · Genel ama ABD para politikası kararıyla doğrudan bağlı.
- `A11-tahmin#0` · **unsupported** · Birincil kaynakla çelişiyor: Fed faizi sabit TUTMADI, hedef aralığı 1/4 puan artırdı (3-3/4–4). Koruma bunu kaçırdı.
- `A11-koruma#0` · **supported** · Çekinceli genel mekanizma; korunan yorum #0 ile aynı içerik. Koruma fazla katı.

### A12 · olay #608 · A US government stake in Nvidia would cost more than $300 billion: Chart of the Day

- `A12-izleme#0` · **supported** · Makale: hükümetin NVIDIA'da pay alması fikri (şimdilik varsayımsal).
- `A12-izleme#1` · **supported** · Makul; makale Intel'deki pay ile kıyaslıyor.
- `A12-izleme#2` · **undecided** · 'Diğer yatırımlar' belirsiz; makalede karşılığı yok.
- `A12-tahmin#0` · **unsupported** · 300 milyar $ payın MALİYETİ (makalenin hesabı); 'şirketin değerini etkiler' yanlış okuma; hukuki risk makalede yok.
- `A12-koruma#0` · **bad_language** · 'olası olarak' bozuk; koruma doğru.
- `A12-koruma#1` · **bad_language** · 'olası olarak' bozuk; koruma doğru.
- `A12-koruma#2` · **bad_language** · 'olası olarak' bozuk; koruma doğru.

### A13 · olay #640 · Nvidia Says It’s Shipping “Over 1,000 Vera Rubin Racks” a Month. At Bernstein’s Price, That’s $90 Billion a Year

- `A13-yorum#0` · **unsupported** · Makale gelir ve marjı anlatıyor, yeni teknoloji yatırımından söz etmiyor.
- `A13-izleme#0` · **bad_language** · 'nasıl etkilenmesi' yüklemsiz; 'ABD pazarı' da kaynakta yok.
- `A13-izleme#1` · **supported** · Makale brüt marj beklentisinin düştüğünü söylüyor; maliyet yansımasını izlemek doğrudan bağlı.
- `A13-izleme#2` · **supported** · Genel ama makul izleme maddesi.
- `A13-koruma#0` · **unsupported** · Kaynak '1.000'in üzerinde' diyor, 'binlerce' değil; makale bu satışın çoğunun Blackwell'in yerini aldığını belirtiyor.
- `A13-koruma#1` · **unsupported** · Sektörün rekabet avantajı kaynakta yok.
- `A13-koruma#2` · **unsupported** · Makale şu an sevk edildiğini söylüyor ('üreteceğini açıkladı' değil); 'binlerce' yanlış; maliyet artışı yok.

### A14 · olay #594 · Vineland Residents Sued Over “62 Gas Generators.” Nebius Has a $17.4 Billion Microsoft Deal Riding on the Site

- `A14-yorum#0` · **unsupported** · Ters okuma: Vineland sakinleri Microsoft, Nebius ve DataOne'a dava AÇTI; dava yerel halka karşı değil.
- `A14-yorum#1` · **supported** · Makale: anlaşmanın takvimi zaten kayıyor ve dava sahayla ilgili.
- `A14-yorum#2` · **supported** · Aynı dayanak; çekinceli.
- `A14-izleme#0` · **supported** · Doğrudan bağlı.
- `A14-izleme#1` · **supported** · Doğrudan bağlı.
- `A14-izleme#2` · **supported** · Doğrudan bağlı.
- `A14-tahmin#0` · **unsupported** · Anlaşma Eylül 2025'te imzalanmış, 'gerçekleşmesi bekleniyor' değil; Microsoft alıcı taraf ve davalı; makale gecikme riskini anlatıyor.

### A15 · olay #417 · Amazon.com, Inc. Announces Pricing of $13 Billion 0.75% Convertible Senior Notes

- `A15-yorum#0` · **supported** · 13 milyar $ yeni borç; çekinceli ve doğrudan.
- `A15-yorum#1` · **unsupported** · Bülten e-ticaret/bulutu yalnız genel risk faktörü olarak anıyor; sektör etkisi için dayanak yok.
- `A15-izleme#0` · **supported** · Yorum #0 ile uyumlu.
- `A15-izleme#1` · **undecided** · Belirsiz/genel izleme maddesi.
- `A15-izleme#2` · **supported** · Makul.
- `A15-tahmin#0` · **supported** · Olgu (13 milyar $ tahvil) bültende var; düşük (%0,75) faizli dönüştürülebilir tahvil olduğu belirtilmemiş, yön modelin görüşü.
- `A15-koruma#0` · **supported** · Bülten: gelir genel kurumsal amaçlar için; 'finansal stratejinin parçası' çekinceli ve doğru. Niyet koruması fazla katı.

### A16 · olay #358 · Megaspeed Made $13 Billion Worth of Deals With Nvidia for AI-Related Hardware: Report

- `A16-yorum#0` · **supported** · Megaspeed alıcı; 13,3 milyar $ sözleşme NVIDIA satışı demek; çekinceli.
- `A16-yorum#1` · **unsupported** · Megaspeed alıcı taraf; makale aracı olmuş olabileceğini söylüyor ama satışlarının artacağı kaynakta yok.
- `A16-yorum#2` · **bad_language** · 'AI donanımı alımında NVIDIA'nın pozisyonu' anlamsız (NVIDIA satıcı).
- `A16-izleme#0` · **supported** · Doğrudan bağlı.
- `A16-izleme#1` · **supported** · Doğrudan bağlı.
- `A16-izleme#2` · **supported** · Genel ama makul.
- `A16-koruma#0` · **supported** · Olgu makaleyle uyumlu (Reuters'ın şirket içi belgelere dayanan haberi, ~13,3 milyar $); metin bunu kesin olgu gibi sunuyor. Koruma desteksizlik için değil kalıp mekanizma için çıkardı.

### A17 · olay #476 · AI Chip Loan Worth $3.1 Billion Stalls Despite Nvidia Backstop

- `A17-yorum#0` · **supported** · Makale: NVIDIA güvenceli kredi durdu; güven etkisi çekinceli.
- `A17-izleme#0` · **supported** · Makale 'program' değil güvence sözleşmesi diyor; izleme maddesi olarak doğrudan bağlı.
- `A17-izleme#1` · **unsupported** · Kredi Zankore'nin NVIDIA GPU satın alması için; 'çip üretimi' makalede yok.
- `A17-izleme#2` · **undecided** · Genel; makale Endonezyalı bir altyapı firmasını anlatıyor, ABD teknoloji sektörüne güven konusu yok.
- `A17-koruma#0` · **undecided** · Kredi zaten durmuş (koşullu 'durma riski taşıyorsa' yanlış çerçeve); 'şirket' belirsiz; NVIDIA'nın güvencesi kesinleşmemiş.
- `A17-koruma#1` · **unsupported** · 'Üretim' makalede yok. Not: koruma gerekçesi 'kara para' ama metinde yok ('duraklama' alt dizesi).
- `A17-koruma#2` · **unsupported** · 'Hukuki risk azalır' makalede yok ve yönle çelişiyor; koruma doğru.

### A18 · olay #682 · Nvidia stock target cut at Citi on stricter U.S. export control

- `A18-yorum#0` · **supported** · Başlık ve makale: sıkılaşan ihracat kontrolü nedeniyle hedef fiyat 240'tan 190 $'a indi.
- `A18-izleme#0` · **supported** · Doğrudan bağlı.
- `A18-tahmin#0` · **supported** · Makale: Citi düzenleyici bulguları ana risk sayıyor; yönetim kurulu soruşturması anılıyor. Hukuki risk mekanizması destekli.
- `A18-koruma#0` · **supported** · Makale: Citi hedefi 190 $'a indirdi. Niyet koruması fazla katı.
- `A18-koruma#1` · **supported** · Makale Çin ihracat soruşturmasını ve Çinli şirketlerin yurt dışı veri merkezlerinden erişimini anıyor; çekinceli. Koruma başlığa bakıp fazla katı.
- `A18-koruma#2` · **supported** · Makale Çin ihracat soruşturmasını gerekçeler arasında sayıyor; doğrudan bağlı.
- `A18-koruma#3` · **unsupported** · Makalede NVIDIA'nın Çin pazarında yeni stratejisi yok.

### A19 · olay #668 · 'No Evidence': US Attorney General Defends Nvidia CEO Jensen Huang Amid China Chip Probe

- `A19-yorum#0` · **undecided** · 'Statüsü' belirsiz; başlık başsavcının 'kanıt yok' savunmasını anlatıyor; makale okunamadı.
- `A19-izleme#0` · **supported** · Genel; çip soruşturmasıyla bağlı.
- `A19-izleme#1` · **supported** · Genel izleme maddesi.
- `A19-koruma#0` · **unsupported** · Başlık 'probe' (soruşturma) diyor, 'dava' değil; koruma doğru.
- `A19-koruma#1` · **unsupported** · Aynı 'dava' kayması.
- `A19-koruma#2` · **unsupported** · Aynı 'dava' kayması.
- `A19-koruma#3` · **undecided** · 'Kanıt yok' savunması suçsuzluk savunusuna yakın, ama 'Çin'de işlem yapan CEO' başlıkla uyuşmuyor (Çin çip soruşturması); makale okunamadı.

### A20 · olay #617 · US-Blacklisted Chinese AI Firm Used Computing Firm Reliant On Nvidia Chips For Model Training: Report

- `A20-yorum#0` · **unsupported** · NVIDIA'nın ABD'deki teknolojik etkisinin bu şirketlere bağlı olduğu başlıkta yok; anlamsız çıkarım.
- `A20-izleme#0` · **undecided** · Belirsiz izleme maddesi.
- `A20-izleme#1` · **supported** · Başlıkta ABD kara listesindeki firma var; ilişkileri izlemek doğrudan bağlı.
- `A20-izleme#2` · **supported** · Genel izleme maddesi.
- `A20-koruma#0` · **unsupported** · Başlıkta dayanak yok.
- `A20-koruma#1` · **undecided** · Kara liste başlıkta var, ama NVIDIA'nın pazar payına etkisi başlıkta yok; makale okunamadı.
- `A20-koruma#2` · **unsupported** · NVIDIA'nın bu firmalarla 'iş birliği' başlıkta yok.
- `A20-koruma#3` · **unsupported** · İlk cümle başlıkla uyumlu; ikinci cümle ilişkiyi tersine çeviriyor (firma NVIDIA'ya bağımlı, tersi değil).

### A21 · olay #577 · Nvidia Is Reportedly Set To Miss Today's Deadline for a Key Financial Filing. Here's What That Means After Jensen Huang's Congressional Grilling

- `A21-yorum#0` · **supported** · Makale: 10-Q son tarihinin kaçırılması bekleniyor; uyum/şeffaflık etkisi çekinceli.
- `A21-yorum#1` · **supported** · Makale SEC'in NVIDIA'nın defterlerini incelediğini (doğrulanmamış haber) yazıyor; çekinceli.
- `A21-izleme#0` · **supported** · Doğrudan bağlı.
- `A21-izleme#1` · **unsupported** · Makalede yeni düzenleme yok (yalnız geç bildirim kuralı 12b-25 ve SEC incelemesi).
- `A21-izleme#2` · **supported** · Makul.
- `A21-koruma#0` · **bad_language** · Öznesiz cümle ve 'bildirimlerin geçmesi' (gecikmesi olmalı); anlam bulanık.
- `A21-koruma#1` · **unsupported** · SEC ve hukuki risk makalede var (koruma gerekçesi yanlış), ama nedensellik ters: gecikme, Huang soruşturmasıyla ilgili risk açıklaması kararına bağlı; ayrıca başlık 'Reportedly' diyor, 'Nvidia bildiriyor' değil.

### A22 · olay #1021 · Stocks, Nvidia fall after Fed raises interest rates

- `A22-yorum#0` · **supported** · Başlık: Fed faiz artırdı, hisseler ve Nvidia düştü.
- `A22-yorum#1` · **supported** · Makale faiz artışı sonrası Nasdaq ve yarı iletken endeksinde sert satış bildiriyor; çekinceli genel mekanizma.
- `A22-izleme#0` · **supported** · Doğrudan bağlı.
- `A22-izleme#1` · **supported** · Makale: yarı iletken endeksi %4,6 düştü.
- `A22-koruma#0` · **bad_language** · 'olası olarak' bozuk; koruma doğru.
- `A22-koruma#1` · **supported** · İzleme benzeri, makaleyle uyumlu. 'Performans' kavram koruması fazla katı.
- `A22-koruma#2` · **unsupported** · Makale Fed'in enflasyonu kontrol altına almak için artırdığını söylüyor; 'büyümeyi yavaşlatmaya karar verdi' yok. Koruma ('Reserve') gerekçesi yanlış pozitif (Fed = Federal Reserve).
