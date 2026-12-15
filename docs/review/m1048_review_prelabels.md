# M10.48 — AI değerlendirmesi ön incelemesi (AGENT ÖN ETİKETLERİ, İNSAN ETİKETİ DEĞİL)

> Bu dosya CEO agent'ının **önerisidir**. `human_labels` tablosuna hiçbir şey yazılmadı. Ölçümün anlamı korunsun diye nihai etiketleri kurul `#/review` ekranından kendisi verir. Öneriler yalnız analizde saklanan kaynak **başlıklarına** (ve birkaç kaynakta kısa özete) dayanır; tam haber metni okunmadı.

- Veri: `GET /api/review/items` (salt okunur), 2026-12-15. **142 öğe**, 20 analiz, tümü `qwen3:8b`; etiketli öğe: 0. (Görevdeki ~64 sayısı eskimiş.)
- 20 analizin yalnız 4 tanesinde en az bir kaynak özeti var; geri kalanlarda tek dayanak başlık.

## Etiket kuralı (öneriler bu kurala göre)

- **destekleniyor**: ifadedeki her olgu kaynak başlığında/özetinde var; çıkarım tek adımlı ve çekinceli.
- **desteklenmiyor**: kaynakta olmayan olgu ekliyor, kaynakla çelişiyor ya da yanlış okuyor.
- **bozuk dil**: Türkçe anlamı bozacak kadar kırık ya da İngilizce yer adı içeriyor (içerik doğru olsa bile).
- **kararsız**: boş/genel ifade, kesik metin ya da yargı tam habere bağlı.
- İzleme maddeleri iddia değil soru olduğu için konuyla bağlıysa ve yeni olgu eklemiyorsa 'destekleniyor' sayıldı.
- `koruma çıkardı` katmanında 'destekleniyor', korumanın **fazla katı** davrandığını (yanlış pozitif) gösterir.

## Özet

| Etiket | Sayı |
|---|---|
| destekleniyor | 64 |
| desteklenmiyor | 32 |
| bozuk dil | 23 |
| kararsız | 23 |
| **toplam** | **142** |

| Katman | destekleniyor | desteklenmiyor | bozuk dil | kararsız |
|---|---|---|---|---|
| yorum | 12 | 9 | 3 | 4 |
| izleme | 40 | 1 | 5 | 8 |
| tahmin | 2 | 5 | 1 | 0 |
| koruma çıkardı | 10 | 17 | 14 | 11 |

- Korumanın çıkardığı 52 öğeden **10** tanesi önerime göre aslında destekli (olası yanlış pozitif, ~%19).
- Korumadan geçen 90 öğeden **24** tanesi desteksiz ya da bozuk dilli (korumanın kaçırdıkları, ~%27).
- Belirsiz olarak işaretlenen öneri: **52** (aşağıda ⚠). Bunlara özellikle bakılmalı.

### Sık görülen hata türleri

| Tür | Sayı |
|---|---|
| dil | 18 |
| yanlış okuma | 12 |
| desteksiz çıkarım | 10 |
| boş/genel | 10 |
| kesik metin | 6 |
| dil (İngilizce ad) | 5 |
| kaynakla çelişki | 3 |
| model bilgisi | 3 |
| kavram kayması | 3 |
| koruma: özel isim çevirisi | 2 |
| uydurma olgu | 2 |
| koruma: alt dize eşleşmesi | 2 |
| kavram eşlemesi | 1 |
| abartma | 1 |
| yanlış mekanizma | 1 |

### Öne çıkan bulgular

1. **Koruma hatası (kod):** `backend/app/analysis/concepts.py:36` Türkçe deseni `aklama`, 'dur**aklama**' ve 'yas**aklama**' kelimelerinde de eşleşiyor. A17-g1, A20-g1 ve A20-g3 'kara para' gerekçesiyle çıkarılmış ama metinde kara para yok. Bu dosyada düzeltilmedi (görev kapsamı dışı); kurul onaylarsa küçük bir düzeltme dilimi olabilir.
2. **Özel isim koruması çeviriyi tanımıyor:** 'Kongresi' (kaynak: 'US Congress', A9-g5) ve 'Federal Reserve' (kaynak: 'Fed', A22-g2) kaynakta yok sayılmış.
3. **Korumanın kaçırdığı uydurma olgu:** A11 tahmini 'Fed faizi sabit tuttu' diyor; kaynakta yalnız 'FOMC bildirisi yayımlandı' başlığı var.
4. **Kaynakla çelişen tahminler:** A8 (uyum programı genişletildi → 'kısıtlar azalır' denmiş), A14 (anlaşma risk altında → 'gerçekleşmesi bekleniyor'), A12 (maliyet ↔ değer karışıklığı).
5. **Yanlış okuma kalıbı:** İhracat kısıtı 'ABD pazarı' etkisi gibi yorumlanıyor (A4, A5); 'Residents Sued' ters çevrilmiş (A14); alıcı/satıcı karışıyor (A16, A20).
6. **Dil:** 'olası olarak', '-ebilir olası', '-mesi' ile biten yüklemsiz cümleler ve 'Southeast Asian/Brazil' İngilizce adları. Korumalar bunların çoğunu yakalıyor; izleme maddelerinde yakalamıyor (A5-w1, A6-w0, A7-w0, A13-w0).
7. **Kesik metin:** 9 koruma öğesi 120 karakterde kesik (M10.27 öncesi analizler); görünen kısım yeterli değilse 'kararsız' önerildi (9'un 5'i).

## Öğe öğe öneriler

Biçim: `katman#dizin` · **öneri** · gerekçe. ⚠ = belirsiz öneri. Metin 200 karakterde kısaltıldı.


### A1 · olay #51 · US probed Megaspeed over export control violations in 2024, sought Nvidia sales records

- S1: The Economic Times — US probed Megaspeed over export control violations in 2024, sought Nvidia sales records

- `yorum#0` · **desteklenmiyor** ⚠ · Başlık yalnız Megaspeed soruşturması ve NVIDIA satış kayıtlarının istenmesini söylüyor; NVIDIA'nın politikasını 'daha sık izlemesi' sonucu kaynakta yok.  
  > Eğer S1 doğruysa, ABD'nin NVIDIA'nın satış kayıtlarını istemesi, şirketin ihracat politikalarını ve ihracat kısıtlamalarını daha sık izlemesine neden olabilir.
- `izleme#0` · **destekleniyor** · Başlıktaki soruşturmanın sonucunu izlemek; doğrudan bağlı.  
  > ABD'nin Megaspeed'e yönelik incelemesinin sonucu
- `izleme#1` · **destekleniyor** ⚠ · NVIDIA satış kayıtları istendi; politika değişikliğini izlemek makul bir izleme maddesi.  
  > NVIDIA'nın ihracat politikalarındaki değişiklikler
- `izleme#2` · **destekleniyor** · Genel ama konuyla bağlı.  
  > Yarı iletken sektöründe ihracat kısıtlamalarının etkisi
- `koruma çıkardı#0` · **kararsız** ⚠ · Metin 120 karakterde kesilmiş; öncül başlıkla uyumlu, sonucu görünmüyor.  
  > Eğer S1 doğruysa, ABD'nin Megaspeed'e ihracat kısıtlamaları ihlalleri nedeniyle inceleme yapması, NVIDIA'nın satış kayıt
- `koruma çıkardı#1` · **kararsız** ⚠ · Metin kesilmiş; değerlendirilemez.  
  > Eğer S1 doğruysa, Megaspeed'in ihracat kısıtlamaları ihlalleri nedeniyle ABD tarafından inceleme altına alınması, şirket

### A4 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- S1: fiscal.ai — NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- `yorum#0` · **desteklenmiyor** · İhracat kısıtı ABD dışı satışları etkiler; 'ABD pazarında faaliyeti engelleyebilir' başlıkla çelişiyor.  
  > ABD ihracat kısıtlamaları, NVIDIA'nın ABD pazarında faaliyet göstermesini engelleyebilir.
- `izleme#0` · **destekleniyor** · Başlıktaki kısıtların finansal etkisi; doğrudan bağlı.  
  > ABD ihracat kısıtlamalarının NVIDIA'nın finansal performansına etkisi
- `izleme#1` · **destekleniyor** · Başlıkta 'Regional Market Shifts' var.  
  > NVIDIA'nın diğer bölgelerdeki pazar payı değişiklikleri
- `izleme#2` · **kararsız** ⚠ · 'Yeni stratejiler' belirsiz; kaynakta strateji yok.  
  > Yarı iletken sektöründe yeni stratejilerin uygulanması
- `koruma çıkardı#0` · **destekleniyor** ⚠ · Çekinceli ('kalabilir'); başlıktaki kısıtlar ve bölgesel kaymalarla uyumlu. Koruma (niyet) fazla katı olabilir.  
  > NVIDIA, ABD ihracat kısıtlamaları nedeniyle yeni bir pazar stratejisi geliştirmek zorunda kalabilir.
- `koruma çıkardı#1` · **kararsız** ⚠ · Kesik metin; 'pazar payını artırmak için' amacı kaynakta yok gibi.  
  > Yarı iletken sektöründe yaşanan bu değişiklik, NVIDIA'nın diğer bölgelerdeki pazar payını artırmak için yeni stratejiler

### A5 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- S1: fiscal.ai — NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- `yorum#0` · **desteklenmiyor** ⚠ · 'ABD pazarında' çerçevesi yanlış (kısıtlar ihracatı etkiler); gelir azalması kısmı makul.  
  > ABD pazarında ihracat kısıtlamaları, NVIDIA'nın gelirlerini azaltabilir.
- `izleme#0` · **desteklenmiyor** ⚠ · Aynı 'ABD pazarı' yanlış okuması.  
  > ABD pazarında NVIDIA'nın ihracat kısıtlamaları nedeniyle gelirlerindeki değişim
- `izleme#1` · **bozuk dil** · 'nasıl etkilenmesi' bozuk Türkçe (yüklem yok).  
  > Yarı iletken sektöründe ABD pazarında rekabetin nasıl etkilenmesi
- `izleme#2` · **kararsız** ⚠ · Pazar payı artırma adımı kaynakta yok; izleme maddesi olarak belirsiz.  
  > NVIDIA'nın diğer bölgelerde pazar payını artırmak için stratejik adımlar
- `tahmin#0` · **destekleniyor** ⚠ · Gerekçe başlıkla uyumlu ('bazı pazarlar'); yön modelin görüşü, olgu değil.  
  > NVIDIA Corp.: düşüş (1 hafta) — ABD tarafından uygulanan yeni ihracat kısıtlamaları NVIDIA'nın bazı pazarlarda faaliyet göstermesini engelleyebilir. Gelir azalır, hisse baskı altında kalır.
- `koruma çıkardı#0` · **desteklenmiyor** · 'ABD pazarında' yanlış okuma; cümle de kırık ('faaliyetini etkileyebilir').  
  > NVIDIA, ihracat kısıtlamaları nedeniyle ABD pazarında faaliyetini etkileyebilir.
- `koruma çıkardı#1` · **desteklenmiyor** · Sektörün ABD'de rekabet avantajını kaybetmesi kaynakta yok.  
  > Yarı iletken sektörü, ihracat kısıtlamaları nedeniyle ABD pazarında rekabet avantajını kaybetebilir.

### A6 · olay #327 · NVIDIA Faces New U.S. Export Controls and Regional Market Shifts

- S1: fiscal.ai — NVIDIA Faces New U.S. Export Controls and Regional Market Shifts *(özet var)*

- `izleme#0` · **bozuk dil** · 'Southeast Asian ve Brazil' İngilizce ad; içerik özetle uyumlu.  
  > NVIDIA'nın Southeast Asian ve Brazil pazarlarında satışları
- `izleme#1` · **destekleniyor** · Özet: yeni kurallar lisans gerektiriyor.  
  > NVIDIA'nın ihracat izni alması gereken yeni kuralların etkisi
- `izleme#2` · **destekleniyor** ⚠ · Özet 'bölgesel operasyonları etkiliyor' diyor; maliyet izlemek makul.  
  > NVIDIA'nın bölgesel operasyon maliyetlerinin değişimi
- `tahmin#0` · **bozuk dil** · İngilizce ad + 'Brezilya ülkesindeki' bozuk; ayrıca özet 'veri merkezi işletmecilerine satış' diyor, 'NVIDIA'nın veri merkezi operasyonları' değil.  
  > NVIDIA Corp.: düşüş (1 hafta) — ABD'nin yeni ihracat kısıtlamaları, NVIDIA'nın bazı Southeast Asian ve Brezilya ülkesindeki veri merkezi operasyonlarını etkileyecek. Gelir, bu kısıtlamalar nedeniyle s…
- `koruma çıkardı#0` · **bozuk dil** · 'etkileşebilir olası' bozuk Türkçe. (Koruma gerekçesi alıntı uyuşmazlığı; asıl sorun dil.)  
  > NVIDIA'nın ihracat kısıtlamaları nedeniyle bölgesel operasyonları etkileşebilir olası.
- `koruma çıkardı#1` · **bozuk dil** · İngilizce adlar + 'azalabilir olası'. İçerik özetle uyumlu.  
  > NVIDIA'nın Southeast Asian ve Brazil pazarlarında satışları azalabilir olası.
- `koruma çıkardı#2` · **bozuk dil** · 'artırabilir olası' bozuk; maliyet artışı özette yok.  
  > NVIDIA'nın ihracat izni alması gereken yeni kurallar, şirketin operasyon maliyetlerini artırabilir olası.

### A7 · olay #130 · Nvidia, CoreWeave Face New U.S. Restrictions on China AI Chip Access

- S1: fiscal.ai — NVIDIA Faces New U.S. Export Controls and Regional Market Shifts *(özet var)*
- S2: Yahoo — Dell Faces AI Server Shipment Halt as Nvidia Tightens Asia Restrictions
- S3: Yahoo — Nvidia, CoreWeave Face New U.S. Restrictions on China AI Chip Access
- S4: Natural News — Nvidia halts server shipments to four Southeast Asian nations amid new U.S. export curbs and CEO scandal

- `izleme#0` · **bozuk dil** · 'Southeast Asian' İngilizce ad; içerik S1 özetiyle uyumlu.  
  > NVIDIA'nın Southeast Asian pazarlarında yeni ihracat izni süreci
- `izleme#1` · **destekleniyor** ⚠ · S3 başlığı Nvidia ve CoreWeave'i birlikte anıyor; 'iş birliği' kaynakta yok ama izleme maddesi olarak makul.  
  > NVIDIA'nın CoreWeave ile iş birliği durumu
- `izleme#2` · **destekleniyor** · S3: ABD'nin Çin'e AI çip erişim kısıtı.  
  > ABD'nin Çin'e yönelik teknoloji kısıtlamalarının diğer şirketler üzerindeki etkisi
- `koruma çıkardı#0` · **destekleniyor** · S3 başlığı Çin'e yönelik yeni kısıtları doğruluyor; çekinceli. Koruma (alıntı uyuşmazlığı) fazla katı.  
  > NVIDIA, ABD'nin Çin'e yönelik ihracat kısıtlamaları nedeniyle yeni ekonomik risklerle karşı karşıya olabilir.
- `koruma çıkardı#1` · **bozuk dil** · 'olası olarak' + İngilizce ad.  
  > NVIDIA'nın Southeast Asian ülkelerindeki pazar payı olası olarak azalabilir.
- `koruma çıkardı#2` · **bozuk dil** ⚠ · İçerik S1 özetiyle destekli, ama 'Southeast Asian' İngilizce. Yalnız dil açısından bozuk.  
  > ABD'nin yeni ihracat kısıtlamaları, NVIDIA'nın Southeast Asian ve Brezilya pazarlarında faaliyetlerini etkileyebilir.
- `koruma çıkardı#3` · **bozuk dil** · 'olası olarak' + İngilizce ad.  
  > NVIDIA, ABD'nin yeni kısıtlamaları nedeniyle bazı Southeast Asian ülkelerindeki satışları olası olarak azalabilir.
- `koruma çıkardı#4` · **bozuk dil** ⚠ · İçerik S1 özetiyle birebir uyumlu (kesik); İngilizce bölge adı nedeniyle.  
  > ABD, NVIDIA'nın bazı Southeast Asian ülkelerine ve Brezilya'ya AI çip satışlarını onaylamak için lisans gerekliliği geti

### A8 · olay #244 · NVIDIA Announces Expanded National Security and Export Controls Compliance Programs

- S1: Yahoo — NVIDIA Announces Expanded National Security and Export Controls Compliance Programs
- S2: NVIDIA Newsroom (şirket açıklamaları) — NVIDIA Announces Expanded National Security and Export Controls Compliance Programs
- S3: fiscal.ai — NVIDIA Expands National Security and Export Control Compliance Programs *(özet var)*
- S4: CBS News — Nvidia expands chip export controls and tracking as Jensen Huang faces lawmakers this week
- S5: CBS News — Nvidia expands chip export controls and tracking as Jensen Huang faces lawmakers this week
- S6: Yahoo — Nvidia Strengthens Export Controls Before Congressional Grilling

- `yorum#0` · **desteklenmiyor** ⚠ · S4 yalnız NVIDIA'nın kendi kontrollerini genişletmesini söylüyor; 'ABD'deki şirketlerin ihracat süreçleri' genellemesi yok.  
  > NVIDIA'nın bu programı genişletmesi, ABD'de faaliyet gösteren şirketlerin ihracat süreçlerini etkileyebilir.
- `yorum#1` · **destekleniyor** · S3 özeti: programlar teknoloji dağıtımı ve satış üzerindeki gözetimi güçlendirmek için.  
  > NVIDIA'nın ihracat kısıtlamalarını artırmak, teknoloji ihracatı sürecinde daha fazla denetim ve izleme sağlayabilir.
- `yorum#2` · **destekleniyor** ⚠ · Koşullu ve çekinceli; S6 'ihracat kontrollerini güçlendiriyor' diyor.  
  > Eğer bu programlar etkili olursa, NVIDIA'nın ihracat süreçlerinde daha fazla güven sağlayabilir ve riskleri azaltabilir.
- `izleme#0` · **bozuk dil** ⚠ · 'etkilenmesi muhtemel' yüklem eksik.  
  > NVIDIA'nın ihracat kısıtlamaları kapsamında hangi teknolojilerin etkilenmesi muhtemel
- `izleme#1` · **destekleniyor** · Doğrudan bağlı.  
  > NVIDIA'nın bu programlarla ilgili daha fazla detaylı açıklamaları
- `tahmin#0` · **desteklenmiyor** · Kaynak uyum programlarının GENİŞLETİLDİĞİNİ söylüyor; gerekçe 'kısıtların azaltılmasıyla gelir artar' diyerek kaynakla çelişiyor.  
  > NVIDIA Corp.: yükseliş (1 ay) — NVIDIA, ihracat kısıtlamaları ve ulusal güvenlik programlarını genişlettiğini açıkladı. Gelir, ihracat kısıtlamalarının azaltılmasıyla artar ve hisse değer kazanır.
- `koruma çıkardı#0` · **destekleniyor** · S3 özeti amacı açıkça söylüyor ('to strengthen oversight'). Niyet koruması yanlış pozitif.  
  > NVIDIA'nın ihracat kısıtlamalarını genişletmesi, teknoloji ihracatı üzerindeki denetimi artırmak olabilir.
- `koruma çıkardı#1` · **bozuk dil** · 'nasıl etkilenmesi olası' yüklemsiz; koruma doğru.  
  > ABD'de faaliyet gösteren şirketlerin bu yeni düzenlemelerle nasıl etkilenmesi olası

### A9 · olay #151 · Lutnick and Huang are testifying about Trump’s Nvidia scandal. Here’s what Congress needs to ask

- S1: EUROPE SAYS — Lutnick and Huang are testifying about Trump’s Nvidia scandal. Here’s what Congress needs to ask
- S2: Bangkok Post — Chips, China, espionage: Nvidia boss to face scrutiny from US Congress
- S3: Breitbart News Network — Chips, China, espionage: Nvidia boss to face scrutiny from US Congress
- S4: CNA — Chips, China, espionage: Nvidia boss to face scrutiny from US Congress
- S5: Deccan Chronicle — Chips, China, Espionage: Nvidia Boss to Face Scrutiny From US Congress
- S6: The Manila Times — Nvidia boss faces US Congress grilling
- S7: fiscal.ai — NVIDIA CEO Jensen Huang Scheduled to Testify Before Senate Banking Committee *(özet var)*

- `izleme#0` · **kararsız** ⚠ · Değerlendiren NVIDIA değil Kongre; özne karışık.  
  > NVIDIA'nın ABD'de faaliyetlerinin yasalara uygunluğunu değerlendirmesi
- `izleme#1` · **destekleniyor** · Genel izleme maddesi.  
  > NVIDIA'nın hisse fiyatında olası değişiklikler
- `koruma çıkardı#0` · **kararsız** ⚠ · Kesik metin; öncül (Kongre ifadesi) S7 ile destekli.  
  > NVIDIA CEO Jensen Huang'ın ABD Kongresi'ne ifade vermesi, şirketin ABD'de faaliyetlerinin yasalara uygunluğunu değerlend
- `koruma çıkardı#1` · **bozuk dil** · 'azalabilir olabilir' bozuk; satış düşüşü de kaynakta yok.  
  > NVIDIA'nın ABD pazarında satışları, ifade verme süreci sonucunda etkilenerek azalabilir olabilir.
- `koruma çıkardı#2` · **kararsız** ⚠ · Kesik metin; 'artırmak' yapısı bozuk.  
  > Kongre'nin Nvidia'nın ABD'de faaliyetlerini incelemesi, şirketin yasal risklerini artırmak ve bu risklerin hisse fiyatın
- `koruma çıkardı#3` · **kararsız** ⚠ · Kesik; 'soruşturma' kaynakta 'scrutiny/scandal' olarak geçiyor, yakın ama birebir değil.  
  > NVIDIA'nın ABD'de faaliyetlerinin soruşturulması, şirketin yasal sorumlulukları nedeniyle hisse fiyatında düşüş olabilir
- `koruma çıkardı#4` · **kararsız** ⚠ · Kaynaklar 'scrutiny', 'grilling', 'espionage' diyor; 'soruşturma' yakın anlam. Cümle yapısı da bozuk.  
  > Kongre'nin Nvidia'nın ifade vermesi sürecindeki soruşturmanın sonuçları
- `koruma çıkardı#5` · **destekleniyor** ⚠ · Kaynaklar açıkça 'US Congress' diyor; koruma Türkçe 'Kongresi'ni kaynakta bulamadı (yanlış pozitif). Hukuki risk mekanizması çekincesiz.  
  > NVIDIA'nın CEO'su Jensen Huang, ABD Kongresi'nden sorguya çekilmek üzere planlanıyor. Hukuki risk artar, hisse baskı alt

### A10 · olay #8 · NVIDIA Corp.: 8-K — Finansal sonuçlar

- S1: SEC EDGAR — NVIDIA Corp.: 8-K — Finansal sonuçlar

- `yorum#0` · **kararsız** · Kaynakta yalnız başlık var ('8-K Finansal sonuçlar'); ifade boş/genel.  
  > NVIDIA Corp. finansal sonuçları, yarı iletken sektöründe rekabetçi konumunu etkileyebilir.
- `yorum#1` · **bozuk dil** · Özne-yüklem uyuşmuyor ('hisse sahipleri ... değişiklik olabilir').  
  > NVIDIA Corp. hisse sahipleri, finansal sonuçların açıklanmasıyla hisse değerinde değişiklik olabilir.
- `yorum#2` · **desteklenmiyor** ⚠ · Sektör yatırımlarının yönünün değişmesi için kaynakta hiçbir içerik yok.  
  > Finansal sonuçlar, ABD'de yarı iletken sektörüne yönelik yatırımların yönünü değiştirebilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > NVIDIA Corp.'ın finansal sonuçları ile ilgili daha fazla detay
- `izleme#1` · **destekleniyor** · Genel ama makul.  
  > Yarı iletken sektöründe diğer şirketlerin performansı
- `izleme#2` · **destekleniyor** · Genel ama makul.  
  > ABD'de yatırımcıların bu haber sonrası tepkileri
- `koruma çıkardı#0` · **desteklenmiyor** · 'Beklentilerin üzerinde' kaynakta yok; koruma doğru.  
  > NVIDIA Corp. finansal sonuçlarını açıkladı ve bu sonuçlar beklentilerin üzerinde geldi. Gelirlerin artması, şirketin gel

### A11 · olay #18 · Federal Reserve issues FOMC statement

- S1: Board of Governors of the Federal Reserve System — Federal Reserve issues FOMC statement

- `yorum#0` · **destekleniyor** · FOMC bildirisi faiz kararıdır; çekinceli ve doğrudan.  
  > FOMC bildirisi ABD ekonomisindeki faiz oranlarını etkileyebilir.
- `yorum#1` · **bozuk dil** · Özne-yüklem uyuşmuyor ('ABD ekonomisi, ... değişiklik olabilir').  
  > ABD ekonomisi, FOMC bildirisi sonrası faiz oranlarında değişiklik olabilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > ABD ekonomisinde faiz oranlarındaki değişiklik
- `izleme#1` · **destekleniyor** · Doğrudan bağlı.  
  > FOMC bildirisi sonrası yatırımcı davranışları
- `izleme#2` · **destekleniyor** · Genel ama makul.  
  > ABD para politikasının diğer ülkeler üzerindeki etkisi
- `tahmin#0` · **desteklenmiyor** · Kaynakta yalnız başlık var; 'faizi sabit tutma kararı' kaynakta YOK (uydurma olgu). Koruma bunu kaçırmış.  
  > ABD: düşüş (1 hafta) — Federal Reserve, FOMC bildirisiyle faiz oranlarını sabit tutma kararı aldı. Bu karar, ekonomik büyüme hızını yavaşlatır ve şirketlerin gelirlerini etkiler.
- `koruma çıkardı#0` · **destekleniyor** ⚠ · Çekinceli genel mekanizma; i0 ile aynı içerik ve i0 korunmuş. Koruma fazla katı.  
  > FOMC bildirisi, ABD ekonomisindeki faiz oranlarını etkileyebilir ve bu da yatırımcı davranışlarını değiştirebilir.

### A12 · olay #608 · A US government stake in Nvidia would cost more than $300 billion: Chart of the Day

- S1: Yahoo — A US government stake in Nvidia would cost more than $300 billion: Chart of the Day

- `izleme#0` · **destekleniyor** · Başlık: ABD hükümetinin NVIDIA'da pay alması.  
  > NVIDIA'nın hisselerinin ABD hükümeti tarafından satın alınması durumu
- `izleme#1` · **destekleniyor** · Makul.  
  > ABD hükümetinin yatırım politikasındaki değişiklikler
- `izleme#2` · **kararsız** ⚠ · 'Diğer yatırımlar' belirsiz.  
  > NVIDIA'nın mali durumuna etki edebilecek diğer yatırımlar
- `tahmin#0` · **desteklenmiyor** · Başlık pay almanın MALİYETİNİN 300 milyar doları aşacağını söylüyor; 'değerini 300 milyar fazla etkiler' yanlış okuma; 'hukuki risk' kaynakta yok.  
  > NVIDIA Corp.: düşüş (1 hafta) — ABD hükümetinin NVIDIA'da hisse alması, şirketin değerini 300 milyar dolar fazla olacak şekilde etkileyecek. Hukuki risk artar, hisse baskı altında kalır.
- `koruma çıkardı#0` · **bozuk dil** · 'olası olarak' bozuk; koruma doğru.  
  > ABD hükümeti NVIDIA'nın hisselerine sahip olursa, bu şirketin mali durumu olası olarak etkilenir.
- `koruma çıkardı#1` · **bozuk dil** · 'olası olarak' bozuk; koruma doğru.  
  > NVIDIA'nın hisseleri ABD hükümeti tarafından satın alınacaksa, bu hisselerin değeri olası olarak değişebilir.
- `koruma çıkardı#2` · **bozuk dil** · 'olası olarak' bozuk; koruma doğru.  
  > ABD hükümeti NVIDIA'ya yatırım yaparsa, bu durum şirketin mali yapısını olası olarak etkileyebilir.

### A13 · olay #640 · Nvidia Says It’s Shipping “Over 1,000 Vera Rubin Racks” a Month. At Bernstein’s Price, That’s $90 Billion a Year

- S1: Yahoo — Nvidia Says It’s Shipping “Over 1,000 Vera Rubin Racks” a Month. At Bernstein’s Price, That’s $90 Billion a Year

- `yorum#0` · **kararsız** ⚠ · Genel ve çekinceli; kaynak yatırım planından söz etmiyor.  
  > NVIDIA'nın bu rakamlarla elde ettiği gelir, şirketin yatırımlarını ve yeni teknolojileri geliştirmesine olanak tanıyabilir.
- `izleme#0` · **bozuk dil** · 'nasıl etkilenmesi' yüklemsiz; 'ABD pazarı' da kaynakta yok.  
  > Vera Rubin Racks üretiminin ABD pazarında nasıl etkilenmesi
- `izleme#1` · **destekleniyor** · Makul izleme maddesi.  
  > NVIDIA'nın bu üretim hızının maliyetlerine nasıl yansıyacağı
- `izleme#2` · **destekleniyor** · Makul.  
  > Yarı iletken sektöründe rekabetin bu durumla nasıl değişeceği
- `koruma çıkardı#0` · **kararsız** ⚠ · Kaynak 'over 1,000' diyor, metin 'binlerce'; gelir tahmini var ama 'artış' karşılaştırması yok.  
  > NVIDIA'nın aylık olarak binlerce Vera Rubin Racks satması, şirketin gelirlerinde önemli bir artış olabilir.
- `koruma çıkardı#1` · **desteklenmiyor** · Sektörün rekabet avantajı kaynakta yok.  
  > Yarı iletken sektöründe bu tür bir üretim hızı, sektörün rekabetçi avantajını artırabilir.
- `koruma çıkardı#2` · **desteklenmiyor** · 'Üreteceğini açıkladı' (kaynak: şu an sevk ediyor) ve 'binlerce' yanlış; maliyet artışı kaynakta yok.  
  > Nvidia, aylık olarak binlerce Vera Rubin Racks üreteceğini açıkladı. Gelir, talep ve maliyetlerin artması bekleniyor, hisse değer kazanır.

### A14 · olay #594 · Vineland Residents Sued Over “62 Gas Generators.” Nebius Has a $17.4 Billion Microsoft Deal Riding on the Site

- S1: Yahoo — Vineland Residents Sued Over “62 Gas Generators.” Nebius Has a $17.4 Billion Microsoft Deal Riding on the Site

- `yorum#0` · **desteklenmiyor** · Başlık 'Residents Sued' = sakinler dava AÇTI; 'yerel halka karşı açılan dava' ters okuma.  
  > Vineland'daki 62 gaz jeneratörü, yerel halka karşı açılan dava ile ilgili olabilir.
- `yorum#1` · **destekleniyor** · Başlık: 17,4 milyar $'lık anlaşma bu sahaya bağlı ('riding on the site').  
  > Nebius'un Microsoft ile 17,4 milyar dolarlık anlaşması, bu davanın etkisine maruz kalabilir.
- `yorum#2` · **destekleniyor** · Aynı dayanak; çekinceli.  
  > Davanın sonucu, Nebius'un Microsoft ile olan anlaşmasının durumuna olası etki yapabilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > Vineland'daki gaz jeneratörlerinin dava süreci
- `izleme#1` · **destekleniyor** · Doğrudan bağlı.  
  > Nebius'un Microsoft ile olan anlaşmanın durumu
- `izleme#2` · **destekleniyor** · Doğrudan bağlı.  
  > Davanın yasal sonuçları ve etkileri
- `tahmin#0` · **desteklenmiyor** · Kaynak anlaşmanın davaya bağlı RİSKTE olduğunu söylüyor; 'gerçekleşmesi bekleniyor' ve Microsoft'un gelirinin artması (Microsoft alıcı taraf) kaynakta yok.  
  > Microsoft Corp.: yükseliş (1 ay) — Nebius ile 17,4 milyar dolarlık bir anlaşmanın gerçekleşmesi bekleniyor. Anlaşmanın gerçekleşmesi gelirleri artırır ve hisse değer kazanır.

### A15 · olay #417 · Amazon.com, Inc. Announces Pricing of $13 Billion 0.75% Convertible Senior Notes

- S1: Yahoo — Amazon.com, Inc. Announces Pricing of $13 Billion 0.75% Convertible Senior Notes

- `yorum#0` · **destekleniyor** · 13 milyar $ tahvil = yeni borç; çekinceli ve doğrudan.  
  > Amazon.com, Inc.'in yeni borçlanma kararı, finansal yükünü artırabilir.
- `yorum#1` · **desteklenmiyor** ⚠ · E-ticaret/bulut sektörü etkisi için kaynakta dayanak yok.  
  > E-ticaret ve bulut sektörü, Amazon.com, Inc.'in yeni borçlanma kararından etkilenebilir.
- `izleme#0` · **destekleniyor** · i0 ile uyumlu.  
  > Amazon.com, Inc.'in yeni borçlanma kararı sonucunda finansal yükün artması
- `izleme#1` · **kararsız** ⚠ · Belirsiz/genel.  
  > E-ticaret ve bulut sektöründe Amazon.com, Inc.'in etkisi
- `izleme#2` · **destekleniyor** · Makul.  
  > Amazon.com, Inc.'in yeni borçlanma kararı ile ilgili ekonomik etkiler
- `tahmin#0` · **destekleniyor** ⚠ · Olgu (13 milyar $ tahvil) başlıkta var; düşük faizli dönüştürülebilir tahvil olduğu belirtilmemiş, yön modelin görüşü.  
  > Amazon.com, Inc.: düşüş (1 hafta) — Amazon, 13 milyar dolarlık tahviller çıkararak finansal yükünü artırdı. Maliyet artışı, hisse değerinin baskı altına girmesine neden olur.
- `koruma çıkardı#0` · **destekleniyor** ⚠ · Önemsiz ama doğru ve çekinceli; niyet koruması fazla katı.  
  > Amazon.com, Inc.'in yeni borçlanma kararı, finansal stratejisinin bir parçası olabilir.

### A16 · olay #358 · Megaspeed Made $13 Billion Worth of Deals With Nvidia for AI-Related Hardware: Report

- S1: Yahoo — Megaspeed Made $13 Billion Worth of Deals With Nvidia for AI-Related Hardware: Report

- `yorum#0` · **destekleniyor** · 13 milyar $'lık anlaşma NVIDIA satışı demek; çekinceli.  
  > NVIDIA'nın AI ile ilgili donanım satışı artabilir.
- `yorum#1` · **desteklenmiyor** · Megaspeed alıcı taraf; onun satışlarının artacağı kaynakta yok.  
  > Megaspeed'in AI donanımı satışları artabilir.
- `yorum#2` · **bozuk dil** ⚠ · 'AI donanımı alımında NVIDIA'nın pozisyonu' anlamsız (NVIDIA satıcı).  
  > AI donanımı alımında NVIDIA'nın pozisyonu güçlenebilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > NVIDIA'nın AI donanımı satışları
- `izleme#1` · **destekleniyor** · Doğrudan bağlı.  
  > Megaspeed'in AI alım stratejisi
- `izleme#2` · **destekleniyor** · Genel ama makul.  
  > Yarı iletken sektöründe rekabet durumu
- `koruma çıkardı#0` · **destekleniyor** ⚠ · Olgu başlıkla uyumlu ama başlık 'Report' diyor; metin kesin olgu gibi sunuyor. Koruma desteksizlik değil mekanizma listesi için çıkardı.  
  > NVIDIA, yapay zeka ile ilgili donanım için 13 milyar dolarlık anlaşmalar imzaladı. Gelir, talep ve rekabet konumunu güçlendirir, hisse değer kazanır.

### A17 · olay #476 · AI Chip Loan Worth $3.1 Billion Stalls Despite Nvidia Backstop

- S1: Yahoo — AI Chip Loan Worth $3.1 Billion Stalls Despite Nvidia Backstop

- `yorum#0` · **destekleniyor** · Başlık: NVIDIA destekli kredi durdu; güven etkisi çekinceli.  
  > NVIDIA'nın destek verdiği kredinin durması, yatırımcıların güvenini etkileyebilir.
- `izleme#0` · **destekleniyor** ⚠ · Kaynak 'backstop' diyor; 'program' biraz abartılı.  
  > NVIDIA'nın kredi destek programının durumu
- `izleme#1` · **kararsız** ⚠ · Kredi çip ALIMI için olabilir; 'üretim' kaynakta yok.  
  > AI çip üretimindeki yatırımların etkileri
- `izleme#2` · **destekleniyor** · Genel.  
  > ABD'de teknoloji sektörüne olan güvenin değişimi
- `koruma çıkardı#0` · **kararsız** ⚠ · Kaynak kredinin durduğunu söylüyor, 'durma riski' değil; çekinceli.  
  > NVIDIA'nın destek verdiği 3.1 milyar dolarlık AI çip kredisi durma riski taşıyorsa, bu durum şirketin finansal planlarını etkileyebilir.
- `koruma çıkardı#1` · **desteklenmiyor** · 'Üretim' kaynakta yok. NOT: koruma gerekçesi 'kara para' ama metinde kara para yok: 'dur**aklama**' kelimesi `aklama` desenine takılmış (yanlış pozitif).  
  > AI çip üretimindeki bu duraklama, sektörün büyümesini yavaşlatabilir.
- `koruma çıkardı#2` · **desteklenmiyor** · 'Hukuki risk azalır' kaynakta yok ve yönle çelişiyor; koruma doğru.  
  > NVIDIA'nın desteklediği 3.1 milyar dolarlık AI çip kredisi durma noktasına gelmiştir. Hukuki risk azalır, hisse baskı altında kalır.

### A18 · olay #682 · Nvidia stock target cut at Citi on stricter U.S. export control

- S1: Yahoo — Nvidia stock target cut at Citi on stricter U.S. export control

- `yorum#0` · **destekleniyor** · Başlık: sıkılaşan ihracat kontrolü nedeniyle hedef fiyat düşürüldü.  
  > ABD'nin daha sıkı ihracat kısıtlamaları, NVIDIA'nın gelirlerini azaltabilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > Citi'nin NVIDIA hisse fiyat tahminlerindeki değişiklikler
- `tahmin#0` · **desteklenmiyor** ⚠ · Olgu doğru, ama 'hukuki risk artar' mekanizması kaynakta yok (ihracat kısıtı gelir/pazar etkisidir).  
  > NVIDIA Corp.: düşüş (1 hafta) — ABD'nin ihracat kısıtlamalarının daha sıkılaşması nedeniyle Nvidia hissesi için hedef fiyatlar düşürüldü. Hukuki risk artar ve hisse baskı altında kalır.
- `koruma çıkardı#0` · **destekleniyor** · Başlık: 'stock target cut at Citi'. Niyet koruması yanlış pozitif.  
  > NVIDIA'nın hisse değeri Citi tarafından daha düşük hedeflere indirilmiştir.
- `koruma çıkardı#1` · **desteklenmiyor** ⚠ · 'Çin' kaynak başlığında yok; koruma kurala göre doğru (genel bilgiyle doğru olsa da).  
  > ABD'nin ihracat kısıtlamaları, NVIDIA'nın Çin pazarına erişimini sınırlayabilir.
- `koruma çıkardı#2` · **desteklenmiyor** ⚠ · Aynı: 'Çin' kaynakta yok.  
  > ABD'nin Çin'e yönelik ihracat kısıtlamalarının NVIDIA'nın gelirlerine etkisi
- `koruma çıkardı#3` · **desteklenmiyor** · Aynı + 'yeni stratejiler' kaynakta yok.  
  > NVIDIA'nın Çin pazarında yeni stratejileri

### A19 · olay #668 · 'No Evidence': US Attorney General Defends Nvidia CEO Jensen Huang Amid China Chip Probe

- S1: Times Now — 'No Evidence': US Attorney General Defends Nvidia CEO Jensen Huang Amid China Chip Probe

- `yorum#0` · **kararsız** ⚠ · 'Statüsü' belirsiz; kaynak başsavcının 'kanıt yok' savunmasını anlatıyor.  
  > NVIDIA CEO'su Jensen Huang'ın statüsü, şirketin gelecekteki yatırımlarına etki edebilir.
- `izleme#0` · **destekleniyor** · Genel.  
  > ABD'nin teknoloji sektörüne yönelik düzenlemelerdeki değişiklikler
- `izleme#1` · **destekleniyor** · Genel.  
  > NVIDIA'nın pazar payında meydana gelebilecek değişiklikler
- `koruma çıkardı#0` · **desteklenmiyor** · Kaynak 'probe' (soruşturma) diyor, 'dava' değil; koruma doğru.  
  > ABD'de yürütülen dava, NVIDIA'nın pazar payı üzerinde etkisi olabilir.
- `koruma çıkardı#1` · **desteklenmiyor** · Aynı 'dava' kayması.  
  > ABD'nin dava süreci, NVIDIA'nın teknolojik liderliği üzerinde belirsiz bir etkiye sahip olabilir.
- `koruma çıkardı#2` · **desteklenmiyor** · Aynı 'dava' kayması.  
  > NVIDIA'nın ABD'deki dava süreciyle ilgili yeni açıklamalar
- `koruma çıkardı#3` · **kararsız** ⚠ · 'Kanıt yok' savunması ≈ suçsuzluk savunusu (makul), ama 'Çin'de işlem yapan CEO' yanlış okuma (kaynak: Çin çip soruşturması).  
  > ABD savcı generali, Çin'de işlem yapan Nvidia CEO'sunun suçsuz olduğunu savunuyor. Hukuki risk azalır, hisse değer kazanır.

### A20 · olay #617 · US-Blacklisted Chinese AI Firm Used Computing Firm Reliant On Nvidia Chips For Model Training: Report

- S1: Times Now — US-Blacklisted Chinese AI Firm Used Computing Firm Reliant On Nvidia Chips For Model Training: Report

- `yorum#0` · **desteklenmiyor** · Anlamsız/desteksiz: NVIDIA'nın ABD'deki etkisinin bu şirketlere bağlı olması kaynakta yok.  
  > NVIDIA'nın ABD'de teknolojik etkisi, bu tür şirketlerin kullanımına bağlı olabilir.
- `izleme#0` · **kararsız** ⚠ · Belirsiz.  
  > NVIDIA'nın ABD'de teknolojik etkisinin değişmesi
- `izleme#1` · **destekleniyor** ⚠ · Başlıkta kara listeye alınan firma var.  
  > ABD'nin bu tür şirketlerle olan ilişkilerinin gelişmesi
- `izleme#2` · **destekleniyor** · Genel.  
  > NVIDIA'nın pazar payının etkilenmesi
- `koruma çıkardı#0` · **desteklenmiyor** · Kaynakta dayanak yok.  
  > NVIDIA'nın teknolojik liderliği ABD'nin stratejik çıkarlarıyla bağdaşabilir.
- `koruma çıkardı#1` · **destekleniyor** ⚠ · 'Blacklisted' yasaklamayı destekliyor; çekinceli. NOT: koruma gerekçesi 'kara para' ama metinde yok: 'yas**aklama**sı' `aklama` desenine takılmış (yanlış pozitif).  
  > ABD'nin bu şirketleri yasaklaması, NVIDIA'nın pazar payına olumsuz etki yapabilir.
- `koruma çıkardı#2` · **desteklenmiyor** · NVIDIA'nın bu firmalarla 'iş birliği' kaynakta yok.  
  > NVIDIA'nın bu tür şirketlerle olan iş birlikleri, ABD'nin ekonomik stratejilerine ters düşebilir.
- `koruma çıkardı#3` · **desteklenmiyor** · İlk cümle başlıkla uyumlu; ikinci cümle ilişkiyi tersine çeviriyor (firma NVIDIA'ya bağımlı, tersi değil). 'kara para' gerekçesi yine 'yasaklama' alt dizesi.  
  > ABD tarafından yasaklanan Çinli bir yapay zeka firmasının, Nvidia çiplerine bağımlı bir hesaplama firmasını kullandığını bildiren rapor yayınlandı. Nvidia'nın bu tür bir hesaplama firmasına bağlı olma…

### A21 · olay #577 · Nvidia Is Reportedly Set To Miss Today's Deadline for a Key Financial Filing. Here's What That Means After Jensen Huang's Congressional Grilling

- S1: Yahoo — Nvidia Is Reportedly Set To Miss Today's Deadline for a Key Financial Filing. Here's What That Means After Jensen Huang's Congressional Grilling

- `yorum#0` · **destekleniyor** · Başlık: kritik finansal bildirim süresi kaçırılıyor; uyum/şeffaflık etkisi çekinceli.  
  > NVIDIA'nın ana finansal bildirimi geç kalması, şirketin ABD yasalarına uyumunu ve finansal şeffaflığını etkileyebilir.
- `yorum#1` · **destekleniyor** ⚠ · Çekinceli; düzenleyici ilgisi makul tek adımlı çıkarım.  
  > NVIDIA'nın finansal bildirimi geç kalması, ABD düzenleyicilerinin dikkatini çekebilir ve şirketin düzenleyici denetimine tabi tutulma riskini artırabilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > NVIDIA'nın finansal bildiriminin ne zaman tamamlanacağı
- `izleme#1` · **kararsız** ⚠ · 'Yeni düzenlemeler' kaynakta yok; 'düzenleyici işlem' kastedilmiş olabilir.  
  > ABD düzenleyicilerinin NVIDIA'ya yönelik yeni düzenlemeleri
- `izleme#2` · **destekleniyor** · Makul.  
  > NVIDIA'nın hisse fiyatlarındaki belirsizlikler
- `koruma çıkardı#0` · **bozuk dil** ⚠ · Öznesiz cümle ve 'bildirimlerin geçmesi' (gecikmesi olmalı). İçerik makul.  
  > NVIDIA'nın hisse fiyatlarında belirsizlik yaratabilir, çünkü finansal bildirimlerin geçmesi yatırımcıların güvenini etkileyebilir.
- `koruma çıkardı#1` · **desteklenmiyor** · 'Yasal soruşturma riski' kaynakta yok; 'SEC' kaynakta geçmiyor (koruma kurala göre doğru).  
  > Nvidia, önemli bir finansal bildirimi zamanında sunamayacağını bildiriyor. Hukuki risk artar çünkü SEC bildirimi gecikme nedeniyle yasal soruşturma riski taşıyor. Hisse baskı altında kalır.

### A22 · olay #1021 · Stocks, Nvidia fall after Fed raises interest rates

- S1: NBC News — Stocks, Nvidia fall after Fed raises interest rates

- `yorum#0` · **destekleniyor** · Başlık: Fed faiz artırdı, hisseler ve Nvidia düştü.  
  > ABD'de faiz oranları artınca hisse senedi ve Nvidia hisseleri düşebilir.
- `yorum#1` · **kararsız** ⚠ · Genel mekanizma; kaynak söylemiyor ama yaygın bilgi. 'yapmamalarını sağlayabilir' biraz bozuk.  
  > Faiz oranlarının artması, yatırımcıların riskli yatırımlar yapmamalarını sağlayabilir.
- `izleme#0` · **destekleniyor** · Doğrudan bağlı.  
  > NVIDIA hisselerinin faiz artışı sonrası hareketi
- `izleme#1` · **destekleniyor** · Makul.  
  > Yarı iletken sektöründe yatırımcı davranışları
- `koruma çıkardı#0` · **bozuk dil** · 'olası olarak' bozuk; koruma doğru.  
  > Yarı iletken sektöründe faiz artışı olası olarak yatırımcıların yatırımlarını azaltabilir.
- `koruma çıkardı#1` · **destekleniyor** ⚠ · İzleme benzeri, kaynakla uyumlu; 'performans' kavram koruması fazla katı.  
  > ABD'de faiz oranları değişikliklerine göre hisse senedi performansı
- `koruma çıkardı#2` · **kararsız** ⚠ · Koruma 'Reserve' kaynakta yok dedi ama 'Fed' = Federal Reserve (yanlış pozitif). Ancak 'büyümeyi yavaşlatmaya karar verdi' niyeti kaynakta yok.  
  > Federal Reserve, faizleri artırarak ekonomik büyüme hızını yavaşlatmaya karar verdi. Faizlerin artması, yatırımcıların hisse senedi alımını azaltır ve bu da NVIDIA'nın hisse değerini baskı altında bır…
