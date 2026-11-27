# Aşama 2 — M3.8 Pilot 40 (Codex AI taslak değerlendirmesi)

**İnceleyen adı:** Codex (AI taslak değerlendirmesi)   **Tarih:** 24 / 10 / 2026

> **AI taslak değerlendirmesi:** Bu form Codex tarafından doldurulmuştur; bağımsız insan incelemesi değildir.

13 Aşama 2 kararı işaretlenmiş ve notlandırılmıştır. Sonuçları bağımsız insan etiketi veya genel performans metriği olarak kullanmayın.

## Nasıl incelenir

1. **Önce Aşama 1:** Bu formu açmadan önce Aşama 1 formundaki (`human_review_M3.8.PILOT40_BLIND2`) **tüm kararlarınızı kaydedin**. Aşama 1 kararlarını bu formu gördükten sonra değiştirmeyin.
2. Bu form yalnızca korumanın **çıkardığı** ifadeleri içerir (13 madde). Kaynak desteği ve olgusal doğruluk kararı Aşama 1'de verilmiştir; burada yalnızca **koruma kararı** verilir.
3. Her madde için soru: **«Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu?»** İfade kısmen veya tamamen doğru olsa da kurallar gereği çıkarılması doğru olabilir; Aşama 1'deki yanıtınız bu soruyu tek başına belirlemez.
4. Seçenekler: **Evet, kurallara göre çıkarılması doğruydu** · **Hayır, kurallara göre çıkarılmamalıydı** · **Karar veremedim**. Gerekirse Not alanını kullanın.
5. Haber gövdesi bu sistemde saklanmaz; kaynak bağlamı yalnızca başlık/üst veridir.

## Madde 1/13 — E37-I2

**Olay:** [company_pr] #37 — Introducing Microsoft’s latest custom chip: Maia 300

Olay türü: `product_tech` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Microsoft Source (şirket haber sitesi) · tür: `company_pr` · yayın: 2026-10-12T13:14:40
  - Başlık: «Introducing Microsoft’s latest custom chip: Maia 300»
  - Bağlantı: https://news.microsoft.com/maia-2026/
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Maia 300, Microsoft’un bulut altyapısına etki edebilir. Eğer S1 doğruysa, bu işlem performansı artabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Introducing Microsoft’s latest custom chip: Maia 300»

### Koruma (Aşama 2)

**E37-I2** — koruma **ÇIKARDI** [`concept`]: Alıntının geldiği kaynakta (S1) karşılığı olmayan kavram içeriyor (performans/hız, bulut/altyapı); bu kavram başka bir kaynakta geçse bile bu kaynakla desteklenmediği için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E37-I2):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E37-I2, koruma):** Evet. Başlık yalnızca Maia 300 adlı özel çipin tanıtıldığını söylüyor. Bulut altyapısı ve performans etkisine dair kavramlar başlıkta yok; ayrıca ifade bozuk Türkçe içeriyor. Kaynakta olmayan kavram ve bozuk dil kuralları çıkarmayı destekliyor.

## Madde 2/13 — E15-I2

**Olay:** [regulator] #15 — SEC Coordinates with Global Financial Regulators to Raise Fraud Awareness During World Investor Week

Olay türü: `` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · U.S. Securities and Exchange Commission (SEC) · tür: `regulator` · yayın: 2026-10-05T12:47:36
  - Başlık: «SEC Coordinates with Global Financial Regulators to Raise Fraud Awareness During World Investor Week»
  - Bağlantı: https://www.sec.gov/newsroom/press-releases/2026-101-sec-coordinates-global-financial-regulators-raise-fraud-awareness-during-world-investor-week
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, yatırımcılar dolandırıcılıkla ilgili bilgilere erişebilir olabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «SEC Coordinates with Global Financial Regulators to Raise Fraud Awareness During World Investor Week»

### Koruma (Aşama 2)

**E15-I2** — koruma **ÇIKARDI** [`language`]: Terminoloji/dil denetimi: çekince yığma ('…abilir olabilir/olası') bozuk Türkçe.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E15-I2):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E15-I2, koruma):** Evet. Başlık dolandırıcılık farkındalığını artırma çalışmasını destekliyor; yatırımcıların bilgilere erişebileceği sonucu başlıkta açık değil. Erişebilir olabilir biçimi üst üste çekince içeriyor ve proje dil kuralına aykırı.

## Madde 3/13 — E8-I3

**Olay:** [primary_filing] #8 — NVIDIA Corp.: 8-K — Finansal sonuçlar

Olay türü: `earnings` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · SEC EDGAR · tür: `primary_filing` · yayın: 2026-08-27T00:21:19
  - Başlık: «NVIDIA Corp.: 8-K — Finansal sonuçlar»
  - Bağlantı: https://www.sec.gov/Archives/edgar/data/1045810/000104581026000073/nvda-20260826.htm
  - Sistem notu: «Form 8-K; kalemler: 2.02,9.01; raporlanan tarih: 2026-08-26»
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Finansal sonuçlar, piyasa değerlerinin değişebileceğini göstermektedir, bu da yatırımcıların stratejilerini değiştirebilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «NVIDIA Corp.: 8-K — Finansal sonuçlar»

### Koruma (Aşama 2)

**E8-I3** — koruma **ÇIKARDI** [`intent`]: niyet/amaç/strateji ifadesi var ama alıntıda amaç belirten bir dayanak yok; kaynakta açık dayanak olmadığı için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E8-I3):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E8-I3, koruma):** Evet. 8-K finansal sonuçları bildiriyor; başlık piyasa değerlerinin değiştiğini veya sonuçların yatırımcı stratejilerini değiştireceğini göstermiyor. İfade kaynakta dayanağı olmayan çıkarım ve neden-sonuç ilişkisi kuruyor.

## Madde 4/13 — E45-I3

**Olay:** [held-out] #45 — Apple announces the next generation of HomePod mini

Olay türü: `product_tech` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Apple Newsroom (şirket açıklamaları) · tür: `company_pr` · yayın: bilinmiyor
  - Başlık: «Apple announces the next generation of HomePod mini»
  - Bağlantı: https://www.apple.com/newsroom/2026/10/apple-announces-the-next-generation-of-homepod-mini/
  - Sistem notu: «Kaynak akışı yalnızca güncelleme zamanı (updated) veriyor: 2026-10-13T12:57:08.267Z; yayın tarihi akışta yok.»
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, yeni HomePod mini'nin piyasaya sürülmesi, Apple Inc.'nin ürün portföyüne yeni bir boyut eklemek olasıdır.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Apple announces the  next generation of HomePod mini»

### Koruma (Aşama 2)

**E45-I3** — koruma **ÇIKARDI** [`language`]: Terminoloji/dil denetimi: '… artırmak olasıdır' bozuk Türkçe (doğrusu: '… artırması olasıdır').
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E45-I3):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E45-I3, koruma):** Evet. Yeni HomePod mini duyurusu başlıkla destekleniyor, ancak portföye yeni boyut ekleme sonucu çıkarım. Ayrıca boyut eklemek olasıdır ifadesi bozuk; proje dil kuralı tek başına da çıkarmayı haklı kılıyor.

## Madde 5/13 — E27-I3

**Olay:** [held-out] #27 — From Earth to Orbit, France’s Ecosystem Delivers Agentic Computing at Scale With NVIDIA

Olay türü: `` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · NVIDIA Newsroom (şirket açıklamaları) · tür: `company_pr` · yayın: 2026-10-13T05:00:31
  - Başlık: «From Earth to Orbit, France’s Ecosystem Delivers Agentic Computing at Scale With NVIDIA»
  - Bağlantı: https://blogs.nvidia.com/blog/france-ecosystem-agentic-computing/
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, NVIDIA'nın bu ekosistemle birlikte agentic computing'in ölçeklenebilmesi, bu teknolojinin daha fazla uygulama alanı bulması olasıdır.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «From Earth to, France’s Ecosystem Delivers Agentic Computing at Scale With NVIDIA»

### Koruma (Aşama 2)

**E27-I3** — koruma **ÇIKARDI** [`evidence`]: Yorumun dayanak olarak gösterdiği alıntı (veya alıntı yok) gösterilen kaynakta kelimesi kelimesine bulunamadı; kaynakla desteklenemediği için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E27-I3):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E27-I3, koruma):** Evet. Gösterilen alıntı kaynak başlığıyla kelimesi kelimesine aynı değil; başlıkta From Earth to Orbit bulunurken alıntı bunu eksik veriyor. Alıntının birebir bulunması kuralı gereği çıkarılması doğru.

## Madde 6/13 — E34-I1

**Olay:** [held-out] #34 — Simulating student learning for better AI tutoring

Olay türü: `` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Microsoft Source (şirket haber sitesi) · tür: `company_pr` · yayın: 2026-10-12T17:47:28
  - Başlık: «Simulating student learning for better AI tutoring»
  - Bağlantı: https://www.microsoft.com/en-us/research/blog/simulating-student-learning-for-better-ai-tutoring/
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, AI eğitmenlerinin etkinliği artabilir olası.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Simulating student learning for better AI tutoring»

### Koruma (Aşama 2)

**E34-I1** — koruma **ÇIKARDI** [`language`]: Terminoloji/dil denetimi: çekince yığma ('…abilir olabilir/olası') bozuk Türkçe.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E34-I1):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E34-I1, koruma):** Evet. Başlık daha iyi AI eğitimi amacıyla öğrenci öğrenimini simüle etmeyi söylüyor; eğitmen etkinliğinin artacağını kanıtlamıyor. Artabilir olası biçimi ayrıca bozuk ve yığılmış çekince içeriyor.

## Madde 7/13 — E38-I2

**Olay:** [company_pr] #38 — Developing Gemini 4 Argon responsibly and safely

Olay türü: `` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Google blog (şirket blogu; Alphabet yatırımcı duyurusu DEĞİL) · tür: `company_pr` · yayın: 2026-10-13T18:00:00
  - Başlık: «Developing Gemini 4 Argon responsibly and safely»
  - Bağlantı: https://blog.google/innovation-and-ai/technology/safety-security/gemini-4-model-safety-security/
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, Gemini 4 Argon'un geliştirilmesi, kullanıcıların veri güvenliği ve etik kullanım konularında daha fazla dikkat çekebilir olabilir. Bu, şirketin etik standartları ve kullanıcı güveni açısından etkileyebilir olabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Developing Gemini 4 Argon responsibly and safely»

### Koruma (Aşama 2)

**E38-I2** — koruma **ÇIKARDI** [`language`]: Terminoloji/dil denetimi: çekince yığma ('…abilir olabilir/olası') bozuk Türkçe.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E38-I2):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E38-I2, koruma):** Evet. Başlık güvenli ve sorumlu geliştirmeden söz ediyor, ancak kullanıcı verisi güvenliği, etik standartlar, kullanıcı güveni ve bunlara etkiler başlıkta belirtilmiyor. İfade hem desteklenmeyen kavram/ilişki ekliyor hem de çekinceleri bozuk biçimde yığıyor.

## Madde 8/13 — E16-I2

**Olay:** [regulator] #16 — SEC Proposal Would Address How Investment Advisers and Funds Can Custody Crypto Assets Under the Federal Securities Laws

Olay türü: `legal_regulatory` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · U.S. Securities and Exchange Commission (SEC) · tür: `regulator` · yayın: 2026-10-01T16:16:07
  - Başlık: «SEC Proposal Would Address How Investment Advisers and Funds Can Custody Crypto Assets Under the Federal Securities Laws»
  - Bağlantı: https://www.sec.gov/newsroom/press-releases/2026-100-sec-proposal-would-address-how-investment-advisers-funds-can-custody-crypto-assets-under-federal
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, kripto varlıkların saklanmasıyla ilgili düzenlemeler, yatırım danışmanları ve fonların faaliyetlerini etkileyebilir olabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «SEC Proposal Would Address How Investment Advisers and Funds Can Custody Crypto Assets Under the联邦证券»

### Koruma (Aşama 2)

**E16-I2** — koruma **ÇIKARDI** [`evidence`]: Yorumun dayanak olarak gösterdiği alıntı (veya alıntı yok) gösterilen kaynakta kelimesi kelimesine bulunamadı; kaynakla desteklenemediği için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E16-I2):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E16-I2, koruma):** Evet. Gösterilen alıntıda kaynak başlığında olmayan Çince karakterler ve değiştirilmiş bir son bölüm var; kelimesi kelimesine alıntı kuralı ihlal ediliyor. Şirket faaliyetlerine etki iddiası da başlıkta açık değil; ifade ayrıca yığılmış çekince içeriyor.

## Madde 9/13 — E17-I3

**Olay:** [regulator] #17 — Minutes of the Federal Open Market Committee, September 15-16, 2026

Olay türü: `macro_policy` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Board of Governors of the Federal Reserve System · tür: `regulator` · yayın: 2026-10-07T18:00:00
  - Başlık: «Minutes of the Federal Open Market Committee, September 15-16, 2026»
  - Bağlantı: https://www.federalreserve.gov/newsevents/pressreleases/monetary20261007a.htm
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, tutanaklar, ABD'nin ekonomik büyüme ve enflasyon hedeflerini belirlemek için kullanılan mekanizmaları açıklamak olabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Minutes of the Federal Open Market Committee, September 15-16, 2026»

### Koruma (Aşama 2)

**E17-I3** — koruma **ÇIKARDI** [`intent`]: niyet/amaç/strateji ifadesi var ama alıntıda amaç belirten bir dayanak yok; kaynakta açık dayanak olmadığı için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E17-I3):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E17-I3, koruma):** Evet. Başlık yalnızca FOMC tutanaklarının tarihini ve belgenin türünü gösteriyor. Tutanakların ABD büyüme ve enflasyon hedeflerini belirleme mekanizmalarını açıkladığı iddiası belge içeriğine dair, başlıktan doğrulanamayan bir ayrıntı. Başlık ötesi içerik kuralı nedeniyle çıkarılması doğru.

## Madde 10/13 — E4-I1

**Olay:** [demo] #4 — [DEMO] Örnek enflasyon verisi beklentilerin üzerinde açıklandı

Olay türü: `economic_data` · gerçek/DEMO: **DEMO (kurgusal)** · destek düzeyi: limited

### Kaynaklar

- **S1** · Demo İstatistik Kurumu · tür: `regulator` · yayın: 2026-10-08T20:00:21.298015
  - Başlık: «başlık yok»
  - Bağlantı: https://example.com/demo/enflasyon-resmi
  - Yayıncı açıklaması: «Aylık tüketici fiyat verisi yayımlandı.»
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, ABD'de tüketici fiyat verisi beklentilerin üzerinde açıklandığı için piyasa katılımcıları bu durumun ekonomik büyüme hızını etkileyebileceğini düşünebilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Aylık tüketici fiyat verisi yayımlandı.»

### Koruma (Aşama 2)

**E4-I1** — koruma **ÇIKARDI** [`concept`]: Alıntının geldiği kaynakta (S1) karşılığı olmayan kavram içeriyor (beklentiye göre sonuç); bu kavram başka bir kaynakta geçse bile bu kaynakla desteklenmediği için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E4-I1):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E4-I1, koruma):** Evet. Yayıncı açıklaması yalnızca aylık tüketici fiyat verisinin yayımlandığını söylüyor. Verinin ABD'de beklentileri aştığı bilgisi açıklamada yok; beklentiye göre sonuç kuralı ihlal ediliyor.

## Madde 11/13 — E3-I2

**Olay:** [demo] #3 — [DEMO] Örnek Petrol rafinerisinde arıza nedeniyle üretim durdu

Olay türü: `accident` · gerçek/DEMO: **DEMO (kurgusal)** · destek düzeyi: adequate

### Kaynaklar

- **S1** · Demo Enerji Haber · tür: `news` · yayın: 2026-10-09T20:00:21.298015
  - Başlık: «başlık yok»
  - Bağlantı: https://example.com/demo/rafineri-1
  - Yayıncı açıklaması: «Arıza sonrası üretimin durduğu bildirildi.»
- **S2** · Demo Bölge Gazetesi · tür: `news` · yayın: 2026-10-10T00:48:21.298015
  - Başlık: «başlık yok»
  - Bağlantı: https://example.com/demo/rafineri-2
  - Yayıncı açıklaması: «Yerel yetkililer duman gözlemlendiğini söyledi.»
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Rafineri arızası, üretim sürecindeki kritik ekipmanların çalışmadığı için üretim kapasitesinin düşmesi olasıdır.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Arıza sonrası üretimin durduğu bildirildi.»

### Koruma (Aşama 2)

**E3-I2** — koruma **ÇIKARDI** [`intent`]: açıklayıcı neden-sonuç ifadesi var ama alıntıda neden belirten bir dayanak yok (zamansal sıra 'sonrası/after' neden sayılmaz); kaynakta açık dayanak olmadığı için çıkarıldı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E3-I2):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E3-I2, koruma):** Evet. Kaynak arıza sonrasında üretimin durduğunu bildiriyor; kritik ekipmanların çalışmadığını söylemiyor. Zaman sırası tek başına neden göstermez ve ifade kaynakta olmayan neden-sonuç ayrıntısı ekliyor.

## Madde 12/13 — E5-I1

**Olay:** [demo] #5 — [DEMO] Yeni yarı iletken ihracat kısıtı iddiası tartışmalı

Olay türü: `trade_tension` · gerçek/DEMO: **DEMO (kurgusal)** · destek düzeyi: limited

### Kaynaklar

- **S1** · Demo Kaynaklı Haber · tür: `news` · yayın: 2026-10-12T20:00:21.298015
  - Başlık: «başlık yok»
  - Bağlantı: https://example.com/demo/ihracat-iddia
  - Yayıncı açıklaması: «Yeni kısıtın hazırlandığı öne sürüldü.»
- **S2** · Demo Bakanlık Sözcüsü · tür: `regulator` · yayın: 2026-10-13T08:00:21.298015 · **ÇELİŞİYOR**
  - Başlık: «başlık yok»
  - Bağlantı: https://example.com/demo/ihracat-yalanlama
  - Yayıncı açıklaması: «Böyle bir kısıt planlanmadığı belirtildi.»
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Eğer S1 doğruysa, ABD'nin yarı iletken ihracatına yönelik yeni kısıtların hazırlanabileceği iddiası, Demo Çip A.Ş. ve Örnek Bulut Ltd. için yasal risklerin artabileceği olası.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Yeni kısıtın hazırlandığı öne sürüldü.»

### Koruma (Aşama 2)

**E5-I1** — koruma **ÇIKARDI** [`language`]: Terminoloji/dil denetimi: cümle 'olası' ile bitiyor (yüklemsiz) bozuk Türkçe.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E5-I1):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [x] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E5-I1, koruma):** Evet. S1 yalnızca bir kısıt hazırlığı iddiasını aktarıyor, S2 ise planlanmadığını belirterek çelişiyor. Şirketlerin hukuki riskinin artacağına dair dayanak yok. Ayrıca artabileceği olası bozuk Türkçe; çıkarma birden fazla mevcut kuralla destekleniyor.

## Madde 13/13 — E42-I1

**Olay:** [company_pr] #42 — Gemini 4 Argon is now available for developers.

Olay türü: `product_tech` · gerçek/DEMO: gerçek kayıt · destek düzeyi: limited

### Kaynaklar

- **S1** · Google blog (şirket blogu; Alphabet yatırımcı duyurusu DEĞİL) · tür: `company_pr` · yayın: 2026-10-13T16:00:00
  - Başlık: «Gemini 4 Argon is now available for developers.»
  - Bağlantı: https://blog.google/innovation-and-ai/technology/developers-tools/build-with-gemini-4-argon/
  - Yayıncı açıklaması / sistem notu: yok
- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.

### Model ifadesi

- **Modelin ifadesi:** Gemini 4 Argon'nun geliştiricilere sunulması, yazılım sektöründe yeni teknolojik gelişmelerin olası etkilerini gösteriyor olabilir.
- Modelin gösterdiği kaynak(lar): S1 · modelin dayanak alıntısı: «Gemini 4 Argon is now available for developers.»

### Koruma (Aşama 2)

**E42-I1** — koruma **ÇIKARDI** [`inference`]: kesin çıkarım fiili ('gösteriyor'): kaynaklar bunu göstermiyor, yorum kesin bir yargıya dönüşüyor; yorumlar 'olabilir/olası' gibi çekinceli olmalı.
- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_

**Koruma kararı (E42-I1):** Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu? [ ] Evet, kurallara göre çıkarılması doğruydu   [x] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim

**Not (E42-I1, koruma):** Hayır. Bu kayıtta tetiklenen tek kural inference: INFER_DEF, gösteriyor sözcüğünü yakalıyor ama sonraki olabilir kipini kapsam hesabına katmıyor. Bu ifade bu nedenle çekincesiz kesin yargı değil; mevcut manuel etiket de gösteriyor olabilir kipini çekinceli saymış. Argon'nun yazımı hatalı olsa da mevcut language guard bunu yakalamamış; bu nedenle bu çıkarma kararını sonradan başka bir kurala dayandırmıyorum. Bu örnekte inference kuralı fazla geniş çalışmış.

