# Yol Haritası

> **Güncel açık maddeler (2026-12-02 temizliği).** Aşağıdaki bölümler tarihsel kayıttır; işaretler gerçek duruma göre güncellendi,
> geçmiş notlar silinmedi. `[~]` = kısmen / başka yolla karşılandı / sonraki sürümlerle geçersizleşti.
>
> **Kullanıcı kararı / eylemi bekleyen**
> - ~~Ollama model konumu~~ — 2026-12-03: kullanıcı `OLLAMA_MODELS=D:\OllamaModels` ayarladı; uygulamanın kendi `serve` süreci `qwen3:8b` modelini görüyor (elle başlatma gerekmiyor).
> - Senate PTR: kurulun kaydedeceği HTML dosyaları / resmî e-posta yanıtı (M6.1 buna bağlı). 2026-12-03: yanıt henüz gelmedi.
> - Git geçmişi: `5f0562e` ölçüm dosyaları #327'nin Alpaca başlığını içeriyor (silmek geçmişi yeniden yazar).
> - Alpaca zamanlanmış toplama (`ALPACA_NEWS_ENABLED=false`, kurul kararıyla kapalı); Finnhub/GNews düzenli çalıştırma; composer bayrağı (`ANALYSIS_COMPOSE_ENABLED`, kapalı).
>
> **Veri kaynakları**
> - Bağımsız editoryal (özgün muhabirlik) haber kaynağı hâlâ yok; GNews, Finnhub ve Alpaca toplayıcıdır (`news_aggregated`). M10.28: NYT API, BBC, CNBC, SCMP elendi. M10.29: NPR adaptörü (`npr`) yazıldı, kurul kararıyla zamanlanmış toplamaya açık (M10.36). Sınırlama: şirket anmayan makro/enerji başlıkları sınıflandırılmadığı için atlanıyor.
> - ~~EIA kalan seriler~~ (M10.14); ~~AMD/Google şartları~~ (M10.15); ~~GDELT~~ (M10.17: 4. deneme de 429, kapalı kalır). Alphabet: resmî akış yok; Amazon: kurul kararıyla eklenmedi (Conditions of Use robotları lisans dışında bırakıyor) (M10.16).
> - ~~`official_rss` alt akış uyarıları~~ (M10.13) ve eşzamanlı çalıştırma kilidi (M10.12) yapıldı.
>
> **Kongre**
> - M10.31: "İlk 10 üye" (işlem sonrası 90 gün hareketi, SPY'ye göre; kâr değil). Fiyat önbelleği günde bir artımlı güncelleniyor. M10.32: House 2016–2025 indirildi; 2022–2025 ayrıştırıldı, fiyatlar SIP. M10.32b: eski PDF biçimi ayrıştırıldı (2018–2022; kodsuz satırlar kurul kararıyla alınmadı, 2016–2017'den işlem yok). Açık: Senato; taranmış belgeler (OCR yok).
>
> **Analiz / AI**
> - Bağımsız insan incelemesi ve altın küme ölçümü: M10.26'da `#/review` ekranı ve `human_labels` tablosu hazır; **etiketleme kullanıcıda** (64 öğe). ~~Korumanın çıkardığı metin kayıtta 120 karaktere kesiliyor~~ (M10.27: yeni analizlerde tam metin; eski 9 ifade kesik kalır).
> - Tahmin kalitesi 8B model + başlık/kısa özetle sınırlı; Alpaca dışı kaynaklarda özet yok. M10.30: tahminler artık vadesinde fiyatla ölçülüyor (`#/predictions`); örneklem çok küçük; zamanlanmış görev günde bir çalıştırıyor. M10.47 (2026-12-15): 8 kayıt, 5 sonuçlandı (bağımsız ölçüm 3), 2 bekliyor (vade 2027-01-03/06), 1 izlenemez.
> - ~~Dil koruması iki kalıbı kaçırıyor~~ (M10.23'te eklendi). Kalan: 10 olayın 3'ü yorumsuz; 8B modelin Türkçe yazımı darboğaz.
> - ~~M10.20: #130/#151'de tüm yorumların çıkarılması~~ (M10.21: model uzun alıntı yazıyor; korumalar doğru, darboğaz 8B model kalitesi).
> - İddia düzeyinde doğrulama: M10.18 (atıf yapılan kaynaklara göre durum) ve M10.19 (atıf yapılan kaynağın başlık/özetine karşı sayı-ad kontrolü) yapıldı. Kalan: anlam düzeyinde destek kontrolü (tam metin veya izinli daha uzun özet gerekir).
>
> **Ürün**
> - ~~Birleştirme önerilerinin incelenmesi~~ (2026-12-03: kurul ve CEO tüm önerileri karara bağladı; yalnız sahipsiz S64 ve S73 bekliyor).
> - EIA göstergeleri için olaya terfi kuralı (beklenti verisi gerekir). ~~Revizyon bildirimi~~ (M10.25: haftalık raporda son 7 günün revizyon bandı).

## M0 — Depoyu inceleme ve mimari

- [x] Mevcut repo, çalışma ortamı ve Git durumunu incele (depo boştu, Git yok).
- [ ] Veri kaynaklarının erişim, lisans, fiyat ve hız limitlerini doğrula.
- [x] Mimariyi ve kurulum adımlarını belgele.

## M1 — İlk çalışan dikey dilim

- [x] FastAPI health endpoint'i ve olay API'si.
- [x] Olay ve kaynak veri modelleri.
- [x] Açıkça DEMO etiketlenmiş örnek veriler.
- [x] React olay listesi ve detay ekranı.
- [x] Temel otomatik testler.
- [x] Yerel çalıştırma rehberi.

## M2 — Haftalık Piyasa Raporu (tamamlandı, 2026-10-12)

- [x] Teknoloji, enerji ve makro/jeopolitik kategorileri (M1'de eklendi).
- [x] Açıklanabilir önem puanı (M1'de eklendi; girdiler hâlâ demo verisinde elle).
- [x] Kısa haftalık yönetici özeti (şablon metin; AI üretimi M3'e kalıyor). Filtreli görünümde filtreye göre üretilir.
- [x] Aynı olaya ait haberleri gruplama: `grouping.py` (kural motoru) + `grouping_service.py` (idempotent uygulama). Henüz canlı akışa bağlı değil; M4'te adapter çıktısı bu modüle verilecek.
- [x] Tarih aralığı, şirket ve önem seviyesi filtreleri (+ kategori, + başlık araması); birlikte çalışır, API ve arayüzde tutarlı.
- [x] Belirsiz eşleşmeleri insan onayıyla birleştirme arayüzü — M10.10: `#/merges`, onay/ret API'si.

## M2.5 — Canlı veri kaynakları (kod tamamlandı; SEC EDGAR ve EIA `WCESTUS1` canlı doğrulandı — 2026-10-12)

- [x] Kaynakları resmî dokümanlardan incele ve `docs/DATA_SOURCES.md` yaz.
- [x] Bağımsız adaptörler: SEC EDGAR, EIA, Alpha Vantage (opsiyonel), GDELT (opsiyonel, varsayılan kapalı).
- [x] Ortak iç şema (`ArticleCandidate`), ham kayıt tablosu (`raw_records`), mevcut gruplama/doğrulama katmanından geçiş.
- [x] Güvenli HTTP katmanı: zaman aşımı, sınırlı yeniden deneme, 429/`Retry-After`, sır temizleme.
- [x] Sağlayıcı yalıtımı, anahtarsız devre dışı kalma, en az-aralık kota koruması, idempotentlik.
- [x] CLI (`python -m app.ingestion`), `GET /api/sources/status`, arayüzde Canlı/DEMO filtresi ve kaynak paneli.
- [x] Mock HTTP birim/entegrasyon testleri; ağ testleri `-m network` ile ayrı.
- [x] SEC EDGAR gerçek `SEC_USER_AGENT` ile canlı çalıştırıldı (NVDA, 3 bildirim): ham kayıt → normalize → olay → arayüz, tekrar çalıştırmada kopya yok (2026-10-12).
- [x] EIA gerçek anahtarla canlı çalıştırıldı (2026-10-12): rota `petroleum/stoc/wstk` ve seri `WCESTUS1` doğrulandı, 3 gösterge kaydedildi, yeniden çalıştırmada kopya yok. Diğer seriler (`WGTSTUS1`, `WDISTUS1`, doğal gaz) henüz doğrulanmadı.
- [ ] EIA'da kalan seriler: her biri için önce facet listesinde varlık kontrolü, sonra tek istek.
- [x] Alpha Vantage NEWS_SENTIMENT'in ücretsiz anahtarla erişilebilirliğini doğrula. (M3.0: denendi, premium kapılı — çalışmıyor.)
- [ ] GDELT başarılı `ArtList` yanıtı al ve alan adlarını doğrula (429 gözlendi; M3.1'de tek istek yine 429, tekrar denenmedi).

## M2.6 — Kod incelemesi düzeltmeleri (tamamlandı, 2026-10-12)

- [x] P0-1 `canonical_url`: yalnızca bilinen izleme parametreleri (`utm_*`, `fbclid`, `gclid`…) silinir; bilinmeyenler korunur.
- [x] P0-2 Sağlayıcı durumu: `ok` / `partial` / `error` ayrımı; yalnızca `ok` 15 dk önbelleği tetikler.
- [x] P0-3 Doğrulama: belge varlığı ≠ iddia doğrulaması; kural eşleşmeli kaynak doğrulamayı yükseltmez; etiket "Resmî belge mevcut".
- [x] P0-4 Tarihler: tarih-only değerlerde sahte saat yok; bilinmeyen yayın tarihi "mevcut değil"; alınma zamanı yayın diye sunulmaz.
- [x] P0-5 Kayıt türleri: `event` / `document` / `indicator`; 10-K/10-Q/6-K/20-F ve yalnızca-9.01 8-K belge, EIA gösterge; varsayılan liste yalnızca olay.
- [x] P1-6 EIA değişimi `period` sırasına göre hesaplanır (artan/azalan/karışık test edildi).
- [x] P1-7 SEC kalem etiketleri (9.01 dahil), çoklu kalem claim'de korunur.
- [x] P1-8 Log/kayıt temizliği: beklenmeyen istisna metinleri ve anahtarlı URL'ler loga/DB'ye girmez.
- [x] P1-9 Alpha Vantage/GDELT şirket eşleştirmesi muhafazakâr; belirsizse olaya bağlanmaz.
- [ ] Açık: EIA göstergeleri için olaya terfi kuralı (beklenti/konsensüs verisi gerekir) — bilinçli olarak yok.
- [~] İddia düzeyinde doğrulama: M10.18 (atıf yapılan kaynaklara göre durum) + M10.19 (sayı/ad metin kontrolü); anlam düzeyinde destek kontrolü açık.
- [x] ~~Açık: haber olaylarında `event_date` yayın/ilk görülme tarihine düşüyor ve bu API'de ayrıca işaretlenmiyor.~~ M10.9: API `event_date_basis`; arayüz "Olay tarihi: kaynakta yok".

## M2.7 — EIA veri revizyonları ve geçmiş değer takibi (tamamlandı, 2026-10-13)

- [x] `indicator_observations` (seri+dönem güncel durumu, ilk alınma, son kontrol) ve `indicator_revisions` (değer/birim geçmişi) tabloları; mevcut tablolar değişmedi.
- [x] Revizyon tespiti: `Decimal` karşılaştırma, birim değişimi ayrı veri kalitesi durumu, eksik değer/birim uydurulmaz, hata/boş yanıtta hiçbir şey silinmez/ezilmez, aynı yanıt tekrarında yinelenen revizyon yok.
- [x] Türetilmiş haftalık değişim ayrı alan (güncel değerlerle); ilk alınan olay özeti anlık görüntü olarak korunur.
- [x] Mevcut 3 EIA kaydı ham kayıtlardan ağsız olarak geriye dönük dolduruldu (ilk alınma zamanı korundu).
- [x] Arayüz: gösterge detayında "Veri revizyonu" bölümü, revizyon yoksa sade mesaj, birim değişiminde kalite uyarısı, listede "Revize edildi (N)" rozeti.
- [ ] Açık: gerçek bir EIA revizyonu henüz gözlenmedi (canlı veri değişmedi); yolu mock testlerle ve veritabanı kopyası üzerinde yapay revizyonla doğrulandı.
- [~] EIA revizyonun yayın zamanını vermiyor; yalnızca tespit zamanı var. Revizyon bildirimi M10.25'te eklendi (haftalık raporda uyarı bandı).
- [ ] Açık: aynı mantık SEC/haber kayıtlarına uygulanmadı (yalnızca EIA göstergeleri).

## M3.0 — Ücretsiz haber kaynağı araştırması ve canlı doğrulama (tamamlandı, 2026-10-13)

- [x] Alpha Vantage `NEWS_SENTIMENT` ücretsiz anahtarla denendi (1 istek): **premium kapılı, çalışmıyor**; ToS: ücretsiz anahtar yalnızca kişisel/ticari olmayan kullanım.
- [x] Alternatifler resmî belgelerden değerlendirildi (GDELT, SEC/Fed RSS, şirket IR, yayıncı akışları); karşılaştırma tablosu `DATA_SOURCES.md`'de.
- [x] `official_rss` adaptörü: SEC basın bültenleri + Federal Reserve duyuruları; canlı doğrulandı (13 gerçek duyuru, tarih ve bağlantı doğrulandı, tekrar yok), arayüze ulaştı.
- [ ] **Açık: ücretsiz editoryal (şirket) haber kaynağı bulunamadı.** Adaylar: GDELT (resmî limit yok, 429 gözlendi, yayın tarihi doğrulanmadı), yayıncı RSS/API (Guardian vb. — kullanıcı anahtarı gerekir), şirket IR/dağıtıcı RSS'leri (şart başına inceleme).
- [x] ~~Açık: resmî duyuruların türünü/önemini ayıran sınıflandırma~~ — M10.24: SEC/Fed duyuruları 7 türe ayrılıyor, önem girdileri türe göre.
- [ ] Açık: `OFFICIAL_RSS_ENABLED=true` kullanıcı kararı; zamanlayıcı yok.

## M3.1 — GDELT kontrollü deneme ve şirket IR kaynakları (tamamlandı, 2026-10-13)

- [x] GDELT: resmî doküman yeniden okundu; tek sınırlı canlı istek → **HTTP 429** (düz metin), makale yok; tekrar denenmedi. GDELT bu ortamdan kullanılamıyor; varsayılan kapalı.
- [x] Şirket IR/basın kaynakları araştırıldı (NVIDIA, AMD, Microsoft, Alphabet/Google, Amazon, Apple); 5 resmî RSS/Atom akışı doğrulandı ve işlendi (23 duyuru); Amazon IR ve Alphabet IR için RSS bulunamadı → HTML kazıma uygulanmadı.
- [x] Yapılandırılabilir akış kayıt defteri (`official_rss.FEEDS`, `OFFICIAL_RSS_FEED_KEYS`), `company_pr` kaynak türü (doğrulama yükseltmez), Crawl-delay saygısı, Atom `updated`-only tarih ele alma.
- [x] Kural tabanlı başlık sınıflandırması (rutin ilan ↔ önemli olay ↔ açık bırakılan); rutin ilanlar `kind=document`.
- [x] Gruplama hatası düzeltildi (zaman damgası rakamları sahte "ortak sayı" üretiyordu).
- [ ] Açık: **ücretsiz editoryal (bağımsız) haber kaynağı hâlâ yok.** Şirket akışları şirketin kendi açıklamasıdır. Kalan adaylar: yayıncı API'si (kullanıcının alacağı ücretsiz anahtarla, ör. The Guardian Open Platform; şartlar önce okunur), premium Alpha Vantage.
- [ ] Açık: AMD ve Google kullanım şartları okunamadı; hiçbir şirket RSS için otomasyon izni/limit yayımlamıyor.
- [ ] Açık: Alphabet IR / Amazon IR (HTML-only), Amazon için başka resmî kanal araştırması.

## M3.2 — Bağımsız editoryal kaynak araştırması ve duyuru sınıflandırması (tamamlandı, 2026-10-13)

- [x] The Guardian Open Platform resmî şartlarıyla değerlendirildi → **uygun değil** (otomatik araç/veri toplama yasağı, 24 saat saklama); uygulanmadı. Finnhub değerlendirildi → adaptör yazıldı (`news_aggregated`, mock testli).
- [x] Kural tabanlı konu sınıflandırması (9 kategori, rutin kurallar önce, belirsiz → sınıflandırılmamış + gerekçe), puan ≠ kategori, rutin duyurular olay listesinden çıktı.
- [x] Kaynak aileleri/bağımsızlık kuralları; şirket duyurusu ↔ haber yalnızca **ilişkilendirme önerisi**; arayüzde öneri bölümü.
- [x] Canlı kayıtlar yeniden sınıflandırıldı (`reclassify`, kuru çalıştırma varsayılan, yedekli, kayıt silinmedi).
- [x] ~~Açık: Finnhub anahtarı kullanıcıda; canlı doğrulama yapılmadı.~~ M3.4'te canlı doğrulandı (HTTP 200). AI analizi sonradan yerel modelle başlatıldı (M3.5, M10); otomatik AI üretimi hâlâ yok.
- [ ] Açık (M3.2 anındaki durum): NewsAPI / GNews / NYT değerlendirilmemişti. **Sonra:** GNews M4'te (2026-11-17) isteğe bağlı toplayıcı olarak eklendi (varsayılan kapalı, `news_aggregated`, bağımsız teyit sayılmaz); NewsAPI.org ve NYT M4-1c'de (2026-11-27) yalnızca belge olarak incelendi (NYT şartları okunamadı), entegre edilmedi. Sınıflandırma yalnızca İngilizce başlık; öneri onay/ret arayüzü yok.

## M3.9 — Kapalı kalıplı etki cümlesi ve Ollama-7 (2026-11-17)

- [x] `effect_target`/`effect_direction`/`composed` alanları, şema 3, istem `ollama-7`; composer `ANALYSIS_COMPOSE_ENABLED` bayrağı arkasında, **varsayılan kapalı** (kapalıyken model metni aynen saklanır; cache anahtarı yalnızca açıkken ayrışır).
- [x] Ollama-7 yerel değerlendirmesi çalıştırıldı (32 model çağrısı); ham çıktılar ve composer kapalı yeniden denetim görünümü `docs/eval/v3_ollama7*/` (etiket/metrik yok).
- [~] **Açık:** Ollama-7 çıktılarının etiketlenmesi ve E5/E6 ölçümü (henüz performans metriği yok). Geçersizleşti: istem `ollama-12`'ye ilerledi; güncel ölçüm M10.2–M10.4 (`docs/eval/m102`, yerel `m103/m104`).
- [~] **Açık:** Ollama-6 → Ollama-7 çıkarma artışının (ana: nihai yorum 34→23, çıkarılan 41→54) nedeninin ayrıştırılması; tek koşuyla kesin sonuç çıkarılamaz. Geçersizleşti (istem sürümü ilerledi).
- [ ] **Açık:** Composer'ın açılma kararı (deneysel; alıntıda hedefin geçmesi etki ilişkisini kanıtlamaz). Etiketleme sonrası yeniden karar.
- [x] Tam backend paketi yeniden çalıştırıldı (2026-11-17, o tarihteki kapsam: 737 geçti, 7 seçilmedi — güncel sayı için M4 sağlamlaştırma bölümüne bakın; hedefli `test_analysis.py` koşusunda görülen TestClient/Windows asyncio self-pipe takılması tam pakette görülmedi).

## M3.8 — Koruma iyileştirmeleri ve bağımsız inceleme hazırlığı (2026-10-17)

- [x] Alıntı–kaynak bağı (`evidence_ref`), anlamsal çıkarım korumaları, başlık-sınırlı/spekülatif işaret, bilinmeyen kapsamı, finans terimi, yanlış pozitif düzeltmeleri; her koruma için TP/FN/FP ölçümü (`guard_report.md`).
- [x] Bağımsız insan inceleme sayfaları (`docs/eval/v2/human_review_M3.7.md`, `docs/eval/v3/human_review_M3.8.md`; Claude etiketleri yok).
- [x] Ollama model konumu teşhisi (kök neden: uygulama ayarı > ortam değişkeni). Çözüm uygulanmadı.
- [ ] **Hedef: ciddi hata 0 — ilk geçişte KARŞILANMADI (3); düzeltmeli korumayla 0 ama bağımsız değil.** Bozuk Türkçe 10, tekrarlanabilirlik zayıf.
- [ ] Açık: bağımsız insan incelemesi, Ollama model konumu (onay), kapalı kalıplı yorum üretimi, ikinci model (indirme onayı), haftalık rapora bağlama YOK.

## M3.7 — Düzeltmeler ve yeniden değerlendirme (2026-10-16)

- [x] P0–P3 düzeltmeleri (alıntı zorunluluğu, yüksek riskli kavram koruması, kodla bilinmeyen/karşı argüman, katı çekince, terim sözlüğü, `generic` işareti) ve her biri için regresyon testi (`test_m37_fixes.py`).
- [x] Aynı 24 olay/tanımlarla yeniden ölçüm (`docs/eval/v2/`): ciddi hata 26→2; held-out 8 olay.
- [ ] **Başarısız hedef: E4 (dayanaksız nedensellik/niyet) = 2, hedef 0.** Türkçe kalitesi kötüleşti, model yorumları %40 azaldı, tekrarlanabilirlik zayıf.
- [ ] Açık: kalıp tabanlı yorum üretimi (serbest cümle yerine), alıntıdaki kaynağa bağlı kavram denetimi, bağımsız insan incelemesi, Ollama model konumu kararı, ikinci model (onay bekler). Haftalık rapora bağlama yok.

## M3.6 — Qwen3-8B kalite değerlendirmesi (2026-10-15)

- [x] Tekrarlanabilir değerlendirme betiği (`backend/scripts/eval_quality.py`), 24 olaylık katmanlı test kümesi, mock karşılaştırması, 8 hata türü, insan-incelemeye uygun yan yana sayfa.
- [x] Başarısızlık/güvenlik testleri (mock): kaynak yok, çelişki, yalnızca başlık, uydurma isim/rakam, geçersiz/eksik JSON, Ollama kapalı/model yok.
- [x] Sonuç: Qwen3-8B **koşullu yeterli** (taslak yorum yardımcısı), güvenilir analiz/rapor için yetersiz (ciddi hatasız olay %38; uydurma "tutuklanma" örneği).
- [ ] Açık: öncelikli düzeltmeler (bilinmeyen gerekçesi kodda, kodla karşı argüman, çekincesiz yargı tersine çevirme, terim sözlüğü, çelişki girdisi, uydurma-eylem koruması) ve aynı betikle yeniden ölçüm; ikinci model karşılaştırması (indirme onayı); bağımsız insan incelemesi; gerçek bağımsız haber olayı olmadığından haber senaryoları yalnızca DEMO.

## M3.5 — Yerel model (Ollama + Qwen3-8B) entegrasyonu (2026-10-15)

- [x] Ollama 0.40.4 resmî kurulum; `D:\OllamaModels`; Qwen3-8B (Apache-2.0, 5,2 GB); Vulkan/RX 6700 XT %100 GPU (log + `ollama ps` + VRAM + 48–62 tok/sn).
- [x] `OllamaProvider`: yalnızca 127.0.0.1, JSON-şema çıktısı, yeniden deneme yok, hata sınıfları, başarısız analiz önbelleğe yazılmaz.
- [x] Olgular koddan (modelden değil); sayı/özel isim/çekincesiz yargı korumaları; Mock/DEMO korundu; sağlayıcı seçici + yüklenme/hata/model etiketi.
- [x] Testler: 484 backend + 58 frontend (ağsız) ve ayrı gerçek yerel model testi (`-m local_model`).
- [ ] **Doğrulanmadı:** Windows yeniden başlatma sonrası Ollama otomatik başlatma (tepsi uygulaması bir kez sunucuyu başlatamadı). 2026-12-01/02: uygulama açılışta model klasörü olarak `C:\Users\Alf\.ollama\models` (boş) kullanıyor; kalıcı çözüm uygulama ayarı (kullanıcı).
- [ ] Açık: istem/model kalite ölçümü (altın küme), ikinci model karşılaştırması (VRAM payı dar), bağlam artırma, Türkçe çeviri hataları, analizlerin haftalık rapora bağlanması, bağımsız haber kaynağı.

## M3.4 — Finnhub canlı doğrulama ve gerçek AI hazırlığı (2026-10-15)

- [x] Finnhub tek kontrollü canlı istek: HTTP 200, şema doküman ile uyumlu, ücretsiz erişim ve kota başlığı doğrulandı; `related` güvenilmez, `url` Finnhub yönlendirmesi → adaptör sıkılaştırıldı.
- [x] Finnhub ToS: türev sonuç dahil 3. taraf paylaşımı yazılı onaysız yasak → harici AI için `prohibited`.
- [x] Kaynak izin kaydı (`permissions.py`: kanıt+tarih, ikinci kilit); `.env` onay bayrakları kaldırıldı; sağlayıcı hata/kota/maskeleme; DEMO ↔ gerçek etiketi; `docs/AI_PROVIDERS.md` (minimum değişiklik, karşılaştırma, kontrol listesi).
- [~] **Karar sizde:** AI yolu (yerel / harici ücretli), Finnhub'ı düzenli çalıştırma, hangi kaynakların `verified` yapılacağı. AI yolu kararlaştırıldı: yerel Ollama (M3.5; M10.7'de varsayılan). Diğer ikisi açık.
- [ ] Açık: gerçek sağlayıcı kodu (bilinçli yok), Finnhub 429'un canlıda gözlenmesi, `finnhub.io` yönlendirmesinin hedefi, bağımsız haber kaynağı.

## M3.3 — Finnhub canlı testi ve AI analiz altyapısı (2026-10-15)

- [x] Finnhub canlı testi M3.3'te yapılamadı (anahtar yoktu) → M3.4'te yapıldı.
- [x] Yapılandırılmış analiz şeması (olgu / kaynak iddiası / AI yorumu / karşı argüman / bilinmeyen), kaynak takma adları, kesin tahmin reddi (M10.0'da kurul kararıyla değişti: kesin yön tahmini yalnız ayrı "Tahmin" bölümünde).
- [x] Değiştirilebilir sağlayıcı arayüzü + ağsız mock sağlayıcı; gerçek AI bağlanmadı.
- [x] Önbellek (`event_analyses`): sürüm, sağlayıcı/model, kaynak kimlikleri, bayat tespiti; otomatik üretim yok.
- [x] Kaynak denetimi: desteklenmeyen ifade çıkarılır → "bilinmeyen"; bağımsız teyit yoksa düşük güven.
- [x] AI veri politikası (Finnhub/Alpha Vantage varsayılan hariç).
- [x] Arayüz: DEMO etiketli analiz paneli, her ifadede kaynak bağlantısı.
- [~] Açık: gerçek AI sağlayıcısı (seçim + girdi/saklama politikası), iddia düzeyinde doğrulama, analizlerin haftalık rapora bağlanması, bağımsız canlı haber kaynağı. Sağlayıcı seçildi (yerel Ollama, izin kaydı `permissions.py`); haftalık kartlara tahmin/analiz bilinçli olarak bağlanmadı (M10.0 kurul kararı); diğerleri açık.

## M3 — Detaylı Olay Analizi (uygulanmış altyapı tamamlandı; kalite değerlendirmesi M3.8/M3.9'da açık)

- [x] Yapılandırılmış analiz şeması.
- [x] Olgu, iddia, yorum ve bilinmeyen ayrımı.
- [x] Kaynak bağlantıları ve doğrulama durumu.
- [x] Analiz önbelleği.
- [x] Analiz kalitesine yönelik testler.

## M4 — Canlı veri kaynakları

- [x] SEC/EDGAR adaptörü (M2.5; 2026-10-12 canlı doğrulandı: NVDA, 3 bildirim, tekrar çalıştırmada kopya yok).
- [x] EIA enerji verileri adaptörü (M2.5; 2026-10-12 canlı doğrulandı: yalnızca `WCESTUS1`; diğer seriler doğrulanmadı).
- [~] Haber kaynağı: Alpha Vantage ve GDELT adaptörleri yazıldı (M2.5), ikisinden de makale alınamadı (AV `NEWS_SENTIMENT` ücretsiz anahtarla premium kapılı — M3.0; GDELT HTTP 429 — M3.1); şartlar `DATA_SOURCES.md`'de.
- [x] GNews isteğe bağlı toplayıcı adaptörü (varsayılan kapalı; ücretsiz plan: 100 istek/gün, 1 istek/sn, 10 makale/istek, 12 saat gecikme; `news_aggregated`). Tek canlı istek 2026-11-17 HTTP 200. Bir başarılı canlı ingestion koşusu: 10 ham kayıttan 7'si olaya dönüştü, 3'ü başlıkta NVDA eşleşmediği için atlandı; `news_aggregated` / `single_source`. Testler (Codex): GNews + runner 51 geçti; `test_analysis_m34.py` 27 geçti; backend tam paketi 777 geçti / 7 seçilmedi (1 Starlette/httpx deprecation uyarısı).
- [x] GNews AI izin kaydı: `external_ai="unverified"`, `local_ok=True` — hukuki izin değil, yalnızca kişisel yerel kullanım için uygulama politikası yorumu; harici AI'ye gönderilmez. Event 51 için `qwen3:8b` ile tek yerel analiz denemesi (yalnızca başlık/üst veri; kalite metriği sayılmaz).
- [ ] Açık: bağımsız editoryal haber kaynağı hâlâ yok (GNews toplayıcıdır, bu açığı kapatmaz); GNews `publishedAt` doğruluğunun ve tekrarlı ajans kopyalarının bağımsız doğrulanması; GNews için harici AI izni (`unverified`).
  - [x] M9.0a (HABA-65, 2026-12-01, yalnız belge): ücretli adaylar dahil araştırma — `docs/DATA_SOURCES.md` "M9.0". 0–50 USD bandında özgün muhabirlik yapan kaynak doğrulanamadı; öneri 1) Tiingo Power $30 (toplayıcı, koşullu), 2) Alpaca Basic $0 (şartlar okunamadı, kurul kararı). Entegrasyon yok. Kurul kararı (HABA-64): Alpaca Basic $0; adaptör, kurul şartları onaylayıp hesabı açtıktan ve ayrıca söyledikten sonra.
  - [x] M9.1 (HABA-71, 2026-12-01): Alpaca Market Data News adaptörü (`alpaca`, varsayılan kapalı, `news_aggregated`, harici AI yasak), testler ve tek canlı çalıştırma (1 istek, 50 kayıt, 22 yeni olay; tümü `fiscal.ai`). Zamanlanmış toplamayı açmak kurul kararı — `docs/DATA_SOURCES.md` "M9.1".
- [x] Hata kaydı (`ingestion_runs`), tekrar deneme ve hız limiti yönetimi (M2.5).
- [x] Her olay için "Kaynağın son alınma zamanı" göstergesi (olay listesi + ayrıntı; `source_last_ingested_at` = bağlı kaynakların `ingested_at` en yenisi; yayın ve olay tarihinden ayrı; kaynak yoksa boş). Testleri çalıştırıldı (2026-11-17): backend tam paketi 737 geçti / 7 seçilmedi; frontend Vitest 71 geçti (9 dosya); `tsc -b` başarılı; Vite build ve lint o koşuda çalıştırılmadı (2026-11-27'de çalıştırıldı, bkz. aşağı).
- [x] M4 sağlamlaştırma 1. dalga — test temeli (HABA-6, 2026-11-27): test fixture'ı (`conftest.py` `session_factory`) paylaşılan tek SQLite bağlantısı yerine geçici dosya SQLite kullanıyor + regresyon testi. Ölçülen: backend tam paketi **778 geçti, 0 başarısız, 7 seçilmedi**; Vitest **71 geçti (9 dosya)**; `tsc -b`, `vite build` başarılı; `oxlint` 0 hata, 1 önceden var olan uyarı. GNews takılması bu makinede yeniden üretilemedi.
- [x] Kaynak ritmi ve bayatlık eşiği tablosu (HABA-19, 2026-11-27): `docs/DATA_SOURCES.md` "M4.1"; doğrulanamayan değerler `not verified` + muhafazakâr varsayılan.
- [x] Kaynak güncellik durumu (HABA-20, 2026-11-27): tek yapılandırma `backend/app/ingestion/schedule.py`, `GET /api/sources/status` içinde `fresh / stale / never_run / failing / disabled`, Kaynaklar panelinde Türkçe uyarı. Şema değişmedi (değerler `ingestion_runs`'tan türetiliyor).
- [x] Zamanlanmış toplama komutu (HABA-21, 2026-11-27): `python -m app.ingestion --due`; README'de örnek `schtasks` (kaydedilmedi). Testler yalnızca sahte adaptörlerle.
- [ ] Açık: komut gerçek DB/ağ ile hiç çalıştırılmadı; eşzamanlı çalıştırma kilidi yok; `official_rss` alt akışları için ayrı uyarı yok; Görev Zamanlayıcı kaydı kurulda.

## M5 — ABD Kongresi İşlemleri

- [x] House ve Senate resmî bildirim erişimini araştır (M5.0, HABA-22/23, 2026-11-27): `docs/DATA_SOURCES.md` "M5.0". House → `approved with conditions`; Senate eFD → `not approved` (403, şart metni okunamadı); ticari kullanım → hukuki inceleme gerekir.
- [x] M5.1 (HABA-25): House `2026FD.zip` indeksini **bir kez** indirip yapısını ve PTR PDF URL kalıbını belgele; adaptör bu adımdan önce yazılmaz.
- [x] M5.2 (HABA-27): `CongressFiling` modeli + `CongressTrade` şeması, `house_fd_index` adaptörü (yalnızca PTR indeksi, koşullu istek, varsayılan kapalı `HOUSE_FD_ENABLED`). Canlı: 483 PTR.
- [x] M5.3 (HABA-29): elektronik PTR PDF satır ayrıştırma (`house_fd_pdf`, varsayılan kapalı `HOUSE_FD_PDF_ENABLED`, çalıştırma başına ≤10/kod tavanı 25; taranmış → elle kontrol, OCR yok). Canlı: 5 PDF → 4 `parsed` (194 satır), 1 taranmış.
- [ ] Senate: kurul kararı (ertele / şart metnini elle sağla) → M6.0'da yeniden değerlendirildi.
- [x] M5.4 (HABA-31): salt okunur API (`/api/congress/trades`, `/api/congress/review`) + "Kongre İşlemleri" ekranı: işlem/bildirim tarihleri ayrı, tutar etiketi birebir, resmî PDF bağlantısı, sabit gecikme/sinyal-değildir uyarısı, elle kontrol listesi; inmeyen PDF için deneme sayacı → `failing`.
- [x] M5.5 (HABA-33): olay detayında "İlgili kamu bildirimleri (ABD Kongresi)" — yalnızca belgede yazan sembolün tam eşleşmesi; olayın sembolü izleme listesi kanonik adına birebir ters aramayla, yalnızca güçlü kaynaklı (SEC, Finnhub, GNews, şirket IR) olaylarda. Puan/doğrulama/AI'ya katkı yok.
- [x] M5.6 (HABA-34/35): `Event.tickers` (sembol + kaynağı) adaptörlerin yapılandırılmış verisinden yazılır, gruplamada birleşir; geriye dönük doldurma komutu; M5.5 önce `Event.tickers`, boşsa kanonik ad geri dönüşü.

## M6 — Kişisel kullanım ve değerlendirme

- [x] M6.0 (HABA-36/37, 2026-11-28): Senate eFD yeniden araştırıldı (`docs/DATA_SOURCES.md` "M6.0"). Tüm Senate alan adları hâlâ 403 (Akamai kenar kuralı, `robots.txt` dahil); şart metni NARA arşiv kopyasından (2024) okundu: yalnızca §13107(c) kullanım yasakları, otomasyon ifadesi bulunamadı. Otomatik toplama → `not approved`; yarı manuel (kurul kendi tarayıcısıyla) ve resmî yazılı soru → `needs board decision`.
- [x] M6.0b: kurul kararı (2026-11-28): **(b) seçildi** — kurul bir Senate PTR'yi kendi tarayıcısında, şartı kendisi kabul ederek HTML olarak ve güncel şart metniyle birlikte `C:\Users\Alf\HaberTakip-imports\senate\` altına kaydedecek. (c) şimdilik yok. M6.1 dosyalar hazır olunca ayrı görev olarak açılacak (ağ isteği yok).
- [ ] (yalnızca b onaylanırsa) M6.1: kurulun kaydettiği Senate PTR HTML dosyaları için ağsız yerel içe aktarıcı; `document_format` için `electronic_html`/`scanned_images` değerleri.

## M7 — Haftalık rapor sunum kalitesi

- [x] M7.0 (HABA-38/39, 2026-11-29): `GET /api/report/weekly` varsayılanı bugün dahil son 7 gün (olay tarihi, UTC; `period=all` tüm tarihler, açık tarihler ezer); `demo` verilmezse canlı kayıt varsa yalnız canlı (`demo=true|false|all` açık seçenekler); başlıkla aynı özet gizlenir (metin üretilmez); kural tabanlı yapılandırılmış özet (en fazla 5 öne çıkan olay, kategori ve doğrulama sayımları). Arayüzde hafta gezinmesi ve "Tüm tarihler". `/api/events` değişmedi.
- [x] M7.1: sınıflandırma iyileştirmesi — piyasa araştırması bültenleri (ör. "Market to Reach $X by 2030") belge türüne; haber başlıkları için ek iki-sinyalli kurallar; önce dry-run raporu, DB yedeği, sonra `--apply`.
  - [x] Aşama A (HABA-41, 2026-11-29): kurallar + testler + kuru çalıştırma (`docs/review/M7.1_dry_run.md`; 134 → 115 sınıflandırılmamış, 19 değişiklik).
  - [x] Aşama B: CEO onayı → DB yedeği → `python -m app.ingestion.reclassify --apply` (2026-11-29, 19 kayıt; bkz. PROJECT_STATUS).
- [x] M7.2: yorum/analiz yazıları olay sayılmasın — yeni tür `commentary` (kind=document), yalnız `news_aggregated` kaynaklar; özgül başlık kalıpları, `why/how` için iki sinyal, yayıncı sinyali (yalnız `SeekingAlpha`).
  - [x] Aşama A (HABA-43, 2026-11-29): kod + testler + kuru çalıştırma (`docs/review/M7.2_dry_run.md`; 12 event→document, 1 şüpheli).
  - [x] Aşama B (HABA-44, 2026-11-29): `heres_why` iki sinyal (#76 düzeltmesi); gerçek DB'ye uygulandı (11 event→document, ikinci apply 0; rapor 98 → 87).
- [x] M7.3: aynı haberin ayrı olaylara bölünmesi — mevcut olayları bugünkü kurallarla yeniden gruplama (`python -m app.tools.regroup_events`).
  - [x] Aşama A (HABA-46, 2026-11-30): ölçüm + araç + "aynı haber kopyası" istisnası (kurul kararı; `grouping.decide`, gelen yol dahil) + testler + kuru çalıştırma (`docs/review/M7.3_dry_run.md`; 4 küme / 11 olay, doğrulama yükselmiyor).
  - [x] Aşama B (HABA-47, 2026-11-30): kurul onayı → DB yedeği → `--apply` gerçek DB'ye uygulandı (4 küme / 7 birleştirme, ikinci apply 0, kaynak 212 = 212, doğrulama yükselmedi).
  - [x] Arayüz (M7.6, 2026-11-30): eski olay bağlantısı açıldığında `redirected_from` için "birleştirildi" notu; adres hedef olaya çevrilir.
- [x] M7.4: haftalık özet/derleme yazıları olay sayılmasın — yeni tür `roundup` (kind=document), yalnız `news_aggregated`, yalnız özgül başlık kalıpları; eşleştirmede kıvrık tırnak düzeltmesi.
  - [x] Aşama A (HABA-49, 2026-11-30): kod + testler + kuru çalıştırma (`docs/review/M7.4_dry_run.md`; 4 event→document, şüpheli yok).
  - [x] Aşama B (HABA-50, 2026-11-30): kurul onayı → DB yedeği → `reclassify --apply` (4 event→roundup, ikinci apply 0).
- [x] M7.5: M7.2 yorum kurallarının açık kalan durumları — 6 yeni özgül `commentary` kalıbı (`hype2`, `poised`, `listicle`, `dollar_invested`, `not_x_this_is`, iki sinyalli `stock_question`) + önleyici düzeltmeler (BNPL, ay adı "May").
  - [x] Aşama A (HABA-52, 2026-11-30): kod + testler + kuru çalıştırma (`docs/review/M7.5_dry_run.md`; tam olarak beklenen 8 event→document, önleyici düzeltmeler 0 kayıt).
  - [x] Aşama B (HABA-53, 2026-11-30): `stock_question` ikinci sinyalinden `buy` çıkarıldı (M&A sorusu yorum değil) → kurul onayı → DB yedeği → `reclassify --apply` (8 event→commentary, ikinci apply 0).

## M8 — Arayüz yeniden tasarımı (Almanac teması, Frontend Developer + Hallmark)

- [x] M8.0: tasarım denetimi; kurul Almanac temasını seçti.
- [x] M8.1–M8.2 (`63bcc6a`): Almanac token'ları (açık/koyu), Floor tabanı, bant türleri, olgu/iddia/yorum sicilleri.
- [x] M8.3 (`23c761d`): haftalık rapor düzeni, filtreler açık.
- [x] M8.4 (`f11d8d4`): Kongre tablosu düzeni (1120 px, yapışkan üye sütunu, tarih grup başlığı).
- [x] M8.5 (`d419c59`): son temizlik (meta öğeleri, durumlar, kontrol boyutları, uyarılar).
- [x] M8.6 (`0aef6b5`): olay türü tonu (yeşil/kırmızı), önem renk ölçeği, degradeler.
- [x] M8.7 (`fd4e828`): oval küçük öğeler ve açılır listeler, özet/başlık karışımı, "Yüksek" açık mavi.

## M10 — Kesin yön tahmini ve analiz kalitesi (CLAUDE.md §5 güncel kuralı)

- [x] M10.0 (HABA-72, 2026-12-01): CLAUDE.md §5 güncel kuralıyla kesin yön tahmini. M10.0a (HABA-73) backend `content.prediction` (şema 4); M10.0b (HABA-74) frontend analiz panelinde "4. Tahmin" bölümü (Yükseliş/Düşüş rozeti, ufuk, gerekçe, [S#], en güçlü karşı argüman). Haftalık kartlar ve Kongre ekranı tahmin içermez. M10.1: `ollama-9` en az 1 tahmin ister (#327 canlı denemesi boş dönmüştü); düzeltme sonrası #327'de tahmin korumalardan geçti. M10.2: tahmin ayrı çağrıda (`ollama-10`); 10 olayda çekinceli gerekçe 10/10 → 2/10, korumadan geçen 7/10 → 8/10 (`docs/eval/m102/`). M10.3: Alpaca kısa yayıncı özeti yalnız yerel modele (`ollama-11`); 11 Alpaca olayında korumadan geçen 5/11 → 10/11. M10.4: tahmin kalite denetimi (çelişki / İngilizce yer adı / kalıp liste; kusurlu tahmin gösterilmez); korumadan geçen genel 5/10, Alpaca 7/11. Kurul kararı: kusurlu tahmin gizlenir. Açık: diğer kaynaklarda özet yok; 8B model kaliteyi sınırlıyor.
- [x] M10.5 (2026-12-02): önem filtresi eşikleri renk ölçeğiyle aynı (yuvarlanmış puan; Yüksek ≥55, Orta 40–54, Düşük <40). Eski filtre ≥70 gerçek veride hep boştu.
- [x] M10.6 (2026-12-02): şirket uyum programı duyuruları export_control sayılmaz; gerçek DB'ye uygulandı (3 kayıt, ikinci apply 0).
- [x] M10.7 (2026-12-02): yerel varsayılan sağlayıcı Ollama (`.env`, git dışı); yapay zekâ bandı özet kullanımını söyler.
- [x] M10.8 (2026-12-02): iş ortağı/ekosistem basın bültenleri `partner_pr` belgesi; gerçek DB'ye uygulandı (7 event→document, ikinci apply 0).
- [x] M10.9 (2026-12-02): olay tarihinin dayanağı API'de (`event_date_basis`); haber olaylarında yayın zamanı olay tarihi gibi gösterilmez.
- [x] M10.10 (2026-12-02): birleştirme önerileri için insan onayı ekranı (`#/merges`); reddedilen öneri yeniden önerilmez; birleştirme M7.3 yoluyla, kayıt silinmez.
- [x] M10.11 (2026-12-02): güvenli toplu ret — kümeler (yalnız bağlam), güncel benzerlik (yalnız bilgi), yalnız elle seçilenlerin reddi + onay, reddi geri alma; eşik ve küme düzeyinde seçim bilinçli olarak yok.
- [x] M10.12 (2026-12-03): toplama kilidi — aynı anda tek toplama; ikinci çalıştırma yazmadan çıkış 3; 3 saatten eski takılı kilit devralınır.
- [x] M10.13 (2026-12-03): akış düzeyinde durum (ok/hata/boş) `ingestion_runs.units`'te; kaynak panelinde sorunlu akış uyarıları ve üst üste sorun sayısı.
- [x] M10.14 (2026-12-03): EIA benzin, distilat ve doğal gaz depolama serileri canlı doğrulandı, varsayılan toplamada.
- [x] M10.15 (2026-12-03): AMD ve Google kullanım şartları okundu; mevcut kişisel kullanım çelişmiyor, ürünleştirme için AMD yazılı izni gerekir.
- [x] M10.16 (2026-12-03): Alphabet/Amazon akış araştırması — Alphabet akışı yok; Amazon akışı var ama kurul kararıyla eklenmedi.
- [x] M10.17 (2026-12-03): GDELT yeniden denendi, yine HTTP 429; kapalı kalır, yeniden denenmeyecek.
- [x] M10.18 (2026-12-03): iddia düzeyi doğrulama, ilk dilim — her olgu ve kaynak iddiası yalnız atıf yaptığı kaynaklardan kendi doğrulama durumunu alıyor.
- [x] M10.19 (2026-12-03): iddia düzeyi metin kontrolü — ifadedeki sayı/adlar yalnız atıf yapılan kaynağın başlık/özetinde aranıyor; olmayan sayı ifadeyi doğrulanmamış yapar.
- [x] M10.20 (2026-12-04): iddia düzeyi doğrulama 5 yeni Ollama analiziyle denendi — olgu/iddialar kodla üretildiği için hepsi uyumlu; #130 ve #151'de modelin tüm yorumları korumalarca çıkarıldı (incelenecek).
- [x] M10.21 (2026-12-05): yorum çıkarılma nedeni incelendi (model 2–12 sözcük sınırını aşıyor; alıntı kuralı değişmedi). Kurul kararıyla Kongre erişim testi AST düzeyine daraltıldı, "Kongre → Congress" eşlemesi eklendi.
- [x] M10.22 (2026-12-05): yorum istemi `ollama-13` (alıntı 3–8 sözcük, kurgu örnek); 10 olayda alıntı hataları 10→2, yorumsuz olay 4→1; düzgün yorum ~13'te kaldı.
- [x] M10.23 (2026-12-05): dil denetimine cümle ortasında çift çekince ve Türkçe cümlede İngilizce bölge adı/iyelik eki eklendi; 10 olayda kalan 13 yorumun hepsi düzgün.
- [x] M10.24 (2026-12-05): resmî düzenleyici duyurularında tür bazlı önem puanı (yaptırım, sona erme, bireysel, tutanak, faiz kararı, kural, rehber); kayıtlı olaylar için `rescore_regulator` aracı.

## Sonraki dönem (genel)

- [ ] Raporların alaka düzeyini kullanım geri bildirimleriyle iyileştir.
- [ ] Gereksiz veya tekrarlanan haberleri azalt.
- [ ] Veri kaynaklarının maliyetini değerlendir.
- [ ] İhtiyaç oluşursa hosting ve çok kullanıcılı mimariyi planla.
- [ ] Ürünleştirmeden önce lisans ve işletme maliyetlerini incele.