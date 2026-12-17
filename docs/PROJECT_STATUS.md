# Proje Durumu

_Son güncelleme: 2026-12-17 — M10.66: SEC EDGAR NT 10-Q / NT 10-K (Form 12b-25) toplanıyor; `late_filing_notice` belge türü, puansız, rapora olay olarak girmiyor; EDGAR şartları değişmemiş (10 istek/sn, User-Agent); NVDA NT 10-Q (2026-12-04, 0001045810-26-000095) EDGAR'ın recent listesinde, DB'de henüz yok, zamanlanmış toplama 14 günlük pencereyle 2026-12-18 sonuna (UTC) kadar kendiliğinden alır; elle DB yazımı yok; backend 1607 geçti / 7 seçilmedi. Önceki — M10.65: Nvidia 10-Q zinciri envanteri (salt okunur): 4 ayrı gelişme (G1 gecikme beklentisi 4 Ara, G2 gecikme bildirimi + material weakness 4–5 Ara, G3 yöneticiler ek süre istiyor 7–8 Ara, G4 10-Q yayımı 9 Ara); NT 10-Q DB'de yok (EDGAR adapter'ı bu formu çekmiyor); S283 yedekten sonra REDDEDİLDİ (#825 belge/fiyat yazısı); öneri dışı 9 birleştirme (#577←578,576; #597←598,599,614,595,636; #756←762,775) kurul onayıyla yedekten sonra UYGULANDI (kuru çalıştırma = plan: 9/11/10); #597 33.5 → 43; S250/S283/S284 rejected; haftalık 1–7 Ara 228 → 221, 8–14 Ara 238 → 236; NT 10-Q ayrı görev M10.66; kod değişikliği yok. Önceki — M10.64: canlı analiz kalitesi kör ölçümü (`ollama-15`, #41–#50, hepsi NVIDIA; #41 korumasız, #42–#50 M10.56 korumalı); gösterilen çıkarım+senaryo 16 öğede C %19 (GA %7–%43) vs lab %36 (GA %20–%57) — fark gösterilemedi; gösterilen tüm öğeler 39'da C %28; tahmin gerekçesi 3/8 C; kusurlar dil (7) ve ekonomik yanlış okuma (4), korumaların kapsamı dışında; `similar` 1 A öğesini yanlış çıkardı (ayna senaryo, tür etiketi farklı); DB/kod değişikliği yok. Önceki — M10.63: türü boş olaylarda yerel model (qwen3:8b) ile olay/değil sınıflandırıcısı, varsayılan KAPALI (`LLM_EVENT_FILTER_ENABLED=false`), toplamaya bağlı değil, salt okunur araç; sızıntısız ölçüm (istem tek sürüm, dev'de ayar gerekmedi): test+yeni kör 94 öğede kesinlik 39/43 (%91), duyarlılık %70, gerçek olayı 'olay değil' deme 4/38 (%11); güven alanı ayırt etmiyor (hep high); canlı kuru çalıştırma 595 uygun olayda 254 belgeye aday, haftalık rapor 208 → 123, ilk 10'dan 0, ilk 20'den 1 (#1056, olay değil); fiyat hareketi kurul kararıyla çakışma (42 aday); DB yazımı yok; backend 1593 geçti / 7 seçilmedi; kurula iki ayrı soru. **M10.63b** (kurul: "Şimdi uygulama, bir tur iyileştir"): fiyat hareketi ve resmî açıklama başlıkları ön koşulla filtre dışı (istem değişmedi); ayar kümesinde kayıp 0/51, ama **yeni kör 80'de kesinlik 22/25 (%88), gerçek olay kaybı 3/33 (%9; GA %3–%24), duyarlılık %47 — hedef karşılanmadı**; canlı 459 uygun, 190 aday, rapor 208 → 146, ilk 20'den 1; kurul kararı "Kapalı kalsın" (filtre kapalı, uygulanmadı); backend 1604 geçti / 7 seçilmedi. Önceki — M10.62: türü boş olaylar için yalnız boş türde çalışan 5 kural (şirket blog kanalı URL'si → belge, MORNING BID/GLOBAL MARKETS-/çok endeksli piyasa özeti → roundup, analist notu genişletmesi); kör etiketlerle kesinlik 30/30 not_event, gerçek olay 0; dolu türde tür değişen 0; son 30 gün bültenlerinde blog eşleşmesi 0; gerçek DB kuru çalıştırma `--type-changes-only` 151 (138 blog, 9 roundup, 4 analist), haftalık rapor 274 → 230, ilk 20'den çıkan 0; kurul kararıyla 9 olası gerçek olay hariç tutuldu (kalıcı: `KEEP_AS_EVENT_URLS`); yedekten sonra 142 UYGULANDI (ikinci kuru çalıştırma 0; rapor 277 → 237, ilk 20 aynı); backend 1582 geçti / 7 seçilmedi. Önceki — M10.61: türü boş 728 canlı olaydan tabakalı 100'lük kör örneklem (Review Analyst, yalnız başlık+metaveri): gerçek olay %27 (%95 GA %19–%35; ~196 olay; 24 mevcut türe, 3 listede yok), olay değil %72 (yorum 27, şirket blogu 23, diğer 10, piyasa özeti 6, analist notu 3, fiyat hareketi 3), karar verilemez 1; company_pr tabakasının 23/25'i şirket blogu; mevcut kurallar 0/100 yakalıyor; CEO M10.60 okuması olay oranında ~14 puan hoşgörülü; öneri: önce 3 kural dilimi (şirket blogu yayıncıları, piyasa özeti, analist notu), sonra (b) ikili olay/değil için; DB/kod değişikliği yok. Önceki — M10.60: türü boş 798 canlı olay ölçüldü (650 kural yok, 146 tek genel kelime, 2 çakışma; 60'lık örneklemde 40 olay değil, 15 mevcut türe girmeli, 5 tür listesinde yok); yalnız boş türde çalışan yorum/fiyat hareketi kuralları + Kongre sorgusu ve ürün yayına alınma kuralları; gerçek DB kuru çalıştırma `--type-changes-only` 82 (73 belge, 4 legal_regulatory, 5 product_tech; dolu türü değişen 0; haftalık rapordan 33 olay çıkar); kurul onayıyla yedekten sonra UYGULANDI (82 güncellendi, ikinci kuru çalıştırma 0, rapor 293 → 260, ilk 10 aynı); fiyat hareketi kalıpları kurul kararıyla olay kalır; backend 1543 geçti / 7 seçilmedi. Önceki — M10.59: `reclassify` çok kaynaklı olayda dolu türü, kaynak başlıklarından biri hâlâ o türü veriyorsa boşa çekmiyor (olay atlanır; tür ve birleşik `score_inputs` korunur); gerçek DB kuru çalıştırma `--type-changes-only` 3 → 0, bayraksız 99 → 96 (çıkanlar tam #252/#826/#839); DB yazımı yok; backend 1509 geçti / 7 seçilmedi. Önceki — M10.58: bekleyen birleştirme önerileri (yedekten sonra, çift çift): 2 birleştirme (S279, S282), 10 ret, S283 beklemede; #778 kök neden: Investing.com "What's moving markets" günlük bülteni `roundup.market_wrap` kuralına eklenmemişti (iki günün bülteni olay olup birleşti); #826 kök neden: birleştirme (`regroup.apply`) korunan olayın boş türünü taşınan olayın türüyle doldurmuyordu; iki dar kod düzeltmesi + test; kurul onayıyla yedekten sonra UYGULANDI: #778 → roundup/document (haftalık rapordan çıktı), #826/#839 legal_regulatory, #252 partnership_deal; uyarı: `reclassify --apply` bu 3 türü geri boşaltır; backend 1507 geçti / 7 seçilmedi. Önceki — M10.57: `qwen3:14b` denemesi (kurul onayıyla indirildi, 9,3 GB): aynı istem/korumalar ve 18 olayla kör değerlendirmede C %42 (8B) → %47 (14B), ekonomik yanlış okuma 8 → 0, ama senaryo 9 → 0, ekranda görünen öğe 36 → 19; 9,7 GB %100 GPU, medyan 15,9 → 29,7 sn; kurul kararı: "8B kalsın, 14B kalsın" (diskte, kullanılmıyor); kod/`.env`/DB değişmedi. Önceki — M10.56: çıkarım/senaryo kalitesi; ayrı çağrılı `ollama-16` kör değerlendirmede iyileşme göstermedi (C %38 → %42, görünen kusurlu öğe 10 → 28), istem `ollama-15`'e geri alındı; kalan: 3 dar koruma (senaryo yön çelişkisi — #41'i yakalar —, yönsüz ifade, yoruma benzerlik); DB yazımı yok; backend 1504 geçti / 7 seçilmedi. Önceki — M10.55: analiz istemi `ollama-15` — işaretli çıkarım ayrı `inferences` alanında (ekranda "Yapay zekâ çıkarımı (kaynakta yazmıyor)"), senaryo isteği, uydurma faiz kararı koruması (yorum + tahmin), `amacıyla` niyet kalıbı; 18 olayda boş yorum 3/18 → 1/18, kalan senaryo 1 → 10, kalan çıkarım 16 (elle: 6 iyi / 5 zayıf / 5 kusurlu), uydurma #916 yakalandı, yanlış pozitif 0; kayıtlı 151 öğede yalnız A11/#18 (unsupported) ve A27 yakalandı; otomatik analiz #41 `ollama-15` ile üretildi; kurul "yeniden üretilsin" dedi, salt okunur yeniden üretim birebir aynı çıktı verdi (girdi özeti aynı), DB'ye yazılmadı; kurul: `ollama-15` kalsın; DB yazımı yok; backend 1499 geçti / 7 seçilmedi, vitest 163 geçti. Önceki — M10.54: analiz istemi `ollama-14` (tahminde mekanizma listesi yerine kurgu örnek, tek yön, kaynakta olmayan sonuç yasağı; yorumda "olası" önerisi kaldırıldı, niyet/amaç yasağı); 18 olaylık salt okunur ölçümde boş tahmin 18/36 → 6/36, boş yorum 10/36 → 6/36; #916'daki uydurma "faiz sabit" iddiası istemle durmadı ve artık korumadan geçiyor (kurul kararı bekleniyor); toplu yeniden üretim yok (testle doğrulandı); DB yazımı yok; backend 1490 geçti / 7 seçilmedi. Önceki — M10.51 açıldı: `AUTO_ANALYSIS_ENABLED=true` + `collect-due.cmd` satırı (yedekten sonra); ilk elle çalıştırma 3 analiz (#27–#29), hata yok, 92 sn. Önceki — M10.53: boş yorum/tahmin bölümü artık nedenini söylüyor ("Model N … üretti; korumalar çıkardı" + gerekçe, ya da "üretmemiş görünüyor; nedeni kaydedilmemiş"); `aklama`/`saklama` sözcük başına bağlandı, "Fed" ↔ "Federal Reserve" eşdeğer; salt okunur ölçümde 4 öğe artık çıkarılmıyor, hiçbiri agent etiketlerine göre `supported` değil; DB yazımı yok; backend 1487 geçti / 7 seçilmedi, vitest 163 geçti. Önceki — M10.51: yerel Ollama analizlerinin otomatik üretimi için `python -m app.tools.auto_analyze` (kuru çalıştırma varsayılan) ve varsayılan KAPALI `AUTO_ANALYSIS_ENABLED`; ölçüm 3 gerçek analiz ~15 sn; kuru çalıştırma 13 aday, 3–13 dk GPU; bayrak açılmadı, zamanlanmış görev değişmedi, kurul onayı bekleniyor; backend 1479 geçti / 7 seçilmedi. Önceki — M10.52: "boş analiz" incelemesi (salt okunur): 19 güncel AI analizinin hiçbiri tamamen boş değil; boş görünen tahmin bölümü (11/19, bugünkü istemde görünen 10 analizin 7'si; hepsi korumaların modelin tek tahminini çıkarması) ve mesajsız kalan yorum bölümü (4/19); kesin yanlış pozitifler `aklama/saklama`→"yasaklama" ve "Fed"↔"Federal Reserve"; rapor `docs/review/m1052_empty_analyses.md`; kod değişikliği yok. Önceki — M10.50: `#/review` öğelerinin 142'si Review Analyst agent'ı tarafından etiketlendi (`POST /api/review/labels`, notlar `[Review Analyst]` ile başlıyor; yedekten sonra): supported 68, unsupported 36, bad_language 19, undecided 19 (M10.50b kurul kararı "supported sayılsın" sonrası; yalnız İngilizce bölge adı kalan 4 öğe bad_language → supported); 113 öğe makale okunarak; CEO ön etiketleriyle 120/142 uyuşma; A11 tahmini Fed bildirisiyle çelişiyor (faiz artırıldı, "sabit tuttu" deniyor); ayrıntı `docs/review/m1050_review_labels.md`; kod değişikliği yok. Önceki — M10.49: haftalık raporda "Bu dönemde haberi süren önceki olaylar" bölümü (olay tarihi pencereden ≤7 gün önce + pencere içinde gerçek yayın zamanlı ≥1 kaynak; sayımlara/öne çıkanlara dahil değil); 9–15 Ara: 250 + 4 (#826 geri geldi), 2–8 Ara: 321 + 0; DB yazımı yok; backend 1472 geçti / 7 seçilmedi, vitest 161 geçti. Önceki — M10.45: Megaspeed iddianamesi #828/#883/#1120 (+#826) aynı gelişme; dava kuralına "<otorite> alleges" ve gruplamaya yalnız-öneri "geç yeniden yayın" (2–7 gün, ≥3 ortak nadir sözcük) eklendi; kuru çalıştırma `docs/review/m1045_dry_run.txt` (2 tür değişikliği, 0 birleştirme, 16 yeni öneri); gerçek DB'ye YAZILMADI, kurul onayı bekleniyor; backend 1469 geçti / 7 seçilmedi. Önceki — M10.48: AI değerlendirmesi ön incelemesi (salt okunur, `human_labels` yazılmadı): 142 öğe için agent ön etiketleri `docs/review/m1048_review_prelabels.md` (destekli 64, desteksiz 32, bozuk dil 23, kararsız 23); koruma hatası bulundu (`aklama` deseni "duraklama/yasaklama" içinde eşleşiyor), düzeltilmedi. Önceki — M10.46: bekleyen birleştirme önerileri ikinci tur (CEO, yedekten sonra): 1 birleştirme (S279); belge taraflı 22 öneri kurul kararıyla ("Evet, reddetsin") tek tek reddedildi; 0 `pending` / 145 `rejected`; haftalık rapor 253 → 252; kod değişikliği yok. Önceki — M10.47: tahmin takibi kontrolü (salt okunur): zamanlanmış görev her gün çalışıyor, hata yok; 8 tahmin: 5 sonuçlandı, 2 bekliyor (2027-01-03/06), 1 izlenemez; API ve ekran DB ile aynı; örneklem çok küçük (bağımsız ölçüm 3). "Sonraki adım" bölümü karar sahipli güncel listeyle yeniden yazıldı. Önceki — M10.44: toplayıcıdaki aynen şirket bülteni kopyası (FinanzNachrichten + "<Yasal ad>: " öneki) başlık seçiminde ara seviye 0.5; doğrulama/tür/puan/gruplama değişmedi; kurul onayıyla yedekten sonra UYGULANDI (yalnız #879 değişti; ikinci kuru çalıştırma 0); backend 1464 geçti / 7 seçilmedi. Önceki — M10.43: olay başlığı en güçlü kaynaktan (`app/headline.py`; kaynak eklenince ve birleşmede); geriye dönük `retitle_events` kurul onayıyla gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1043-retitle.20261214-215552.db`; yalnız #563 değişti, ikinci apply 0, kuru çalıştırma 0); backend 1460 geçti / 7 seçilmedi. Önceki — M10.42: bekleyen birleştirme önerilerine CEO kararı (yedekten sonra, uygulamanın API'siyle, çift çift): 8 birleştirme, 75 ret, 2 çift kurula bırakıldı; haftalık rapor 303 → 301; kod değişikliği yok. Önceki — M10.41: Kongre ekranında "Hesap" sütunu (`subholding_of_raw`, belgedeki gibi; boşsa "—"); aynı işlem iki hesapta iki satır kalır (ör. Salazar NVDA 2026-11-10, UBS Brokerage + UBS IRA); DB yazımı yok; backend 1455 geçti / 7 seçilmedi, vitest 158 geçti. Önceki — M10.40: aynı haberin farklı başlıkları gruplanıyor (≥3 ortak nadir sözcük; tür bilinmiyorsa/uyumluysa yalnız bu sinyalle; desteksiz belirsiz adaylar engel değil); yedekten sonra uygulandı: 43 birleştirme (Megaspeed iddianamesi 11 olay → #828), haftalık rapor 325 → 303; ilk uygulamada bulunan hata (reddedilmiş öneri çiftleri birleştiriliyordu) düzeltildi ve veritabanı geri yüklenip yeniden uygulandı; `--hold` iki yönlü. Önceki — M10.39: haftalık rapor süzgeci (yorum/özet kuralları, türsüz başlık tutarına 0.5 sınırı); yedekten sonra uygulandı: haftalık olay 381 → 325, ilk sıralar gerçek gelişmeler. Önceki — M10.38: backend açılışında yerel Ollama kapalıysa otomatik başlatılıyor (`OLLAMA_AUTOSTART`); durum incelemesi: rapor başında yorum başlıkları, birleşmeyen kopyalar, Kongre ekranında hesap sütunu eksik. Önceki — M10.37: Tesla izleme listesinde; makro/enerji başlık kuralları (faiz, veri, enerji) ve birleşme iptali kuralı; atlanan ham kayıtları yeniden değerlendiren `renormalize_skipped` aracı. Yedekten sonra uygulandı: 2 yeni Tesla olayı (#802, #803; birleştirme önerisi #164 bekliyor), 2 olay `m_and_a`'ya geçti. Önceki — M10.36: NPR zamanlanmış toplamaya açıldı (`NPR_ENABLED=true`); doğrulama çalıştırması 11 yeni ham kayıt, 0 yeni olay (hepsi "piyasa ilgisi belirsiz"; Tesla izleme listesinde yok). Önceki — M10.35: satır sonunda bölünen "Spouse/DC Over" tutarı birleştiriliyor; 23 belge yeniden işlendi, işlem 39.414 → 39.463 (yedekten sonra). Önceki — M10.34: Kongre ekranındaki elle kontrol listesi sayfalı (3.371 belge tek seferde çiziliyordu; sayfa ~6,2 sn → ~0,5 sn); "Tüm işlemler" API'si ölçüldü, zaten hızlı. Önceki — Senate yeniden kontrol: eFD hâlâ HTTP 403 (Akamai, tek istek); entegrasyon Office of Public Records yanıtına kadar ertelenmiş durumda (DATA_SOURCES M6.0). Önceki — M10.33: "İlk 10 üye" hızlandı — yalnız gereken fiyat pencereleri yükleniyor, önbellek imzası ucuz, yanıt hazır tutuluyor ve backend açılışında arka planda hesaplanıyor (~28 sn → ~3 sn arka planda; istek 40–75 ms; sonuçlar aynı). Önceki — M10.32b: eski House PTR biçimi metin konumlarından ayrıştırıldı (3.317 belge yeniden işlendi; işlem 18.415 → 39.414, 2018–2022 eklendi); varlık kodu olmayan satırlar kurul kararıyla alınmadı, 2016–2017'den işlem yok; Kongre fiyat aracının bitiş günü düzeltildi (gece 403), tam yenileme 2.831 sembol. Önceki — M10.32: House 2016–2025 indeksleri ve PTR PDF'leri indirildi (6.512 PTR); 2022–2025 ayrıştırıldı (işlem 1.524 → 18.415), 2016–2021'in eski PDF biçimi henüz ayrıştırılmıyor; Kongre fiyatları Alpaca SIP'e geçti (1.754 sembol, 3,64 milyon kapanış). Önceki — M10.31: Kongre sekmesinde "İlk 10 üye" görünümü — üyeler bildirilen hisse işlemlerinden sonraki 90 günde hissenin SPY'ye göre hareketine göre sıralanıyor (kâr DEĞİL; tutar kullanılmıyor); `daily_closes` fiyat önbelleği, `python -m app.tools.fetch_congress_prices`. Önceki — M10.30: tahmin takibi — AI tahminleri vadesinde Alpaca (IEX) kapanış fiyatıyla ve SPY ile karşılaştırılıyor (`prediction_outcomes`, `#/predictions`, `python -m app.tools.track_predictions`); 3 NVDA tahmini vade bekliyor, ilk vade 2026-12-08; zamanlanmış görev bunu günde bir çalıştırıyor. Önceki — M10.29: NPR bölüm akışları (Business, Technology, Economy, Energy) için varsayılan KAPALI `npr` adaptörü; yalnız başlık/bağlantı/zaman/yazar saklanır, harici YZ yasak; tek canlı çalıştırma (yedekten sonra): 23 kayıt → 5 yeni olay, 18 atlandı; Kongre ifadesi kuralı genişletildi ve "recall" yanlış pozitifi düzeltildi, 11 olay yeniden sınıflandırıldı (yedekten sonra, `reclassify --type-changes-only`). Önceki — M10.28: özgün muhabirlik yapan yayıncılar araştırıldı (NYT API, BBC, CNBC, NPR, SCMP); dördü elendi, yalnız NPR akışları kişisel kullanım için kurul kararına kaldı (kod yok). Önceki — M10.27: koruma, çıkardığı yorumun TAMAMINI saklıyor (`Unknown.removed_text`); değerlendirme ekranı tam metni kullanıyor, yeni analizlerde kesik ifade kalmıyor. Önceki — M10.26: AI analizlerinin insan değerlendirme ekranı (`#/review`) ve `human_labels` tablosu (kurul onayıyla, yedekten sonra); gerçek veride 64 öğe etiket bekliyor. Önceki — M10.25: EIA gösterge revizyon bildirimi — son 7 günde tespit edilen revizyonlar haftalık raporun üstünde uyarı bandında (`GET /api/indicators/revisions`); gerçek DB'de henüz revizyon yok, bant görünmüyor. Önceki — M10.24: resmî düzenleyici duyurularının önem puanı duyuru TÜRÜNE göre (yaptırım, sona erme, bireysel yaptırım, tutanak, faiz kararı, kural önerisi, rehber); kayıtlı 23 olay yeniden puanlandı (gerçek DB, yedekten sonra, 2026-12-06). Önceki — M10.23: dil denetimine iki kalıp eklendi (cümle ortasında çift çekince; Türkçe cümlede İngilizce bölge adı/iyelik eki); 10 olayda kalan 13 yorumun hepsi düzgün, 1086 eski metinde yanlış pozitif yok. Önceki — M10.22: yorum istemi `ollama-13` — alıntı 3–8 sözcük, kurgu örnekli; 10 olayda alıntı hataları 10→2, yorumsuz olay 4→1, ama düzgün yorum sayısı ~13'te kaldı ve dil korumasının kaçırdığı iki kalıp görüldü. Önceki — M10.21: #130/#151'de yorumların neden tamamen düştüğü incelendi — model istemdeki 2–12 sözcük sınırını aşıp 100 karakterlik şema sınırında kesilen uzun alıntılar yazıyor; korumalar doğru çalışıyor. Kurul kararıyla Kongre erişim testi sözcükten erişim düzeyine daraltıldı ve "Kongre → Congress" yanlış pozitifi düzeltildi. Önceki — M10.20: 5 yeni yerel Ollama analiziyle iddia düzeyi doğrulama gerçek veride denendi; olgu/iddialar kodla üretildiği için hepsi uyumlu, 5 analizin 2'sinde modelin tüm yorumları korumalarca çıkarıldı. Önceki — M10.19: iddia düzeyi metin kontrolü — ifadedeki sayı ve adlar yalnız atıf yapılan kaynağın başlığı/kısa özetinde aranıyor; kaynakta olmayan sayı ifadeyi 'Doğrulanmadı'ya düşürüyor. Önceki — M10.18: iddia düzeyi doğrulama (ilk dilim) — analizdeki her olgu ve kaynak iddiası, yalnız atıf yaptığı kaynaklardan olayla aynı kurallarla hesaplanan kendi doğrulama durumunu gösteriyor. Önceki — M10.17: GDELT 4. deneme yine HTTP 429; kapalı kalır, açık maddeden çıkarıldı. Önceki — M10.16: Alphabet/Amazon akış araştırması — Alphabet'in akışı yok; Amazon'un resmî RSS'i var ama Conditions of Use otomatik toplama araçlarını lisans dışında bırakıyor; kurul kararıyla eklenmedi. Önceki — M10.15: AMD ve Google kullanım şartları okundu; mevcut kişisel/yerel kullanım çelişmiyor, ürünleştirme için AMD'den yazılı izin gerekir; kodda yalnız izin kaydı açıklaması değişti. Önceki — M10.14: EIA benzin (`WGTSTUS1`), distilat (`WDISTUS1`) ve doğal gaz depolama (`NW2_EPG0_SWO_R48_BCF`) serileri canlı doğrulandı ve varsayılan toplamaya eklendi; backend 1213 geçti / 7 seçilmedi. Önceki — M10.13: resmî duyuru akışlarında akış düzeyinde durum (ok/hata/boş) ve kaynak panelinde akış uyarıları; `ingestion_runs.units` sütunu (kurul onayıyla, yedekten sonra); backend 1212 geçti / 7 seçilmedi, frontend 141 geçti. Önceki — M10.12: toplama için tek çalıştırma kilidi (`backend/ingest.lock`; ikinci çalıştırma hiçbir şey yazmadan çıkış 3); backend 1206 geçti / 7 seçilmedi. Önceki — M10.11: birleştirme incelemesinde kümeler, güncel benzerlik, yalnız elle seçilen önerilerin toplu reddi ve reddi geri alma; eşik/otomatik seçim YOK; backend 1200 geçti / 7 seçilmedi, frontend 136 geçti. Önceki — M10.10: birleştirme önerileri için insan onayı ekranı (`#/merges`, onay/ret API'si; `merge_suggestions.status`); backend 1197 geçti / 7 seçilmedi, frontend 133 geçti. Önceki — M10.9: olay tarihinin dayanağı (`event_date_basis`) API'de; haber olaylarında "Olay tarihi: kaynakta yok"; backend 1190 geçti / 7 seçilmedi, frontend 128 geçti. Önceki — Yol haritası temizliği: `docs/ROADMAP.md` başına güncel açık maddeler listesi; bitmiş M7.1–M7.4 işaretlendi, karşılanmış/geçersizleşmiş maddeler not edildi, M8 ve M10 bölümleri eklendi (yalnız belge). Önceki — M10.8: iş ortağı/ekosistem basın bültenleri `partner_pr` belgesi; gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.8B_20261202_123944.db`; 7 event→document, ikinci apply 0); backend 1184 geçti / 7 seçilmedi. Önceki — M10.7: yerel `backend/.env` varsayılan sağlayıcısı `ollama` (git dışı; `.env.example` `mock` kalır); yapay zekâ bandı özet kullanımını söyler; frontend 125 geçti. Önceki — M10.6: şirket uyum programı duyuruları export_control sayılmaz; gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.6B_20261202_110324.db`; 3 kayıt, ikinci apply 0); backend 1167 geçti / 7 seçilmedi. Önceki — M10.5: önem filtresi eşikleri renk ölçeğiyle aynı (Yüksek ≥55, Orta 40–54); backend 1161 geçti / 7 seçilmedi, frontend 123 geçti. Önceki — M10.4: tahmin kalite denetimi (çelişki, İngilizce yer adı, kalıp mekanizma listesi; kusurlu tahmin gösterilmez); backend 1159 geçti / 7 seçilmedi. Önceki — M10.3: Alpaca kısa yayıncı özeti (≤280 karakter) yalnız yerel modele; 11 Alpaca olayında korumadan geçen tahmin 5/11 → 10/11; backend 1142 geçti / 7 seçilmedi, frontend 123 geçti. Önceki — M10.2: tahmin ayrı model çağrısında (`ollama-10`); 10 olaylık ölçümde çekinceli gerekçe 10/10 → 2/10, korumadan geçen 7/10 → 8/10; backend 1127 geçti / 7 seçilmedi. Önceki — M10.1: istem `ollama-9` en az 1 tahmin ister (canlı Ollama denemesinde model boş liste döndürmüştü); backend 1117 geçti / 7 seçilmedi. Önceki — M10.0b: analiz panelinde "4. Tahmin" bölümü ve Yükseliş/Düşüş rozetleri; frontend 121 geçti, `tsc -b`/`oxlint` temiz. Önceki — M10.0a: analiz şemasına kesin yön tahmini (`prediction`, şema 4) — backend 1116 geçti / 7 seçilmedi; tek DEMO analiz yazıldı. Önceki — M9.1: Alpaca News adaptörü (`alpaca`, varsayılan kapalı, `news_aggregated`); backend 1079 geçti / 7 seçilmedi; tek canlı istek HTTP 200, 50 kayıt → 22 yeni olay. Önceki — M8.5: son temizlik (orta nokta/ok/⚠ → ayrı öğeler ve "Uyarı:", "Çelişiyor", `role=status`/`alert`, `aria-current`, kontroller ≥ 36/44 px, kalan uyarılar `banner-warn`, ilişkili kayıt gerekçeleri katlı); frontend 111 geçti, `tsc -b`/`oxlint` temiz, sloplint tüm `src/` 4 → 1 FAIL (uyum etiketi). Önceki — M8.4: Kongre ekranı düzeni (tablo bölümü 1120 px, yapışkan üye sütunu, "Tarihler (gecikme 45 güne kadar olabilir)" grup başlığı + işlem/bildirim arası çizgi, `.empty` boş durumlar, elle kontrol `dl`); yalnız görünüm, frontend 107 geçti, `tsc -b`/`oxlint` temiz, sloplint 0 FAIL. Önceki — M8.3: haftalık rapor düzeni (DEMO → dönem → açık filtreler → özet → olaylar; kart başlık satırında puan + başlık + doğrulama rozeti; meta `dl`; sayım tabloları); yalnız görünüm, frontend 104 geçti, `tsc -b`/`oxlint` temiz, sloplint `index.css` 0 FAIL. Önceki — M8.2: bant türleri (`banner-demo`/`banner-warn`/`banner-ai`) + "Bu analiz hakkında" sıralı bant yığını + olgu/iddia/Yorum sicilleri; yalnız görünüm, frontend 102 geçti, `tsc -b`/`oxlint` temiz, sloplint `index.css` 0 FAIL. Önceki — M8.1: Almanac token'ları (açık/koyu, sistem tercihi) + Floor tabanı + 390 px taşma giderildi + Kongre tablo kaydırma kabı; yalnız görünüm, frontend 98 geçti, `tsc -b`/`oxlint` temiz, sloplint 0 FAIL. Önceki — House PTR toplama AÇILDI (kullanıcı onayı; `backend/.env` `HOUSE_FD_ENABLED=true`, `HOUSE_FD_PDF_ENABLED=true`): ilk çalıştırma 10 PDF ayrıştırıldı, işlem 194 → 232. Önceki — M7.6: olay detayında "birleştirildi" notu (`redirected_from`) ve adres çubuğu hedef olaya çevrilir; frontend 97 geçti, `tsc -b`/`oxlint` temiz. Önceki — M7.5 Aşama B: `stock_question`'dan `buy` çıkarıldı, `reclassify --apply` gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M7.5B_20261130.db`; 8 event→commentary/document, ikinci apply 0; varsayılan rapor 105 → 97); backend 1052 geçti / 7 seçilmedi. Önceki — M7.5 Aşama A: 6 yeni `commentary` kalıbı + BNPL/"May" önleyici düzeltmeleri; yalnız KURU ÇALIŞTIRMA (beklenen 8 event→document, apply yok); backend 1051 geçti / 7 seçilmedi. Önceki — M7.4 Aşama B: `reclassify --apply` gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m74-apply.20261130-103427.db`; 4 event→roundup/document, ikinci apply 0; varsayılan rapor 107 → 103); backend 1019 geçti / 7 seçilmedi. Önceki — M7.4 Aşama A: haftalık özet/derleme yazıları için `roundup` belge türü; yalnız KURU ÇALIŞTIRMA (4 event→document, apply yok); backend 1019 geçti / 7 seçilmedi. Önceki — M7.3 Aşama B: `regroup_events --apply` gerçek DB'ye UYGULANDI (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m73-regroup.20261130-013405.db`; 4 küme / 7 birleştirme, ikinci apply 0; kaynak 212 = 212, doğrulama/puan değişmedi); backend 988 geçti / 7 seçilmedi. Önceki — M7.3 Aşama A: `regroup_events` aracı + kurul kararıyla "aynı haber kopyası" istisnası (`grouping.decide`, gelen yol dahil), yalnız KURU ÇALIŞTIRMA; 4 küme / 11 olay birleşecek (137-138-140, 149-150, 170-182, 183-186-204-205), doğrulama yükselmiyor; backend 988 geçti / 7 seçilmedi. Önceki — M7.2 Aşama B: `heres_why` iki sinyalli oldu (#76 düzeltmesi), gerçek DB'ye UYGULANDI (11 event→document, ikinci apply 0); varsayılan rapor 98 → 87 olay; backend 968 geçti / 7 seçilmedi. Önceki — M7.2 Aşama A: yorum/analiz yazıları için `commentary` belge türü; yalnız KURU ÇALIŞTIRMA (12 event→document, apply yok); backend 966 geçti / 7 seçilmedi. Önceki — M7.1 Aşama A: yeni sınıflandırma kuralları + tahmin tutarı puan dışı + reclassify kapsamı genişledi; yalnız KURU ÇALIŞTIRMA (134 → 115 sınıflandırılmamış, 19 değişiklik, apply yok); backend 937 geçti / 7 seçilmedi. Önceki — M7.0: haftalık rapor varsayılan son 7 gün, önce canlı veri, başlık=özet tekrarı gizlendi, yapılandırılmış yönetici özeti; backend 905 geçti / 7 seçilmedi, frontend 95 geçti; gerçek DB varsayılan rapor 96 olay, 0 DEMO (2026-11-23 – 2026-11-29). Önceki — M5.6: `Event.tickers` (sembol + kaynak gerekçesi) adaptörlerden ve geriye dönük doldurmayla; backend 898 geçti / 7 seçilmedi, frontend 86 geçti; gerçek DB 130/161 olay sembollü (hepsi yapılandırılmış kaynaktan), 128 olay en az bir bildirimle eşleşiyor. Önceki — M5.5: olay detayında ilgili Kongre bildirimleri (yalnız tam sembol eşleşmesi); backend 886 geçti / 7 seçilmedi, frontend 85 geçti; gerçek DB'de 126/159 olay en az bir bildirimle eşleşiyor. Önceki — M5.4: Kongre işlemleri salt okunur API + ekran, PDF `failing` durumu, akış sırasında yanıt boyutu sınırı; backend 876 geçti / 7 seçilmedi, frontend 81 geçti. Önceki — M5.3: elektronik House PTR PDF ayrıştırma (`house_fd_pdf`, `congress_trades` doluyor); backend 843 geçti / 7 seçilmedi; canlı 5 PDF → 4 elektronik `parsed` (194 satır), 1 taranmış `needs_manual_review`. Önceki — M5.2: House PTR indeks adaptörü (`house_fd_index`), `CongressFiling` modeli; backend 820 geçti / 7 seçilmedi; canlı tek istek → 483 PTR. Önceki — M5.0: Kongre bildirim kaynakları araştırıldı (yalnızca belge, kod yok). Önceki — M4.3: `python -m app.ingestion --due` zamanlanmış toplama komutu; backend 805 geçti / 7 seçilmedi. Önceki — M4.2: kaynak düzeyinde güncellik durumu (`/api/sources/status`) ve Kaynaklar panelinde Türkçe uyarı; backend 801 geçti / 7 seçilmedi, frontend 76 geçti. Önceki — M4 3. dalga: tek geliştirme ortamı kök `.venv`, `backend/.venv` silindi; backend 790 geçti / 7 seçilmedi, frontend 73 geçti. Önceki — M4 sağlamlaştırma 1. dalga: test fixture'ı düzeltildi, backend 778 geçti / 7 seçilmedi; README/ROADMAP gerçek duruma göre güncellendi. Önceki durum (2026-11-17) — M3.9: `effect_target`/`effect_direction`/`composed` alanları ve Ollama-7 istemi eklendi, kapalı kalıplı etki cümlesi (composer) VARSAYILAN KAPALI bir bayrağın arkasında; Ollama-7 çıktıları henüz etiketlenmedi. Önceki durum (2026-10-17) — M3.8: korumalar iyileştirildi ve ölçüldü (alıntı–kaynak bağı, anlamsal çıkarım, başlık-sınırlı/spekülatif işaret, finans terimleri, yanlış pozitifler); bağımsız insan inceleme sayfaları hazırlandı; Ollama model konumu teşhis edildi (hiçbir şey değiştirilmedi). **Ciddi hata ilk geçişte 3 (hedef 0 karşılanmadı), düzeltmeli korumayla aynı çıktılarda 0 (bağımsız değil).** Model taslak yardımcısı olarak kalıyor. Önceki tur — M3.7: M3.6 hataları düzeltildi, aynı 24 olayla yeniden ölçüldü: ciddi hata 26→2, **E4 hedefi (0) KARŞILANMADI**; model taslak yardımcısı olarak kalmalı. Önceki tur — M3.6: Qwen3-8B kalite değerlendirmesi (24 olay, mock karşılaştırmalı): koşullu yeterli, rapora bağlanmamalı. Önceki tur — M3.5: yerel model (Ollama + Qwen3-8B, RX 6700 XT/Vulkan) projeye bağlandı; mock/DEMO korunuyor. Önceki tur — M3.4: Finnhub CANLI doğrulandı (HTTP 200, 1 istek); gerçek AI sağlayıcısı için hazırlık yapıldı (izin kaydı, hata sınıfları, DEMO ayrımı), sağlayıcı BAĞLANMADI. Önceki tur — M3.3: Finnhub anahtarı olmadığı için canlı test YAPILMADI; AI analiz altyapısı (şema, sağlayıcı arayüzü, mock, önbellek, arayüz) hazırlandı, gerçek AI bağlı değil. Önceki tur — M3.2: Guardian Open Platform şartları otomasyona izin vermediği için uygulanmadı; Finnhub adaptörü yazıldı (anahtar yok, canlı denenmedi); duyurular kural tabanlı sınıflandırıldı; şirket duyurusu↔haber ilişkisi yalnızca öneri._

## Mevcut durum

M1–M3.5 temel özellikleri çalışıyor. M3.9 analiz altyapısı uygulanmış durumda; Ollama-7 kalite değerlendirmesi açık ve composer varsayılan kapalı. M4 kapsamında olay bazında kaynak son alınma zamanı göstergesi eklendi. Analiz sağlayıcıları: **mock (DEMO)** ve **yerel model (Ollama/Qwen3-8B, 127.0.0.1)**; harici (3. taraf) AI sağlayıcısı bağlı DEĞİL. Canlı doğrulanmış kaynaklar: SEC EDGAR bildirimleri, EIA (`WCESTUS1`, revizyon takibiyle), resmî duyuru akışları (SEC, Federal Reserve) ve **şirketlerin kendi haber odası/IR akışları** (NVIDIA, AMD, Microsoft, Google, Apple). **Bağımsız editoryal haber kaynağı hâlâ yok:** Alpha Vantage `NEWS_SENTIMENT` ücretsiz anahtarla premium kapılı, **GDELT üç denemede de HTTP 429 verdi (makale alınamadı)**. Şirket akışları şirketin kendi açıklamasıdır (`single_source`). Analiz kullanıcı isteğiyle mock (DEMO) veya yerel Ollama üzerinden oluşturulur; otomatik analiz AÇIK (M10.51: zamanlanmış toplamadan sonra, çalıştırma başına en çok 3 yerel Ollama analizi); otomatik haftalık rapor üretimi yoktur.

## M10.66 — SEC EDGAR: NT 10-Q / NT 10-K (2026-12-17, CEO)

Kurul (HABA-110): "Evet, eklensin (Önerilen)". Not: `docs/review/m1066_nt_filings.md`.

- `sec_edgar.DEFAULT_FORMS` listesine `NT 10-K` ve `NT 10-Q` eklendi (boşluklu ad, tam eşleşme). `classify()` bu formları `late_filing_notice` / `document` olarak işaretliyor. Eskiden "yabancı ihraççı raporu" dalına düşerlerdi.
- Puan girdisi yok, gruplamaya ve haftalık rapora girmiyor. Doğrulama kapsamı: belgenin varlığı.
- NT formlarında EDGAR `reportDate` alanı dosyalama gününü veriyor (NVDA canlı veri). Bu yüzden "raporlanan tarih" yazılmıyor.
- EDGAR şartları yeniden okundu, değişiklik yok. Yeni kişisel bilgi eklenmedi.
- Testler: `tests/ingestion/test_m1066_nt_filings.py` (fikstür, ağ yok; sınıflandırma, form eşleşmesi, rapora girmeme). Backend 1607 geçti / 7 seçilmedi.
- NVDA NT 10-Q (2026-12-04, `0001045810-26-000095`) EDGAR'ın recent listesinde var. Tek salt okunur istekle kontrol edildi. DB'de yok. Zamanlanmış toplama (14 gün, SEC 60 dk'da bir) 2026-12-18 sonuna (UTC) kadar alır. Elle çekim yapılmadı.
- Bilinen sınır: belge, mevcut mekanizmayla habere bağlanmıyor; belgeler eşleşmeye girmiyor. Salt okunur "ilgili birincil belge" listesi önerildi, uygulanmadı. `NT 20-F` önerildi, eklenmedi.

## M10.65 — Nvidia 10-Q haberlerinin toparlanması (2026-12-17, CEO)

Kurul: "Nvidia 10-Q haberlerini toparlayalım". Plan ve zaman çizelgesi: `docs/review/m1065_nvidia_10q.md`.

- Envanter (salt okunur): 10-Q zincirinde ~25 canlı olay + ~20 belge. Haber kayıtlarında yalnız başlık var. Birincil kaynak olarak DB'de 10-Q (#943, 9 Ara, belge) ve 8-K (#944) bulunuyor. **NT 10-Q yok**: `sec_edgar.DEFAULT_FORMS` bu formu içermiyor.
- 4 gelişme. Her biri için tek asıl olay seçildi: G1 #577, G2 #597, G3 #756, G4 #970 (+ birincil belge #943).
- S283 (#597 ↔ #825) **reddedildi**. #825 M10.60'ta belgeye döndü (fiyat yazısı). Belge→olay dönüşümü için gerekçe yok. Yedek: `HaberTakip-backups/haber_takip_pre_m1065_s283_20261217_164712.db` (`integrity_check` ok). Kilit yoktu. Son durum: 9 `pending` (hiçbiri 10-Q ile ilgili değil), 156 `rejected`.
- Öneri dışı birleştirmeler, kurul onayıyla ("Evet, uygulansın") UYGULANDI. Yedek `HaberTakip-backups/haber_takip_pre_m1065_merge_20261217_165210.db`; gerçek DB kopyasında kuru çalıştırma plana birebir uydu; API doğrulaması: #597 43 / 8 kaynak, yönlendirmeler çalışıyor, S250/S283/S284 `rejected`, 9 `pending` / 156 `rejected`; haftalık 1–7 Ara 228 → 221 (#597 7., #577 9.), 8–14 Ara 238 → 236. Gruplar: #577 ← #578, #576; #597 ← #598, #599, #614, #595, #636; #756 ← #762, #775.
  - Kuru çalıştırma DB'nin geçici kopyasında yapıldı (`docs/review/m1065/m1065_merge.py`): 9 birleştirme, 11 kaynak, #597 33.5 → 43.
  - Hepsi `single_source` kalıyor (toplayıcı kaynaklar tek sayılıyor).
  - S250 ve S284 retleri korunuyor, hiçbir ret yeniden açılmıyor.
- Etkisi: 1–7 Ara haftasında 10-Q olayları 9 → 2, 8–14 Ara haftasında 3 → 1.
- Bilinen sınır: #829 (G3 konusu) daha önce zincirle G2'ye birleşmişti. Geri alınamaz.
- Kod değişikliği yok, test çalıştırılmadı (gerekmedi). EDGAR'a NT 10-Q/NT 10-K: kurul "Evet" dedi, ayrı görev M10.66.

## M10.64 — Canlı analiz kalitesi, kör ölçüm (2026-12-17, CEO + Review Analyst)

Rapor: `docs/review/m1064_live_quality.md`. Kurulun sözleri: "analiz kalitesini canlıda ölçelim". DB salt okunur; yeniden üretim, `human_labels` yazımı ve kod değişikliği yok.

- **Örneklem:** `ollama-15` analizleri #41–#50 (10; hepsi NVIDIA). Korumasız/korumalı ayrımı kayıttaki çıkarma gerekçeleriyle yapıldı: #41 korumasız, #42–#50 korumalı.
- **Kör küme (HABA-109):** 60 öğe; 39'u ekranda gösterilen, 21'i korumaların çıkardığı. Betikler `docs/review/m1064/` (`blind.py`, `unblind.py`, `RUBRIC.md`); öğeler, anahtar ve etiketler git dışı.
- **Sonuç:**
  - Gösterilen çıkarım+senaryo: C 3/16 (%19, GA %7–%43); lab %36 (GA %20–%57). Fark gösterilemedi.
  - Gösterilen tümü: C 11/39 (%28). Tahmin gerekçesi: C 3/8.
  - Boş tahmin 2/10; boş yorum bölümü 0/10.
- **Korumalar:**
  - Kaçırılan C'lerin hepsi dil kusuru, ekonomik yanlış okuma veya uydurma (AB → ABD mahkemesi); bunlar korumaların kapsamı dışında.
  - `similar` 5 çıkarmanın 4'ünde doğru; 1 A öğesini (ayna senaryo, muhtemelen `inference` etiketli) yanlış çıkardı.
  - `vague` 2/2 B. `polarity` canlıda 0; kör not #41'in iki senaryosuna B verdi, koruma bunları çıkarsaydı yanlış çıkarma olurdu.
- **Sınır:** küçük ve tek şirketli örneklem, tek değerlendirici.

## M10.63 — Türü boş olaylar: yerel model ile olay/değil denemesi (2026-12-17, CEO + Review Analyst)

Rapor: `docs/review/m1063_llm_event_filter.md`. Kurulun sözleri: "devam edelim kaldığımız yerden". DB yazımı yok.

- **Kod:** `analysis/event_filter.py` (`EventFilter` arayüzü, Ollama uygulaması, katı ayrıştırma, bozuk çıktı = olay kalır),
  `reclassify.llm_filter_eligible` + `rule_classification`, `tools/llm_event_filter.py` (salt okunur DB, `auto_analyze.lock`),
  `LLM_EVENT_FILTER_ENABLED=false`. Toplama yoluna bağlı değil, `--apply` yok.
- **Ölçüm:** M10.61 seti dev/test (34/35) + yeni kör 60 (HABA-106). Test + yeni kör: kesinlik 39/43, gerçek olay kaybı 4/38
  (açıklama haberleri: #669, #837, #1319, #1116). ~0,9 sn/öğe, 5,2 GiB VRAM.
- **Canlı kuru çalıştırma:** 595 → 254 belgeye aday; rapor 208 → 123, ilk 20'den 1 (#1056). Tahmini gerçek olay kaybı ~23
  (~10–56). 42 aday fiyat hareketi (kurul kararı: olay kalsın).
- **Testler:** `tests/test_m1063_event_filter.py` 11; backend 1593 geçti / 7 seçilmedi.
- **Kurul kararı (2026-12-17):** "Şimdi uygulama, bir tur iyileştir (Önerilen)": (a) kapalı, (b) uygulanmaz.
- **M10.63b:** `classify.PRICE_MOVE_HEADLINE` + `STATEMENT_HEADLINE` ön koşulları (ayar kümesinde istem seçeneğinden az kayıp: 0/51
  vs 1/51). Yeni kör set HABA-107 (80): kesinlik 22/25, kayıp 3/33 (#578, #219, #1236), duyarlılık %47. **Hedef (M10.62 düzeyi)
  karşılanmadı.** Canlı: 459 uygun, 190 aday, rapor 208 → 146, ilk 20'den 1. Testler 22; backend 1604 geçti / 7 seçilmedi.
- **Kurul kararı (2026-12-17):** "Kapalı kalsın (Önerilen)". Filtre KAPALI, mevcut kayıtlara uygulanmadı; kod salt okunur ölçüm aracı. M10.63 kapandı.

## M10.62 — Türü boş olaylar: blog, piyasa özeti, analist notu kuralları (2026-12-16, CEO)

- **Kurulun sözleri:** "Evet, görev aç" (M10.61 önerisinin 1. adımı; yerel model ve yeni tür bu dilimde yok).
- **Kurallar** (`classify.py`, yalnız içerik kuralı tür vermediğinde): `commentary.company_blog` (company_pr + blog kanalı URL'si, bülten/ürün sözcüğü yoksa; kanal listesi raporda), `roundup.wire_column`, `roundup.multi_index`, `commentary.analyst_rating`, `commentary.bank_view`. `official_rss` toplama anında da `classify_source(…, url)` kullanıyor; `reclassify` URL'yi yalnız tek kaynaklı olaya veriyor.
- **Ölçüm:** kör etiketlerle 30/30 `not_event` (gerçek olay 0); 147 dolu türlü olayda 1 kalıp eşleşmesi, tür değişen 0; son 30 günün 21 türlü bülteninde blog eşleşmesi 0 (daraltmadan önce 3).
- **Gerçek DB kuru çalıştırma** (kopyada, `--type-changes-only`): 151 event → document; haftalık rapor 274 → 230; ilk 5/10/20 değişmiyor; olası gerçek olay ~9 tekil (liste raporda). Kopyaya uygulanınca ikinci kuru çalıştırma 0.
- **Kurul kararı (2026-12-17):** "9 olası olay hariç (Önerilen)". #1297, #1346, #896, #980, #28, #310, #103, #1287, #880 olay kalır. Kalıcı hariç tutma `classify.KEEP_AS_EVENT_URLS` ile yapıldı: 9 kaynak URL'si, şema değişikliği yok, toplama ve `reclassify` aynı listeyi görüyor.
- **Uygulandı:** önce yedek alındı (`C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1062-apply.20261217-002027.db`, `integrity_check` ok). Gerçek DB kuru çalıştırması 142 verdi: 151'den yalnız bu 9 eksik, satırlar aynı. `--apply` ile 142 güncellendi; ikinci kuru çalıştırma 0; `integrity_check` ok. Canlı API: haftalık rapor 277 → 237 (yedekte 277, dünden beri yeni haber geldi); ilk 20 aynı sırada; dönem içindeki 4 hariç olay raporda, dokuzu da `event`.
- **Testler:** `tests/ingestion/test_m1062_rules.py` (39 test: olumlu/olumsuz, toplama yolu, kurul hariç tutması + `reclassify`); `test_m31_company_feeds.py` beklentisi güncellendi (blog.google yazısı artık belge). Backend **1582 geçti** / 7 seçilmedi (taban 1543).
- Rapor: `docs/review/m1062_rules.md`.

## M10.61 — Türü boş olaylar: kör örneklem değerlendirmesi (2026-12-16, CEO + Review Analyst)

- **Kurulun sözleri:** "Push'tan sonra 2(a) o zamanj".
- **Örneklem** (salt okunur; `docs/review/m1061/sample.py`, tohum 1061): 728 türü boş canlı olaydan (anlık görüntü) 100 olay, tarih (son 7 gün / öncesi) × kaynak türü tabakalı, orantılı. Kör anahtar ve ham etiketler repo içinde git dışı (`docs/review/m1061/key/`, `labels/`).
- **Kör etiketleme (HABA-103, Review Analyst):** yalnız başlık/yayıncı/kaynak türü/tarih/bağlantı; sayfa açılmadı. Gerçek olay 27 (%27, GA %19–%35, ~196 olay; 24 mevcut türe, 3 listede yok), olay değil 72, karar verilemez 1. company_pr tabakasında 25 öğenin 23'ü şirket blog/özellik yazısı.
- **Kurallar:** güncel `classify_source` 100 öğenin hiçbirine tür vermiyor (M10.60 kuralları zaten uygulanmış).
- **CEO okumasıyla kıyas:** M10.60 örnekleminin kurallardan sonra kalan 46 öğesinde CEO olay oranı %41, kör %27. Hoşgörülü yönde sapma var, örneklemler küçük.
- **Öneri (kurul kararı):** (1) kural dilimi: şirket blogu yayıncıları (Google blog / Microsoft Source / NVIDIA Newsroom, yalnız içerik kuralı tür vermediğinde), piyasa özeti ve analist notu kalıpları, evrende ~250 olay belgeye döner, 2/34 gerçek ürün yazısı kaybolur; (2) ardından (b) yerel model, yalnız ikili olay/değil için (bu 100 öğe test seti olarak yeterli, tür için değil); (3) yeni tür açılmasın (türsüz olay ~%3).
- Rapor: `docs/review/m1061_untyped_blind.md`. DB yazımı, kod/kural değişikliği, yerel model denemesi yok; test gerekmedi (kod değişmedi).

## M10.60 — Türü boş canlı olaylar: ölçüm ve kurallar (2026-12-16, CEO)

- **Kurulun sözleri:** "2ye geç o zaman devam edelim".
- **Ölçüm** (salt okunur; `docs/review/m1060_empty_types.md`): 934 canlı olayın 798'inde tür boş (son 7 gün 264). 776'sının puanı 30–39. Nedenler: 650'sinde hiçbir kural eşleşmiyor, 146'sında yalnız genel kelime var, 2'sinde kurallar çakışıyor. Yani sorun kapsam eksikliği; çakışma neredeyse yok.
  - 60 olaylık örneklem (tohum 1060): 40'ı olay değil (yorum, fiyat hareketi, analist notu, şirket blog yazısı), 15'i mevcut bir türe girmeli, 5'inin tür listesinde karşılığı yok (hizmet kesintisi, borç ihracı, yönetici ücreti, tesis genişlemesi). Bu 5'i için yeni tür açılmadı.
- **Kurallar** (`classify.py`):
  - `COMMENTARY_FALLBACK`: soru ile biten başlık, hisse + yüzde fiyat hareketi, "stock in focus / faces", analist notu, "analysts say". Bu kurallar **yalnız içerik kuralları tür veremediğinde** ve yalnız `news_aggregated` kaynaklarda çalışır, bu yüzden dolu tür değişmez.
  - `roundup.market_wrap`'a "S&P 500/Nasdaq/Dow/Wall Street Today" eklendi; `commentary.pundit`'e "Cramer" eklendi.
  - `content.congress_hearing`'e queried, probing, answered questions, contradicted fiilleri eklendi; yeni kural `content.product_available` ("available today", "out now", "Introducing", "Meet the new").
  - M7.2/M7.5/M3.2 kararlarıyla çelişen 3 aday **alınmadı**: "Why … stock fell", "AI/chip stocks …", "comes to the … app". Bunlar mevcut testlerin olumsuz örneklerini bozuyordu.
- **Gerçek DB, yalnız kuru çalıştırma** (salt okunur kopya üzerinde, `reclassify --type-changes-only`): 82 değişiklik.
  - 72 olay commentary/document'a, 1 olay roundup/document'a geçiyor.
  - 4 olay legal_regulatory oluyor (puan 33,5 → 43), 5 olay product_tech oluyor (puan 33,5 → 35).
  - **Dolu türü değişen olay yok.**
  - 10–16 Ara haftalık raporundan 33 olay çıkıyor (puanları 33,5–36,5; ilk 10'daki en düşük puan 43).
  - Elle okumada 82 değişikliğin 77'si açıkça doğru, 5'i tartışmalı (olayı fiyat tepkisi ya da soru biçiminde anlatan başlıklar).
- **Testler:** yeni `tests/ingestion/test_m1060_empty_types.py` (olumlu ve olumsuz örnekler, dolu türün korunması, eski kararların olumsuz örnekleri). Backend tam takım **1543 geçti / 7 seçilmedi** (önce 1509). Frontend değişmedi.
- **DB yazımı — kurul kararı (2026-12-16):** "82'sinin hepsi" (5 tartışmalı dahil) ve fiyat hareketi için "Eski karar kalsın" ("Why … stock fell/rose", "AI/chip stocks …" olay olarak kalır; kod değişmedi). **UYGULANDI:**
  - Yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1060_apply_20261216_204250.db` (`backup()`, `integrity_check` = ok). `ingest.lock` / `auto_analyze.lock` yoktu.
  - Aynı bayraklarla yeniden alınan kuru çalıştırma onaylanan 82'lik listeyle **bayt bayt aynı**; `reclassify --type-changes-only --apply` → 82 kayıt güncellendi (çıktı listesi de aynı); ikinci kuru çalıştırma **0**; `integrity_check` = ok.
  - API doğrulaması (`/api/report/weekly`, 10–16 Ara): 293 → 260 olay; çıkan 33 olayın hepsi belge listesinde, yeni giren yok; ilk 10 aynı; #1188/#1269/#1336 `product_tech` (35).
  - Sonrası: 868 canlı olayın 722'sinde tür boş (yeni toplanan haberler dahil).
  - Kayıtlar (yerel, git dışı): `docs/review/m1060/dry_type_changes_pre_apply.txt`, `apply_output.txt`, `dry_post_apply.txt`, `weekly_pre.json`, `weekly_post.json`.
- **Sınırlamalar:**
  - Kuralların kapsamı düşük: örneklemdeki olay olmayan yazıların ~%33'ünü yakalıyor. ~716 olayın türü boş kalacak.
  - Örneklem etiketleri CEO'nun kendi okuması; kör değerlendirme yapılmadı.
  - Yeni gelen haberlere bu kurallar zaten uygulanıyor (ingestion aynı sınıflandırıcıyı kullanıyor).

## M10.59 — `reclassify` birleşmiş olayların türünü bozmasın (2026-12-16, CEO)

- **Kurulun sözleri:** "Evet, görev aç" (M10.58 uyarısına yanıt).
- **Kök neden:** `reclassify` türü yalnız `e.title` (korunan olayın başlığı) ile hesaplıyor ve puan girdilerini de bu başlıktan sıfırdan kuruyordu (`provisional_inputs_for_title`). Birleşmede taşınan türler (M10.58) ve `merged_inputs` ile alınan en yüksek girdiler kayboluyordu. #826 için korunan başlık tür vermiyor (ama 18 kaynağın 10'u `legal_regulatory` veriyor) → tür boşa, puan 58 → 33.5.
- **Düzeltme** (`app/ingestion/reclassify.py`, `_source_backed_type`): Olay çok kaynaklıysa, türü doluysa ve başlık sınıflandırması `kind=event` ama boş tür veriyorsa, kaynak başlıklarından biri hâlâ aynı türü veriyorsa olay ATLANIR: tür, `kind`, not ve `score_inputs`/puan olduğu gibi kalır. `regroup.apply`'daki "bilinen tür ezilmez" kuralıyla tutarlı.
  - Seçim gerekçesi: "dolu türü asla boşa çekme" kuralı kaldırılmış/daraltılmış bir sınıflandırma kuralının yanlış pozitifini sonsuza dek bırakırdı. Kaynak desteği aranınca hiçbir kaynak türü desteklemiyorsa eski davranış sürer (testli).
  - Tek kaynaklı olaylar ve dolu → başka dolu tür / belge değişiklikleri aynen eskisi gibi.
- **Gerçek DB, yalnız kuru çalıştırma** (`--apply` yok):
  - `reclassify --type-changes-only`: önce 3 (#252, #826, #839) → sonra **0**.
  - `reclassify` (bayraksız; puan/not farklarını da listeler): önce 99 → sonra 96; çıkanlar tam #252/#826/#839, yeni giren yok. Kalan 96 kayıt tür değişikliği DEĞİL, yalnız puan/not farkı (M10.24 duyuru türü puanları vb.; M10.29'dan beri `--type-changes-only` bu yüzden kullanılıyor). Yeni fark yok.
- **Testler:** 2 yeni test (`tests/ingestion/test_reclassify.py`): #826 benzeri birleşik olay iki modda da değişiklik göstermez, `--apply` tür/puan/girdileri korur; kaynak desteği yoksa tür yine boşa çekilir. Backend tam takım **1509 geçti / 7 seçilmedi** (önce 1507). Frontend değişmedi.
- **Sınırlamalar:** Koruma yalnız "boşa çekme" durumunu kapsar; çok kaynaklı olayda başlık başka dolu tür verirse tür değişir ve puan başlıktan yeniden hesaplanır (bugün gerçek DB'de böyle bir kayıt yok). M10.58 sınırlaması (`grouping_service` ekleme yolu türü taşımıyor) açık.

## M10.58 — Bekleyen birleştirmeler, #778 yanlış gruplama, #826 boş tür (2026-12-16, CEO)

- **Kurulun sözleri:** "önerindeki sırayla ilerleyelim"; birleştirme yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03).
- **Birleştirme önerileri** (`docs/review/merge_decisions_2026-12-16.md`):
  - Yedekler: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1058_merge_review_20261216_135354.db` ve `…\haber_takip_pre_m1058_s297_reject_20261216_170925.db`. İkisinde de `integrity_check` = ok.
  - 12 öneri vardı (görev 10 diyordu; S295/S296 sabah eklenmiş). Kuru çalıştırmada (`GET /api/grouping/review`) yönler planla aynıydı.
  - Sonuç: 2 birleştirme (S279 #67 ← #195, S282 #595 ← #694) ve 9 ret. Sonradan gelen S297 de reddedildi. S283 (#597 ↔ #825) belirsiz olduğu için beklemede.
  - Son durum: 1 `pending`, 155 `rejected`. Daha önce reddedilmiş öneri açılmadı.
- **#778, kök neden:** İki kaynak da Investing.com'un günlük "… - What's moving markets" bülteni: 8 Ara (#778) ve 9 Ara (#877). `roundup.market_wrap` kuralı bu kalıbı tanımadığı için ikisi de olay oldu. M10.40 yeniden gruplaması onları birleştirdi: tür bilinmiyordu, başlık benzerliği 0.54'tü ve üç ortak nadir sözcük vardı (decision, filing, moving). "moving" dizinin adından geliyor.
  - **Düzeltme:** `classify.py` `roundup.market_wrap` kuralına `what's moving (the) markets` eklendi.
  - **Etki:** `reclassify --type-changes-only` kuru çalıştırmasında tam 1 kayıt değişiyor: #778 olaydan `roundup/document` olur (puan 33.5 → 0). Olayı bölmek gerekmiyor, çünkü iki kaynak da olay değil.
- **#826, kök neden:** Sınıflandırıcı türü bilerek boş bıraktı: `export_control` ile `legal_regulatory` çakıştı. Birleştirmede `regroup.apply` şirket, sektör, ülke ve sembolleri birleştiriyor ama `event_type`'ı taşımıyordu. Bu yüzden #828'in `legal_regulatory` türü kayboldu.
  - **Düzeltme:** Korunan olayın türü boşsa taşınan olayın türü alınır. Bilinen tür hiçbir zaman ezilmez. Puan değişmez, çünkü puan türden değil `score_inputs`'tan hesaplanıyor.
  - **Aynı durumdaki diğer olaylar:** #252 (#317 `partnership_deal`'dan) ve #839 (#840 `legal_regulatory`'den).
  - **Genel tablo:** Canlı olayların büyük çoğunluğunda tür boş (16 Ara itibarıyla 797). Bunlar sınıflandırıcının hiçbir kuralının eşleşmediği kayıtlar; birleştirmeden gelmiyor.
- **DB yazımı — kurul kararı (2026-12-16):** İki soru için de "Evet, uygulansın (Önerilen)". Yazım yedekten sonra, kilit yokken yapıldı. Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1058_db_fixes_20261216_182333.db` (integrity ok).
  - (a) Uygulamadan hemen önce aynı bayraklarla kuru çalıştırma yeniden yapıldı: yalnız #778. `reclassify --type-changes-only --apply`: 1 kayıt güncellendi, #778 artık `roundup/document`, puan 0.
  - (b) Yalnız `event_type` yazıldı: #826 ve #839 `legal_regulatory`, #252 `partnership_deal`. Her biri 1 satır; başka alan veya kayıt değişmedi.
  - API doğrulaması: üç olayın türü dolu, puanlar aynı (58, 43, 33.5). #778 belge oldu ve 2–8 Ara haftalık raporunda yok (319 olay).
  - **Uyarı:** Yazımdan sonraki kuru çalıştırma 3 kayıt gösteriyor. `reclassify` türü yalnız korunan olayın başlığından hesapladığı için, biri `reclassify --type-changes-only --apply` çalıştırırsa bu 3 tür yeniden boşalır ve #826'nın puanı 58 → 33.5'e düşer. Zamanlanmış görevler bu aracı çağırmıyor. Bundan sonraki `reclassify --apply` çalıştırmalarında bu 3 olay hariç tutulmalı ya da araç birleşmiş olayları atlayacak şekilde düzeltilmeli (karar verilmedi).
- **Testler:** Temel 1504 geçti. Değişiklikten sonra 1507 geçti / 7 seçilmedi (3 yeni test). Frontend değişmedi.
- **Sınırlamalar:**
  - Haber ekleme yolu (`grouping_service`, attached) da gelen makalenin türünü boş olaya taşımıyor. Bu görevde dokunulmadı.
  - Nvidia 10-Q gecikmesi haberleri birçok olaya dağılmış durumda (karar kaydındaki nota bakın).
  - `frontend/package-lock.json`'daki tek satırlık değişiklik (`"peer": true` silinmiş) bu görevin işi değil; dokunulmadı.

## M10.57 — Daha güçlü yerel model denemesi (2026-12-16, CEO)

- **Kurulun sözleri:** "Evet, (c) denensin"; indirme için "Yalnız qwen3:14b".
- **Ölçüm** (`docs/review/m1057_model_eval.md`): `qwen3:14b` (Q4_K_M, Apache 2.0) ile `qwen3:8b` taban. Aynı 18 olay, istem `ollama-15` + M10.56 korumaları, modele özgü ayar yok. DB salt okunur; analiz kaydedilmedi.
- **Kaynak:** 14B `ollama ps` 9,7 GB, %100 GPU, CPU'ya taşma yok. Süre medyanı 29,7 sn (8B 15,9), en uzun 45,5 sn, soğuk yükleme 123 sn. 15 dakikalık otomatik analiz turuna (3 analiz) sığar.
- **Kör değerlendirme** (Review Analyst, HABA-98; 55 öğe, model adı yok): 8B A 2 / B 19 / C 15 (%42 C), 14B A 3 / B 7 / C 9 (%47 C). 14B'de ekonomik yanlış okuma 0 (8B 8) ve tahmin gerekçelerinde 3 A (8B 0). Ama 14B senaryo yazmadı (0), 12/18 olayda çıkarım/senaryo yok (8B 6/18), boş tahmin 8/18 (8B 4/18). En sık çıkarma nedeni kaynakta birebir bulunmayan alıntı (18).
- **Öneri:** 8B kalsın. Kod, `.env.example`, `backend/.env` ve zamanlanmış görev değişmedi; otomatik analiz `qwen3:8b` ile sürüyor.
- **Çakışma:** ölçüm boyunca `auto_analyze.lock` ölçümdeydi; 12:00 turunda otomatik analiz "atlandı" diye geçti (aday da yoktu).
- **Git dışı:** `docs/review/m1057/` (`.gitignore`'a eklendi; ham çıktılar, kod kopyası, kör anahtar).
- **Testler:** kod değişmedi; pytest çalıştırılmadı (yalnız belge ve `.gitignore`).
- **Kurul kararı:** "8B kalsın, 14B kalsın". Otomatik analiz `qwen3:8b` ile sürüyor; `qwen3:14b` diskte duruyor (9,3 GB), kullanılmıyor. Görev kapandı.
- **Açık kalan (karar verilmedi):** 14B için istem uyarlama denemesi (alıntıyı birebir kopyalama, senaryo, kaynak adını çevirmeme) seçenek olarak raporda duruyor; görev açılmadı.

## M10.56 — Çıkarım ve senaryo kalitesi (2026-12-16, CEO)

- **Kurulun sözleri:** "Çıkarım ve senaryo kalitesini arttır."
- **Rubrik** (önce yazıldı): somut / dayanaklı / tutarlı / yeni / dil; A iyi, B zayıf, C kusurlu (`docs/review/m1056_quality_eval.md` §1).
- **Denenen `ollama-16`** (yalnız ölçüm): çıkarım + senaryolar ayrı model çağrısında, yapılandırılmış senaryo (koşul / sonuç / etkilenen / iyi-kötü, metni kod birleştirir), Acme iyi/kötü örnek çiftleri. 18 olay, 3 deneme, DB'ye yazılmadı.
- **Kör değerlendirme** (Review Analyst, HABA-96; 93 öğe, sürüm adı yok, karışık sıra): `ollama-15` A 3 / B 13 / C 10 (%38 C), `ollama-16` A 6 / B 33 / C 28 (%42 C). **Hedef (%10 altı C) tutmadı.** Yeni sürüm boş bölümleri kapattı (çıkarım/senaryosuz olay 6 → 0, olumsuz senaryo 1 → 16) ama ekrandaki kusurlu öğe sayısını 10 → 28 artırdı. Kusurların çoğu 8B modelin ekonomik muhakemesi (yanlış ilişki/mekanizma, kaynakta olmayan olgu); sözcük korumasıyla yakalanamıyor. Süre medyanı 17,1 → 18,9 sn.
- **Karar (CEO, kurul görev metnine göre):** istem ve sağlayıcı **`ollama-15`'e geri alındı**. `ollama-16` çalışma ağacında yalnız 11:06–11:09 (yerel) arası vardı; o arada zamanlanmış tur yok, DB'de `ollama-16` analizi yok (en büyük analiz kimliği 41). Kod yedeği `docs/review/m1056/ollama16_code/` (git dışı).
- **Kalan değişiklik — 3 dar koruma** (`strict.py`, `service.py`; yalnız `inference`/`scenario_*`; M10.53/M10.55 kuralları aynı): `polarity` (senaryo sonucu ya da kısıtlama koşulu etiketin tersi — analiz #41'in iki senaryosunu yakalıyor), `vague` (yönsüz "etkileyebilir"), `similar` (önceki yoruma ≥%60 kök benzerliği; olumlu/olumsuz senaryo çifti muaf). `ollama-15` çıktısında C oranı %38 → %36; kör notlu A öğesi çıkarılmadı; kayıtlı analizlerde yalnız #41 yakalanıyor. `prompt_version` değişmedi; kayıtlı analizler yeniden üretilmedi.
- **Git dışı:** `docs/review/m1054/*.json`, `docs/review/m1055/*.json`, `docs/review/m1056/` (`.gitignore`; yayıncı özetleri içerir).
- **Testler:** backend 1504 geçti / 7 seçilmedi (yeni `test_m1056_scenarios.py`). Arayüz değişmedi; vitest/`tsc`/`oxlint`/ekran görüntüsü gerekmedi.
- **Sonraki adım (kurul kararı):** istem `ollama-15`'te kalsın mı? Seçenekler raporda (§6): (a) `ollama-15` + yeni korumalar (şimdiki durum), (b) `ollama-16` (daha çok ama aynı oranda kusurlu öğe), (c) daha güçlü yerel model denemesi (ayrı görev).

## M10.55 — İşaretli çıkarım, senaryolar, uydurma karar koruması (2026-12-16, CEO)

- **Kurulun sözleri:** "evet" (işaretli çıkarım + senaryo kuralı + dar uydurma sonuç koruması + aynı 18 olayda ölçüm, tek görev).
- **İstem `ollama-15`:** niyet/neden/olası sonuç yalnız zorunlu `inferences` alanında (1–2 öğe; çekinceli, alıntılı, kaynağa atıfsız); mümkünse olumlu+olumsuz "Eğer … -abilir" senaryosu. Tahmin istemi değişmedi. `kind="inference"` denemesi modelce kullanılmadı (0–1 öğe), bu yüzden ayrı alan seçildi (ölçüm §3).
- **Şema/arayüz:** `Interpretation.kind` += `inference` (SCHEMA_VERSION aynı); "3. Yapay zekâ yorumu" içinde "Yapay zekâ çıkarımı (kaynakta yazmıyor)" başlığı.
- **Korumalar:** `intent_cause_problem(..., kind)` — çıkarım türünde niyet/neden serbest, kaynağa atıf çıkarılır; `INTENT` "amacıyla"yı artık yakalıyor; yeni `fabricated_outcome` — kaynakta aynı yönde faiz kararı yoksa çekincesiz "faiz … sabit tuttu/artırdı/indirdi" yorumdan ve tahminden çıkarılır (gerçek örnekler A11, #916; #1021 doğru geçer).
- **Ölçüm (salt okunur):** `docs/review/m1055_inference_eval.md`. 18 olay: boş yorum 3 → 1, kalan yorum 32 → 56, kalan senaryo 1 → 10, çıkarım 34 ham → 16 kalan (16/16 işaretli, alıntılı, çekinceli, atıfsız; içerik A 6 / B 5 / C 5), boş tahmin 3 → 4 (#916 uydurma doğru çıkarıldı), süre medyanı 12,9 → 17,1 sn. Kayıtlı 151 öğede yeni koruma 2 öğe yakaladı (A11 tahmini M10.50'de unsupported; A27 zaten çıkarılmıştı), etiketli "supported" öğelerde yanlış pozitif 0 (M10.50 etiketleri Review Analyst agent'ınındır).
- **Açık kalanlar:** kalan çıkarımların ~%31'i dil/anlam kusurlu; çıkarımların çoğu gerçek niyet değil koşullu senaryo; tahminde #8 "gelirleri artırır" uydurması ve #996 niyet ifadesi kaçıyor (kapsam dışı); karşı argümanda "belirtmektedir" atfı; bağlam payı en uzun olayda ~110 token.
- **Otomatik analiz #41** (olay #1292, `ollama-15/ctx4096`, 2026-12-15 21:01 UTC) bu çalışma ağacıyla üretildi; kurul kararı "yeniden üretilsin (yedekten sonra)": salt okunur yeniden üretim aynı girdi özetini ve birebir aynı yorum/tahmini verdi (sıcaklık 0, kod o saatte son hâlindeydi); yazmak önbellek isabeti olacağı için DB'ye dokunulmadı, yedek gerekmedi. Mevcut analizler yeniden üretilmedi; A11 ekranda eski hâliyle duruyor.
- **Testler:** backend 1499 geçti / 7 seçilmedi; vitest 163 geçti; `tsc -b` ve `oxlint` temiz. Ekran görüntüleri `docs/review/m1055_event417_{1280,390}_{light,dark}.png` (DB kopyası üzerinde, gerçek DB'ye yazılmadı).
- **Kurul kararı (2026-12-16):** `ollama-15` kalsın. **Sonraki adım:** yok (görev kapandı); açık kalanlar yukarıda.

## M10.54 — Analiz istemi düzeltmesi (2026-12-15, CEO)

- **Kurulun sözleri:** "Evet, görev aç". Korumalara dokunulmadı, DB'ye yazılmadı, mevcut analizler yeniden üretilmedi, `backend/.env` ve `collect-due.cmd` değişmedi.
- **İstem (`prompts.py`, `ollama-14`):** tahmin isteminde "gelir, talep, maliyet…" listesi yerine iki kurgu (Acme) örnek cümle; gerekçe yalnız seçilen yönü savunur; girdide olmayan sonuç/olgu yasağı. Yorum isteminde "olası" çekince önerisi kaldırıldı, "olası olarak" yasak, niyet/amaç örnekleri, kaynakta olmayan sonuç yasağı.
- **Ölçüm:** `docs/review/m1054_prompt_eval.md` (18 olay × eski/yeni × 2 koşu, yerel Ollama, salt okunur; ham çıktı ve betikler `docs/review/m1054/`). Boş tahmin 18/36 → 6/36, boş yorum 10/36 → 6/36, kalan yorum 52 → 64, kalan tahmin 18 → 30; yön çelişkisi 6 → 0, mekanizma listesi 2 → 0, "olası olarak" 10 → 0; süre medyanı ~12 sn (değişmedi). İki koşu sıcaklık 0 nedeniyle özdeş.
- **İlk deneme geri çekildi:** liste kaldırılıp örnek konmayınca model gerekçelerin 11/17'sinde çekinceye döndü ve uzayan yorum istemi #244'te bağlamı aştı; son sürümde düzeltildi (yorum istemi eskiden ~70 token uzun).
- **Kalan sorunlar:** #916 tahmini "faizlerin sabit kalacağı belirtilir" diyor (kaynakta yok; A11 ile aynı yanlış) ve artık **korumadan geçiyor**; #8 "gelirleri ve kârları artırır" desteksiz; #996 tahminde niyet ("planlıyor"); #617 çekinceli tahmin; yorumlarda en sık çıkarma hâlâ niyet/neden-sonuç (18). Bunlar koruma tarafında ele alınabilir (kurul kararı).
- **Önbellek:** yeni sürüm mevcut 23 analizi "bayat" gösterir, ama `auto_analyze` yalnız hiç `ollama` analizi olmayan olayları seçtiği için toplu yeniden üretim olmaz (yeni test `test_prompt_version_change_does_not_trigger_bulk_regeneration`). **Yeni istem çalışma ağacında olduğu için bir sonraki zamanlanmış otomatik analizde kullanılır** (yalnız yeni olaylar).
- **Testler:** backend 1490 geçti / 7 seçilmedi (yeni `tests/test_m1054_prompt.py`, `test_m39_compose.py` sürüm beklentisi `ollama-14`). Frontend değişmedi.

## M10.53 — Boş analiz bölümleri: durum mesajı + aklama/Fed koruma düzeltmesi (2026-12-15, CEO)

- **Kurulun sözleri:** "Önce düzeltmeler" (M10.52 öneri 1 → 2). Otomatik analiz bu görevde açılmadı; istem düzeltmeleri kapsam dışı.
- **Arayüz:** "3. Yapay zekâ yorumu" boşsa ve "4. Tahmin" boşsa `notice` kutusu: korumalar çıkardıysa "Model N yorum/tahmin üretti; korumalar bunu/hepsini çıkardı (ayrıntı: 6. bölüm)" + tekilleştirilmiş gerekçeler; kayıt yoksa "üretmemiş görünüyor … (nedeni kaydedilmemiş)". Eski şemalı tahmin notu aynı kaldı.
- **API:** `Unknown.layer` (koruma kaydının bölümü). Yeni analizlerde `drop()` yazar; eski kayıtlarda okuma anında soru etiketinden çıkarılır (`service._guard_layer`; gerçek DB'deki 65 kaydın hepsi eşlendi). DB'deki analizler değişmedi; şema sürümü değişmedi (analizler bayatlamaz).
- **Korumalar:** `concepts.py` "kara para" `\baklama`, "saklama (custody)" `\bsaklama|\bemanet`; kaynak kalıpları da sözcük başına bağlı ("yasaklama" kara parayı veya saklamayı dayanaklandırmaz). `guards.ALIASES = {"fed": "federal reserve"}` iki yönlü. Gerçek veride başka kanıtlı eşdeğer çift bulunmadı ("Başkanı"/#1094 unvan, eklenmedi).
- **Ölçüm (salt okunur):** `docs/review/m1053_guard_fix.txt`. Ad/kavram korumasıyla çıkarılmış 25 kayıttan **4'ü artık çıkarılmıyor** (#476 yorum, #617 yorum + tahmin, #1021 tahmin); tutulan 106 öğeden yeni çıkarılan 0. Bu 4 öğenin M10.50 **agent** etiketleri: supported 0, unsupported 3, undecided 1 — korumanın gerekçesi yanlıştı ama öğeler başka nedenlerle zayıf.
- **Testler:** `tests/test_m1053_guard_fix.py` (8, gerçek metinler), `src/m1053.test.tsx` (2). Backend **1487 geçti / 7 seçilmedi**; vitest **163 geçti** (makine yükteyken bir çalıştırmada 1 test zaman aşımıyla düştü, ardışık 3 çalıştırma temiz); `tsc -b` ve `oxlint` temiz.
- **Ekran görüntüleri** (headless Edge/CDP, ayrı backend 8001 gerçek DB'nin kopyasıyla, Vite 5174; bölüm 3–4 kırpılmış): `docs/review/m1053_event130_{1280,390}_{light,dark}.png` (boş yorum + boş tahmin), `m1053_event1021_*` (boş tahmin, "Reserve" gerekçesi — kayıtlı analiz değişmediği için eski gerekçe görünüyor). Geçici Vite ayarı silindi.
- **Sınırlar:** düzeltme yalnız YENİ üretilen analizlere etki eder. Modelin şemaya uymayan tahmin öğesi hâlâ iz bırakmadan atlanıyor (`providers/ollama.py`); bu durumda mesaj "üretmemiş görünüyor" der. Ölçümde alıntı/`strongest_counter`/yön saklanmadığı için bazı sonraki denetimler yeniden çalıştırılamadı.
- **Sonraki adım:** HABA-90 (otomatik analiz) açma kararı kurula; istem düzeltmeleri (mekanizma listesi, "olası olarak") ayrı dilim.

## M10.51 — Yerel Ollama analizlerinin otomatik üretimi (2026-12-15, CEO)

- **Kurulun sözleri:** "tuşa basıp ollama ile analiz ben manuel oluşturuyorum ya şuan. bunu otomatik oluşturması gerekiyor ona geçelim."
- **Mevcut yol:** düğme `POST /api/events/{id}/analysis` → `service.generate`; önbellek anahtarı `(event_id, input_hash)` (kaynak/başlık/sürüm değişince yeni satır, eski analiz "bayat" görünür); tahmin ayrı ikinci model çağrısı; başarısız çağrı yazılmaz; yalnız `kind=event`.
- **Ölçüm (izinli, yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1051-measure.20261215-161810.db`):** #1091 14,6 sn (analiz #24), #1134 14,5 sn (#25), #1094 15,4 sn (#26); #1021 zaten önbellekteydi. Eski 21 analiz: medyan 32 sn, en uzun 111 sn.
- **Tasarım:** canlı `kind=event`, olay tarihi rapor penceresinde (son 7 gün, UTC), önem ≥ 40 (arayüzün "orta" sınırı; son 7 günde 18 olay, ~günde 3; ≥35 → 36, ≥30 → 252), bu sağlayıcıyla **hiç** analizi olmayan; puana göre sıralı. Bayatlayan analiz yeniden üretilmez (gereksiz GPU; düğme kalır). Uygun kaynağı olmayan olay model çağrılmadan atlanır. Çalıştırma başına en çok 3 (`AUTO_ANALYSIS_MAX_PER_RUN`). Olay başına en çok 2 başarısız deneme (`backend/auto_analyze.attempts.json`); Ollama yanıt vermezse çalıştırma durur, kapalıysa sessizce atlanır (çıkış 0). Ayrı tek çalıştırma kilidi `backend/auto_analyze.lock` (1 saatte bayat). Yazma, düğmeyle aynı tek kısa INSERT.
- **Ne zaman (öneri):** `scripts/collect-due.cmd` içinde toplamadan SONRA bir satır (`auto_analyze --apply`). Sıralı çalıştığı için toplamayla aynı anda yazma (`database is locked`) olmaz; ayrı zamanlanmış görev veya backend içi kuyruk gereksiz karmaşıklık. **Henüz eklenmedi** (zamanlanmış görev değişikliği kurul onayı ister).
- **Boş/kusurlu çıktı:** otomatik analiz manuelle aynı kaydedilir ve aynı görünür (M10.52 bulguları ayrı görevde düzeltilecek; düzeltmeler girdi özetini değiştirirse analizler "bayat" görünür, otomatik yeniden üretim yok).
- **Kuru çalıştırma (gerçek DB, salt okunur):** 13 aday, 0 atlanan; tahmini 3,2–13 dk GPU; ilk çalıştırmada #916, #917, #1092.
- **Testler:** `tests/test_m1051_auto_analyze.py` 7 test; backend **1479 geçti / 7 seçilmedi** (tam takım). Arayüz değişmedi (vitest çalıştırılmadı).
- **Sınırlar:** `AUTO_ANALYSIS_ENABLED` gerçek `backend/.env`'de açılmadı; toplu üretim çalıştırılmadı. Yalnız SQLite. Aynı anda düğmeyle aynı olay analiz edilirse benzersiz kısıt ikinciyi reddeder; araç bunu "atlandı" sayar (deneme sayılmaz), ama GPU süresi bir kez boşa gider. Sağlayıcı hataları yalnız `ingest.log`'a yazılır.
- **Kurul kararı (2026-12-15):** "Önce düzeltmeler". Otomatik analiz şimdi AÇILMAYACAK (`backend/.env` ve `collect-due.cmd` değişmedi). Önce M10.53 (M10.52'nin 1. ve 2. önerileri: boş bölüm durum mesajı + `aklama/saklama` ve "Fed" ↔ "Federal Reserve" koruma düzeltmesi).
- **AÇILDI (kurul: "Evet, aç", M10.53 bittikten sonra):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1051-enable.20261215-203507.db`; `backend/.env`'ye yalnız `AUTO_ANALYSIS_ENABLED=true` eklendi; `scripts/collect-due.cmd`'de toplamadan sonra, tahmin takibinden önce `auto_analyze --apply` satırı (Task Scheduler görevi değişmedi). Kuru çalıştırma planla tutarlı: aynı ilk 3 (#916, #917, #1092), aday 13 → 14 (bugün gelen #1258).
- **İlk elle `--apply`:** 1 dk 32 sn; #916 → analiz #27 (57,8 sn), #917 → #28 (14,3 sn), #1092 → #29 (16,5 sn); hata yok, kalan 11. Boş bölümler: #27 ve #28'de tahmin boş (kalite denetimi: gerekçe iki yön söylüyor; #27'nin tahmini ayrıca Fed'in faizi "sabit tuttuğunu" yazıyordu, A11 ile aynı yanlış); #29'da yorum boş (3 yorum çıkarıldı: 2 niyet/amaç dayanağı yok, 1 kaynakta olmayan kavram), tahmin 1 (NVDA ↓ 1 hafta). M10.53 durum mesajları bu bölümlerde görünür.
- **Sonraki adım:** ilk 24 saatte `backend/ingest.log` ve `auto_analyze.attempts.json` kontrolü (hata/tekrar deneme, süre).

## M10.52 — Bazı analizlerin boş dönmesinin nedeni (2026-12-15, CEO)

- **Kurulun sözleri:** "ayrıca bazı analizler boş dönüyor onun sebebini araştıralım". Salt okunur inceleme: DB `mode=ro`, yeniden üretim yok, kod değişikliği yok.
- 19 güncel DEMO olmayan analiz (ekranda 16'sı görünüyor, 3 olay artık belge). Tamamen boş analiz **0**; olgu/iddia/karşı argüman/bilinmeyen koddan üretildiği için hep dolu.
- **Tahmin boş: 11.** Hepsinde model 1 tahmin üretti, korumalar çıkardı (kavram 4, özel isim 3, kalite 4). Kesin yanlış pozitif 2: `aklama`/`saklama` "yasaklama" içinde eşleşiyor; "Fed" ↔ "Federal Reserve" eşleşmesi yok. 2 kalite çıkarması istemin verdiği mekanizma listesinin kopyalanmasından.
- **Yorum boş: 4.** 3'ü eski istemde "alıntı kaynakta yok", 1'i "olası olarak" (istem "olası"yı çekince olarak öneriyor). Arayüz yorumsuz bölümü mesajsız bırakıyor; tahmin bölümü çıkarma nedenini söylemiyor.
- Sağlayıcı hatası/zaman aşımı kaydedilmiyor ve yalnız konsola yazılıyor, sıklığı ölçülemedi. Eski istemli analizlerde "kaynaklar değişti" bandı yanıltıcı.
- Öneri sırası (kurul kararı bekleniyor): 1) arayüzde "korumalar çıkardı" durum mesajları; 2) `aklama/saklama` + Fed eşdeğerliği; 3) istem düzeltmeleri (ölçümle, M10.51 ile birlikte). Ayrıntı: `docs/review/m1052_empty_analyses.md`.

## M10.50 — `#/review` öğelerinin etiketlenmesi (2026-12-15, Review Analyst)

- **Kurulun talimatı:** "bu review sekmesinin değerlendirilmesini o agent'a bırakalım"; etiketlerin yeri için "human_labels'a yazsın".
- **Yedek** (ilk yazımdan önce, `backup()`, `integrity_check` = ok): `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1050_labels_20261215_155115.db`.
- **142 / 142 öğe etiketlendi, 0 atlandı** (başlangıçta etiketli öğe yoktu). Yazımlar yalnız `POST /api/review/labels` ile yapıldı; SQL yazımı ve başka tabloya dokunma yok. Her not `[Review Analyst]` ile başlıyor; bunlar agent etiketidir ve kurul ekrandan değiştirebilir.
- **`/api/review/summary` (M10.50b sonrası):** yorum 13/9/3/3, izleme 41/4/3/6, tahmin 3/4/1/0, koruma çıkardı 11/19/12/10 (sıra: supported/unsupported/bad_language/undecided). Toplam: 68/36/19/19 (ilk yazımda 64/36/23/19).
- **Okuma:** 113 öğe makale okunarak, 29 öğe yalnız başlık/özetle değerlendirildi. Economic Times ve Times Now otomatik okumayı reddetti; Bangkok Post bir lisans kapısına yönlendirdi ve yönlendirme izlenmedi.
- **CEO ön etiketleriyle (M10.48) uyuşma:** 120/142 (ilk yazımda 124/142; 4 fark kurul kararından). Diğer 18 farkın 15'i makale okununca çıktı.
- **Bulgular:** Korumanın çıkardığı 52 öğenin 11'i destekli (fazla katı). Korumadan geçen 90 öğenin 24'ü desteksiz ya da bozuk dilli. En ciddi örnek A11 tahmini: "Fed faizi sabit tuttu" diyor, oysa birincil kaynakta faiz 1/4 puan artırılmış. Kavram ve özel isim korumaları yalnız başlığa baktığı için A18'deki 'Çin' ve A21'deki 'SEC' kaynakta yok sayılmış.
- **M10.50b — kurul kararı (2026-12-15): "supported sayılsın".** İçeriği doğru, yalnız bölge adı İngilizce kalmış 4 öğe (A6-izleme#0, A7-izleme#0, A7-koruma#2, A7-koruma#4) API ile `supported` olarak yeniden yazıldı; not: "Kurul kararı: İngilizce bölge adı tek başına bad_language sayılmaz." Başka etiket değişmedi. Önceki yedek (`backup()`, `integrity_check` = ok): `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1050b_relabel_20261215_160039.db`.
- **Sınırlamalar:** tek değerlendirici (agent), bağımsız insan etiketi değil. 29 öğe yalnız başlığa dayanıyor. A10'da 8-K'nın ekleri okunmadı. Kod, test ve yapılandırma değişmedi; test çalıştırılmadı (gerek yok).

## M10.49 — Haftalık rapor penceresi: bu hafta haberi süren eski olaylar (2026-12-15, CEO)

Kurul: "Evet, görev aç" (M10.45 raporundaki öneriye). Salt okuma/sorgu değişikliği; gerçek DB'ye yazılmadı, şema değişmedi.

- **Kural** (`routers/events.py` `_continuing`, `CONTINUING_MAX_DAYS = 7`): rapor penceresi varken, olay tarihi pencere başından en fazla 7 gün önce olan ve pencere içinde **gerçek yayın zamanlı** (`published_at_estimated=False`) en az bir kaynağı bulunan olaylar. Diğer rapor filtreleri aynen uygulanır; yalnız `kind=event`. Olay tarihi, puan, doğrulama ve gruplama değişmez.
- **Neden yayın zamanı:** sisteme alınma zamanı toplayıcının ne zaman çalıştığını gösterir, haberin ne zaman sürdüğünü değil; geç toplanan eski bir haber olayı geri getirmemeli. Tahmini yayın zamanları (EIA alınma, GDELT ilk görülme) da bu yüzden sayılmaz.
- **Neden 7 gün:** gerçek DB'deki 950 gerçek yayın zamanlı kaynakta yayın günü − olay günü en fazla 5 gün (0 gün: 912, 1 gün: 31). 7 gün = bir önceki rapor haftası; bugünkü veride hiçbir adayı kesmez, aylar önceki bir olay tek geç kaynakla geri gelmez.
- **Sıralama kararı (CEO):** ayrı bölüm. API `continuing_events` (her biri `sources_in_period`, `last_source_published_at`); `events`, `category_counts`, `verification_counts` ve `top_events` bunları içermez. Yönetici özeti tek cümleyle sayısını söyler ve sayımlara dahil olmadığını belirtir. Gerekçe: eski olaylar bu haftanın ilk sıralarını ele geçirmez; sayımlar "bu hafta tarihli olaylar" anlamını korur. Alternatif (önem sırasına karışık + etiket) kurula sunuldu.
- **Arayüz:** olay listesinin altında "Bu dönemde haberi süren önceki olaylar" bölümü; her kartta "Olay tarihi 8 Ara 2026; bu dönemde N yeni kaynak" etiketi. Olay tarihi kaynakta yoksa (M10.9) etiket "İlk yayın …" der. Kart görünümü `EventCard` bileşenine çıkarıldı (davranış aynı).
- **Ölçüm** (`docs/review/m1049_window.txt`, betik `docs/review/m1049_measure.py`, sqlite `mode=ro`): 9–15 Ara 250 → 250 + 4 (#826, #778, #945, #944); 2–8 Ara 321 → 321 + 0. **#826 (Megaspeed)** geri geldi: dönemde 9/18 kaynak, son 13 Ara (The Star); 9 başlık elle okundu, hepsi aynı iddianame. **Yanlış pozitif adayı:** #778 — 8 Ara "What's moving markets" bülteni, dönemdeki tek kaynak 9 Ara'nın ayrı bülteni (gruplama sorunu, M10.49'un değil). #944/#945: SEC 8-K, olay tarihi = rapor edilen olay günü, dosyalama 9 Ara; doğru.
- **Kontroller:** backend 1472 geçti / 7 seçilmedi (3 yeni test `tests/test_m1049_continuing.py`); vitest 161 geçti / 28 dosya (3 yeni `src/m1049.test.tsx`); `tsc -b` ve `oxlint` çıkış 0. Önceden var olan hata yok.
- **Ekran görüntüleri** (headless Edge; ayrı backend 8001 gerçek DB'nin **kopyasıyla**, Vite 5174): `docs/review/m1049_weekly_continuing_{1280,390}_{light,dark}.png`, yönetici özeti `m1049_weekly_summary_1280_{light,dark}.png`.
- **Sınırlamalar:** "7 gün" arayüz metninde sabit yazılı (backend sabitiyle elle eşleşmeli). `/api/events` listesi değişmedi (yalnız haftalık rapor). Pencere başı olmayan görünümde (Tüm tarihler) bölüm yok. #826'nın doğrulaması "Tek kaynak" görünüyor (18 kaynağın çoğu kuralla eklenmiş; mevcut doğrulama davranışı, değiştirilmedi).

## M10.45 — Aynı iddianameyi anlatan ayrı olaylar (#828, #883, #1120) (2026-12-15, CEO)

Kurul görevi (HABA-84). Gerçek veritabanına yazılmadı; tüm ölçümler DB kopyasında.

- **Aynı olay mı:** evet. #828 (8 Ara, 14 kaynak, "Superseding Indictment"), #883 (9 Ara, "DOJ Expands $2.5 Billion Chip Diversion Case") ve #1120 (13 Ara, The Star/SCMP) aynı 8 Aralık superseding indictment'ı anlatıyor. The Star sayfası okundu: iddianame "Tuesday" (8 Ara) açıldı, sanıklar Liaw, Shao, Chang; "builds on a case announced last March". Dördüncü ayrı kayıt bulundu: #826 ("Justice Department indicts Chinese executive…", 8 Ara 17:45).
- **Neden öneri çıkmadı:**
  - #883↔#828: #828'in türü boştu ("DOJ Alleges" hiçbir kurala uymuyordu). Tür bilinmeyince ≥3 ortak nadir sözcük gerekiyor; #883 başlığında yalnız "diversion" vardı (kök "divert" ile eşleşmiyor).
  - #1120↔#828 / #883: ortak nadir sözcük yeterli (3), ama tarih farkı 4.4 / 3.6 gün > 2 günlük pencere.
  - #826: türü "belirsiz" (dava + ihracat kontrolü kuralları birlikte tutuyor). Haber sinyali, yoklanan tarafta yalnız olayın kendi başlığına bakıyor. Bu yüzden #826↔#828 hâlâ öneri üretmiyor (bilinen sınırlama).
- **Düzeltme (genel, tek olaya özel değil):**
  - `app/ingestion/classify.py`: `_LEGAL_TERM`'e `alleges/alleged/alleging/allegation(s)` eklendi. Yalnız otorite sözcüğüyle (DOJ, SEC, court…) birlikte çalışan mevcut iki sinyalli kural.
  - `app/grouping.py`: `LATE_STORY_WINDOW_DAYS = 7`. Güçlü haber sinyali varsa 2–7 gün arası `uncertain` döner: yalnız ÖNERİ, otomatik birleştirme yine yalnız 2 gün içinde.
- **Kuru çalıştırma** (`docs/review/m1045_dry_run.txt`, uygulanacak komutların aynı bayraklarıyla): 2 tür değişikliği (#828, #889 → `legal_regulatory`), 0 birleştirme, 16 yeni öneri. Benim ön değerlendirmem: 5 EVET (#883↔#828, #1120↔#828, #1120↔#826 dahil), 2 şüpheli, 9 yanlış pozitif. Geç-yayın kuralının isabeti ~4/11; piyasa özetlerinde gürültü üretiyor.
- **Testler:** `tests/test_m1045_late_story.py` (5 test). Tüm backend: 1469 geçti / 7 seçilmedi (önce 1464). Önceden var olan hata yok.
- **Uygulandı** (kurul: "Evet, uygulasın", 2026-12-15):
  - Yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1045_apply_20261215_145029.db` (`integrity_check` = ok).
  - Hemen önce aynı bayraklarla kuru çalıştırma: gösterilen planla birebir aynı (2 tür, 0 birleştirme, aynı 16 çift).
  - `reclassify --apply --type-changes-only` → 2 kayıt; `regroup_events --apply --hold 154 --hold 767 --hold 936 --hold 393 --hold 647` → 0 birleştirme, 16 öneri (S279–S294).
  - İdempotentlik: ikinci `reclassify` kuru çalıştırması 0; canlı DB kopyasında ikinci `regroup --apply` 0 yazdı.
- **Megaspeed kararları** (ayrı yedek `…\haber_takip_pre_m1045_megaspeed_merge_20261215_145638.db`, integrity ok; uygulamanın birleştir/ret uçlarıyla): S285 #883→#828, S293 #1120→#828, S292 (birleşmeden sonra #828↔#826'ya yönlendi) #828→#826 birleştirildi; S287, S288 (#889), S290 (#1010) reddedildi. Dört kayıt artık **#826**'da (18 kaynak, puan 58). Karar kaydı: `docs/review/merge_decisions_2026-12-15.md`.
- **Son durum:** 10 `pending` (kalan geç-yayın/[W] önerileri, kardeş sürece), 148 `rejected`. Haftalık rapor 252 → 250.
- **Bilinen sınırlamalar:**
  - #826'nın olay tarihi 8 Ara (iddianame günü) olduğu için Megaspeed olayı 9–15 Ara raporundan çıktı, önceki haftaya düştü. Tarih doğru; ama bu hafta da yeni kaynak alan bir olay bu haftanın raporunda görünmüyor. Rapor penceresinin son kaynak tarihine bakması kurul kararı (yapılmadı).
  - #826'nın türü boş kaldı ("belirsiz": dava + ihracat kontrolü kuralları birlikte tutuyor); reclassify kuru çalıştırması 0 değişiklik veriyor.

## M10.48 — AI değerlendirmesi ön incelemesi (2026-12-15, CEO)

Kurul: "ayrıca bu görevlerin hepsini CEO'ya ver o yapsın. predictions kontrolü review ve merges kısmını da" (2026-12-15). Görev: HABA-87. Salt okunur (`GET /api/review/items`); **`human_labels` tablosuna yazılmadı**, kod değişikliği ve commit yok.

- **Ön etiket dosyası:** `docs/review/m1048_review_prelabels.md` (agent önerisi, insan etiketi DEĞİL; nihai etiketleri kurul `#/review` ekranında verir).
- **142 öğe** (M10.26'daki 64 değil), 20 analiz, tümü `qwen3:8b`; etiketli 0. 20 analizin yalnız 4'ünde kaynak özeti var, gerisinde tek dayanak başlık.
- **Önerilen dağılım:** destekleniyor 64, desteklenmiyor 32, bozuk dil 23, kararsız 23; 52 öneri belirsiz (⚠) işaretli.
- **Korumalar:** çıkarılan 52 öğeden 10'u önerime göre destekli (olası yanlış pozitif ~%19); geçen 90 öğeden 24'ü desteksiz ya da bozuk dilli (~%27).
- **Bulunan koruma hatası (düzeltilmedi):** `backend/app/analysis/concepts.py:36` Türkçe deseni `aklama`, "duraklama" ve "yasaklama" içinde de eşleşiyor (`re.search` ile doğrulandı); A17-g1, A20-g1, A20-g3 yanlışlıkla "kara para" gerekçesiyle çıkarılmış. Özel isim koruması da çeviriyi tanımıyor ("Kongresi" ↔ "US Congress", "Federal Reserve" ↔ "Fed").
- **Korumanın kaçırdığı:** A11 tahmini kaynakta olmayan "Fed faizi sabit tuttu" olgusunu içeriyor; A8, A12 ve A14 tahminleri kaynakla çelişiyor.
- **Sınırlamalar:** öneriler yalnız başlık/kısa özete dayanır, tam haber metni okunmadı; tek değerlendirici (agent); 9 koruma öğesi 120 karakterde kesik (M10.27 öncesi).

## M10.47 — Tahmin takibi kontrolü + "Sonraki adım" bölümü (2026-12-15)

Kurul: "ayrıca bu görevlerin hepsini CEO'ya ver o yapsın. predictions kontrolü review ve merges kısmını da" (2026-12-15). Görev: HABA-86. Salt okunur; DB yazımı, kod değişikliği ve commit yok.

- **Zamanlanmış görev:** `\HaberTakip\Toplama` her 15 dakikada `scripts/collect-due.cmd` çalıştırıyor. Son çalışma 2026-12-15 14:30, sonuç 0, kaçırılan çalışma 0. `track_predictions` `--once-per-hours 20` ile günde bir gerçekten çalışıyor; `ingest.log`'da 08–15 Aralık arasında her gün bir gerçek çalışma var (son: 15 Aralık 10:00, damga dosyası `backend/track_predictions.stamp`), arada kalanlar "atlandı". Tahmin adımında hata yok. Günlükteki tek `database is locked` hatası (08 Aralık 05:30) toplama adımında; tek seferlik, sonraki çalışma normal.
- **Tahminler** (`prediction_outcomes`, `mode=ro` ile okundu; getiri = başlangıç kapanışından vade kapanışına, Alpaca IEX):

  | Olay | Tahmin | Tarih → vade | Durum | Getiri | SPY | Yön | SPY'ye göre |
  |---|---|---|---|---|---|---|---|
  | #327 (analiz 5) | NVDA düşüş, 1 hafta | 12-01 → 12-08 | sonuçlandı | −14,71% | −1,03% | tuttu | tuttu |
  | #327 (analiz 6) | NVDA düşüş, 1 hafta | 12-01 → 12-08 | sonuçlandı | −14,71% | −1,03% | tuttu | tuttu |
  | #18 | ABD düşüş, 1 hafta | 12-04 → 12-11 | izlenemez (sembol yok) | — | — | — | — |
  | #608 | NVDA düşüş, 1 hafta | 12-07 → 12-14 | sonuçlandı | −10,90% | −4,22% | tuttu | tuttu |
  | #682 | NVDA düşüş, 1 hafta | 12-07 → 12-14 | sonuçlandı | −10,90% | −4,22% | tuttu | tuttu |
  | #417 | AMZN düşüş, 1 hafta | 12-07 → 12-14 | sonuçlandı | −0,42% | −4,22% | tuttu | tutmadı |
  | #244 | NVDA yükseliş, 1 ay | 12-04 → 2027-01-03 | bekliyor | — | — | — | — |
  | #594 | MSFT yükseliş, 1 ay | 12-07 → 2027-01-06 | bekliyor | — | — | — | — |

- **API ↔ ekran:** `GET /api/predictions/outcomes` (çalışan backend) DB ile aynı 8 kaydı ve özeti veriyor (toplam 8, sonuçlanan 5, bekleyen 2, izlenemeyen 1, tutan 5, SPY'ye göre 4, son kontrol 2026-12-15 07:00 UTC). `#/predictions` (`PredictionTracking.tsx`) bu alanları dönüştürmeden gösteriyor. Frontend çalışmadığı için tarayıcıda canlı karşılaştırma YAPILMADI; karşılaştırma kod okumasıyla yapıldı.
- **Yorum, dikkatle:** örneklem çok küçük; "5/5" bir isabet oranı DEĞİLDİR. 5 sonucun yalnız 3'ü birbirinden bağımsız fiyat ölçümü: #327'nin iki analizi aynı ölçüm, #608 ile #682 aynı sembol ve aynı pencere. Hepsi tek haftalık düşüş tahmini ve SPY'nin de düştüğü haftalara denk geliyor. Bu bir hata değil (ekran "aynı olay için birden çok analiz ayrı sayılır" uyarısını gösteriyor), ama bir yöntem sorusu: tekrarlar sayımdan çıkarılsın mı? Karar kurulda.
- **Bulunan hata:** yok. Elle `track_predictions` çalıştırılmadı (görev zaten günlük çalışıyor).
- **"Sonraki adım" bölümü** M3 döneminden kalan maddelerden arındırılıp karar sahipli güncel listeyle yeniden yazıldı (dosyanın sonunda).

## M10.46 — Bekleyen birleştirme önerileri, ikinci tur (2026-12-15, CEO)

- Kurul: "ayrıca bu görevlerin hepsini CEO'ya ver o yapsın. predictions kontrolü review ve merges kısmını da" (2026-12-15); kalıcı yetki "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03).
- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_review_20261215_143753.db` (`integrity_check` = ok).
- Yeniden ölçüm: 23 `pending` / 123 `rejected`; ekranda yalnız 1 çift (S279), 22 öneri belge taraflı (#319, #466, #516, #535, #989).
- Karar: 1 birleştirme (S279, #1204 → #1159, aynı gün aynı Klay Group analist görüşü; CNBC + Yahoo), 0 ret. Uygulamanın `merge` ucuyla. Sonra: 22 `pending` / 123 `rejected`. Haftalık rapor (2026-12-09 – 2026-12-15) 253 → 252.
- Belge taraflı 22 öneri: kurul kararı "Evet, reddetsin" (2026-12-15). Yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_doc_reject_20261215_144238.db` (`integrity_check` = ok); 22'si tek tek ret ucuyla reddedildi. Son durum: 0 `pending` / 145 `rejected`; haftalık rapor 252 (değişmedi). Karar kaydı: `docs/review/merge_decisions_2026-12-15.md`.
- Kod değişikliği yok, test çalıştırılmadı (gerekmedi). 130 → 123 `rejected` farkı: S257/S275 birleştirmesinde uygulamanın sildiği 10 tekrar öneri (M10.42, "Kurula bırakılan 2 çift"); kayıp ret yok. #1159'un doğrulaması iki yayıncıya rağmen `single_source` kaldı (incelenmedi).

## M10.44 — Toplayıcıdan gelen şirket bültenlerini başlık seçiminde tanımak (2026-12-15)

Kurul: "tamam devam et" (2026-12-15). Görev: HABA-83.

- **Gerçek veri incelemesi:** 974 `news_aggregated` kaydının başlık önekleri tarandı. Önekin sonu yasal şirket biçimi olan tek kayıt: "Nokia Oyj: …" (FinanzNachrichten, #879). FinanzNachrichten'in DB'deki tek kaydı da bu. Yanlış pozitif adayları: "Gorilla Technology Group: Gorilla seeks $1.7 billion loan…" (Economic Times, Bloomberg haberi), "Alphabet Inc. (GOOG) Dips…: …", "Apple Inc. (AAPL) Is a Trending Stock: …" (Yahoo/Zacks).
- **Kural** (`headline.is_republished_release`): İKİ sinyal birlikte: (1) `source_type == news_aggregated` ve yayıncı `RELEASE_REPUBLISHERS` listesinde (şimdilik yalnız `FinanzNachrichten`; liste yalnız gerçek veriyle genişletilir); (2) başlık öneki yasal biçimle BİTİYOR (Oyj, Inc, Corp, Corporation, AG, SE, plc, Ltd, Limited, N.V, S.A, ASA, AB, SpA; büyük/küçük harf duyarlı). Yukarıdaki üç aday bu yüzden elenir (yayıncı listede değil / önek "(GOOG) Dips…" ile bitiyor / "Group" yasal biçim değil). İki sinyal seçildi çünkü önek tek başına Yahoo'daki hisse yazılarıyla, yayıncı tek başına sitenin kendi haberleriyle karışabilir.
- **Seviye:** ayrı ara seviye 0.5 (resmî/şirket 0 < bülten kopyası 0.5 < bağımsız haber 1 < toplayıcı 2). Gerekçe: içerik şirketin kendi bülten başlığı (olayı adlandırmada hisse yazısından iyi), ama üçüncü taraf kopyası ve şirketin kanalı doğrulanmadı; doğrudan şirket kaynağı varsa o kazanır.
- **Değişmeyenler:** başlık aynen kaynaktaki gibi (önek silinmedi). `source_type`, doğrulama (`verification.py` bu kuralı kullanmaz; toplayıcı kopyası birincil doğrulama sayılmaz), puan ve gruplama değişmedi.
- **Kuru çalıştırma (gerçek DB, salt okunur):** `docs/review/m1044_dry_run.txt`. 1 olay: **#879** "NOK Stock Eyes Third Straight Annual Gain: Nokia Connects The Dots On AI-Native Networks With Nvidia, SK Telecom" → "Nokia Oyj: Nokia and SK Telecom collaborate on RAN Digital Twin using NVIDIA technology to advance AI-native networks". Özet başlığın tekrarı olduğu için o da değişir; önbellekli YZ analizi yok. Şüpheli durum: bülten kaynağı #879'a kuralla (`attached_by_rule`, şirket/tür/tarih) eklenmiş; içerik aynı duyuruyu anlatıyor (Nokia + SK Telecom + NVIDIA), uyumlu görünüyor.
- **Testler:** `tests/test_m1044_republished_release.py` (4: iki sinyal + gerçek yanlış pozitifler, seviye sırası, #879 ve doğrudan şirket kaynağının önceliği, doğrulama/`source_type` değişmezliği); backend **1464 geçti / 7 seçilmedi**. Frontend değişmedi.
- **Bilinen sınırlar:** yayıncı listesi tek siteden ibaret; başka bülten yeniden yayıncıları (gerçek veride görülürse) elle eklenmeli. Yasal biçim listesi dışındaki şirketler (ör. "Group", "Holdings") tanınmaz — bilinçli.
- **Uygulama (gerçek DB, 2026-12-15):** Kurul: "Evet, onaylıyorum" (#879 başlığı için). Önce elle yedek, sonra aynı komutla kuru çalıştırma yine yalnız #879'u gösterdi, sonra `retitle_events --apply`: "Yazıldı: 1 olay". #879 başlık ve özeti artık "Nokia Oyj: Nokia and SK Telecom collaborate on RAN Digital Twin using NVIDIA technology to advance AI-native networks".
- **Yedekler:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1044-apply.manual.20261215.db` (elle, sqlite backup API) ve aracın kendi yedeği `…\haber_takip.pre-m1043-retitle.20261215-124829.db` (araç önek adını hâlâ `pre-m1043-retitle` olarak yazıyor; yalnız ad).
- **İdempotentlik:** apply sonrası kuru çalıştırma → "Değişecek olay: 0".
- Commit yok.

## M10.43 — Olay başlığını en güçlü kaynaktan seçmek (2026-12-14)

Kurul: "Evet, görev aç" (2026-12-14). Görev: HABA-81.

- **Kural** (`backend/app/headline.py`, saf): (1) kaynak seviyesi — resmî/şirket (`primary_filing`, `regulator`, `official_data`, `company_pr`, `press_release_wire`) > bağımsız haber (`news`, `wire`) > toplayıcı ve diğerleri; (2) aynı seviyede `classify.py` COMMENTARY/ROUNDUP kalıplarına uyan başlık geri düşer; (3) en eski yayın zamanı, sonra kaynak kimliği. Çelişen kaynak ve boş başlık aday değil. Başlık metni aynen kaynaktan; YZ yok.
- **Görevdeki öneriden sapma:** mevcut başlık yalnız (1)–(2)'de KESİN olarak daha güçlü bir kaynak varsa değişir. Gerekçe: yalnız (3) ile ilk kuru çalıştırma 24 olay değiştiriyordu; ~20'si aynı seviyedeki toplayıcı başlıkları arasında yatay/kötü geçişti ("Update: Market Chatter: …", "GLOBAL MARKETS-…", "'Beautiful boss' and dummy servers…").
- **Ne zaman:** `grouping_service._refresh` içinde → gelen yolda kaynak eklenince, `regroup.apply` ve `#/merges` birleştirme ucunda. Özet başlığın birebir tekrarıysa birlikte güncellenir; gerçek özete dokunulmaz. Puan/doğrulama/tür/gruplama kuralı değişmedi; başlık değişikliği yeniden puanlama tetiklemez.
- **Geriye dönük araç:** `python -m app.tools.retitle_events` (varsayılan salt okunur; `--apply` önce yedek `pre-m1043-retitle`; `--show ID…`). Yalnız canlı `kind=event`.
- **Kuru çalıştırma (gerçek DB, salt okunur):** 1 olay — #563 "The Moment The Senate Grilling Turned To Jensen Huang's Sex Life At Nvidia" → "Nvidia CEO Jensen Huang testifies to Senate committee" (NPR, `news`). #879 ve #828 DEĞİŞMİYOR: tüm kaynakları `news_aggregated` ve mevcut başlıklar yorum kalıbına uymuyor. #879'daki Nokia bülteni FinanzNachrichten üzerinden `news_aggregated` olarak gelmiş; kural onu şirket duyurusu olarak tanıyamıyor. #828'in `event_type`'ı boş (sınıflandırılmamış); tür bu görevin kapsamı dışında.
- **Testler:** `tests/test_m1043_headline.py` (5); backend 1460 geçti / 7 seçilmedi. Frontend değişmedi.
- **Bilinen sınırlar:** başlık gruplama profiline girdiği için başlık değişikliği sonraki eşleşmeleri etkileyebilir (kural aynı, girdi farklı). Başlığı değişen olayın önbellekli YZ analizi yeni anahtar nedeniyle yeniden üretilir (#563'te önbellekli analiz yok). Kuralla eklenmiş (`attached_by_rule`) kaynak da aday; yanlış eklenmiş bir kaynak başlığı taşıyabilir.
- **Uygulama (gerçek DB, 2026-12-14):** Kurul (HABA-81 soru kartı, 18:55): seçim "Sıkı kural: yalnız #563 değişir", sözleri: "onaylıyorum". `retitle_events --apply` yedekten sonra çalıştırıldı. #563: "The Moment The Senate Grilling Turned To Jensen Huang's Sex Life At Nvidia" → "Nvidia CEO Jensen Huang testifies to Senate committee" (özet de, çünkü başlığın tekrarıydı). Puan 43,0 ve `corroborated` değişmedi; #879 ve #828 değişmedi.
- **Yedekler:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1043-retitle.20261214-215552.db` (asıl yedek, uygulamadan önce) ve `…-215559.db`. İkincisi idempotentlik için yapılan ikinci `--apply`'ın yedeği (araç her `--apply`'da yedek alır). Kanıt (HABA-82, salt okunur karşılaştırma): 1. yedek ↔ canlı DB arasında başlık/özeti farklı olay yalnız #563; 2. yedek ↔ canlı DB arasında 0. Yani ikinci apply hiçbir şey yazmadı.
- **İdempotentlik (HABA-82, 2026-12-15):** kuru çalıştırma `python -m app.tools.retitle_events` → "Değişecek olay: 0". Backend 1460 geçti / 7 seçilmedi.
- **Açık:** #879'daki Nokia bülteni `news_aggregated` (FinanzNachrichten) geldiği için şirket duyurusu sayılmıyor; başlık toplayıcı başlığı olarak kalıyor.

## M10.42 — Bekleyen birleştirme önerilerine karar (2026-12-14)

Kurul yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03). Bu tur için kurulun sözleri (2026-12-14): "ayrı bir görev olarak birleştirme önerilerini açalım". Görev: HABA-80. Karar kaydı: `docs/review/merge_decisions_2026-12-14.md`.

- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_review_20261214_212357.db` (sqlite `backup()`, `integrity_check` = ok). Tüm kararlardan önce alındı.
- **Başlangıç:** 154 `pending`, 55 `rejected`. Ekranda (`GET /api/grouping/review`) 129 çift vardı. Kalan 25 önerinin bir tarafı belge (`kind=document`), bu yüzden birleştirilemezler; bunlara dokunulmadı.
- **Kararlar** (her çift tek tek, `#/merges` ekranının uçlarıyla; doğrudan SQL yok, toplu ret yok):
  - **8 birleştirme:** Senato ifadesi (#646 ← #650), DOJ Megaspeed iddianamesi (#828 ← #830), genişleyen 2,5 milyar $'lık dava (#883 ← #892), Huang'ın Kongre sorgusunun önizlemeleri (#246 ← #382, #296, #286), Lutnick'in ifade vermeyi kabulü (#463 ← #513), Tesla–SpaceX birleşmesinin iptali (#802 ← #803).
  - **75 ret:** liste birleştirmelerden sonra yeniden çekildi ve retler en son verildi. Uygulama, birleştirmeler sırasında 44 öneriyi yeni olaya bağlayıp tekrar olduğu için kaldırdı.
  - **2 çift kurula bırakıldı (sonra kurulca birleştirildi, aşağıda):** S257 (#563–#646, duruşmanın tek bir anını anlatan yazı; birleşirse olay başlığı o yazının başlığı olur) ve S275 (#879–#936, Nokia basın bülteni ve buna dayanan hisse yazısı).
- **M10.40'ın 5 şüpheli çifti:** hiçbiri birleştirilmedi. #154→#130 bu turdan önce reddedilmişti (S10). #767→#654, #393→#231 ve #647→#221 reddedildi. #936→#879 kurula bırakıldı.
- **Sonrası:** 27 `pending` (ekranda 2 + dokunulmayan 25), 130 `rejected`. Haftalık rapor (2026-12-08 – 2026-12-14): **303 → 301** olay. "Öncesi" sayısı yedeğin bir kopyası üzerinde uygulamanın kendi rapor ucuyla ölçüldü (kopya sonra silindi). Diğer birleştirmelerin olayları bu haftanın dışında kalıyor.
- **Bilinen sınırlamalar:**
  - Kararlar yalnız başlık, tarih ve yayıncıya dayanıyor; kaynak metinleri açılmadı. Birleştirmeler ekrandan geri alınamaz; gerekirse yedekten dönülür. Retler `/reopen` ile geri alınabilir.
  - #828, #883 ve #1120 aynı iddianameyi anlatıyor olabilir, ama aralarında öneri yok, bu yüzden ayrı kaldılar. Bunları bağlamak yeni bir gruplama işi gerektirir.
  - Belge tarafı olan 25 öneri DB'de `pending` olarak kalıyor ve ekranda görünmüyor.
  - Kod değişikliği ve commit yok.
- **Kurula bırakılan 2 çift (kurul: "İkisini birleştir", 2026-12-14):**
  - Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_S257_S275_20261214_214008.db` (integrity ok). Kararlar uygulamanın birleştirme ucuyla verildi.
  - S257: #646 → #563. Kaynak sayısı 3 (NDTV Profit + 2 NPR); doğrulama `single_source` → `corroborated`.
  - S275: #936 → #879. Kaynak sayısı 2; `single_source` kaldı.
  - Eski olay adresleri (#646, #936) yeni olaya yönleniyor.
  - Öneriler: 27 → 22 `pending`, 130 → 123 `rejected`. Silinen 10 öneri (#646'ya bağlı) #563'te aynı çift ve aynı durumla zaten kayıtlıydı. Uygulama yalnız tekrarları temizledi; hiçbir ret kararı kaybolmadı (yedekle karşılaştırıldı).
  - Bilinen sınırlama: birleşen olay hedefin başlığını koruyor. #563'ün başlığı NDTV'nin magazin başlığı, #879'unki hisse yazısının başlığı. Olay başlığını en güçlü ya da birincil kaynaktan seçmek ayrı bir iş.

## M10.41 — Kongre ekranında "Hesap" sütunu (2026-12-14)

Kurul kararı (M10.38 "Sonraki adım"): "rapordaki yorum başlıklarının süzülmesi ve Kongre ekranına hesap sütunu." İlk yarısı M10.39'du; bu ikinci yarısı. Sorun: aynı işlem iki kez görünüyor ve kopya sanılıyordu; satırlar aslında farklı hesaplara ait, ama hesap (`congress_trades.subholding_of_raw`) ne API'de ne ekranda vardı.

- **Backend (HABA-77):** `CongressTradeOut.subholding_of_raw` — belgedeki "Subholding Of" hesabı aynen; boş metin/boş değer → `null`. `_trade_out` üzerinden `/api/congress/trades`, `/events/{id}/trades` ve `/top-members` işlemlerinde var; `/review` belge düzeyinde olduğu için orada yok. Normalleştirme, tahmin, DB yazma, tutar/tarih değişikliği yok.
- **Frontend (HABA-78):** `TradeTable` (Tüm işlemler, üye filtresi ve olay detayındaki Kongre paneli aynı tabloyu kullanır) "Sahip"ten sonra **Hesap** sütunu gösterir; değer aynen, boşsa "—", tam metin `title`'da. Uzun adlar 10–22 karakter genişlikte sarılır (`.trade-table .account`); yapışkan üye sütunu ve "Tarihler" grup başlığı korunur (grup satırı colSpan 3 → 4).
- **Aynı işlem iki hesapta = iki satır**; birleştirme/gizleme yok. Gerçek DB örneği (salt okuma): Maria Elvira Salazar, NVDA alış, 2026-11-10 → "UBS Brokerage Account" ve "UBS IRA Account". 39.502 işlemin 30.982'sinde hesap dolu.
- **Testler:** backend `tests/test_m1041a_subholding.py`; tüm backend 1455 geçti / 7 seçilmedi (HABA-77 bildirdi). Frontend `src/m1041.test.tsx` (2 test; 3 eski fixture'a alan eklendi); vitest 158 geçti (27 dosya), `tsc -b` ve `oxlint` çıkış 0 (HABA-78 bildirdi). Kurul yeni testleri ayrıca çalıştırdı: backend 1 geçti, frontend 2 geçti. Önceden var olan hata bildirilmedi.
- **Ekran görüntüleri** (gerçek DB, salt okuma; güncel kodla ayrı backend 8001 + Vite 5174, Edge DevTools emülasyonu): `docs/review/m1041_congress_{1280,390}_{light,dark}.png`; 390 px'te tablo sağa kaydırılmış hâli `m1041_congress_390_{light,dark}_scrolled.png`. 1280 ve 390 px'te sayfa taşması yok; tablo kendi kabında kayar.
- **Bilinen sınırlamalar:**
  - 8000 portunda açık backend süreci M10.41 öncesi koddan başlatılmış; yeniden başlatılana kadar sütun "—" görünür.
  - Hesap yalnız belgede yazıldığı kadar; 8.520 işlemde boş (nedeni ayrıca incelenmedi).
  - Değişiklik commit'lenmedi (M10.38–M10.40 ile birlikte çalışma ağacında).

## M10.40 — Aynı haberin farklı başlıklarını gruplama (2026-12-14)

Kurul kararı: "Yes, fix grouping" (M10.39 sonunda görülen sorun: 8–9 Ara Megaspeed iddianamesi ~16 ayrı olaya dağılmıştı).

- **Teşhis:** üç neden üst üste biniyordu. (a) Aynı haberin farklı yayınlardaki başlıkları kelime kelime benzemiyor: çiftler arası başlık benzerliği en çok 0.47, ortanca 0.15; destek eşiği 0.5. (b) Kümenin yarısının olay türü bilinmiyordu ya da "dava" ile "ihracat kontrolü" arasında bölünmüştü; tür zorunlu koşuldu. (c) Çok haber üreten şirkette (Nvidia) aynı tür ve tarihteki onlarca ilgisiz olay "belirsiz aday" sayılıyor ve her eşleşmeyi engelliyordu.
- **Yeni destek sinyali, "aynı haber":** yeni başlık ile aday olayın başlıklarından biri (olayın tüm kaynak başlıkları dahil) en az 3 **nadir** sözcük paylaşıyorsa destek sayılır.
  - Nadir: aday havuzundaki başlıkların en çok %3'ünde geçen, en az 5 harfli, şirket adı ve yaygın sözcük listesinde olmayan sözcük.
  - Basit kök alınır (indicts/indicted/indictment → indict).
  - Havuz 100 başlıktan küçükse sinyal kapalıdır.
  - Yalnız bağımsız haber ailesinde çalışır: şirketin kendi duyuruları aynı program hakkında ayrı duyurulardır (kuru denemede iki NVIDIA "Genesis Mission" yazısı birleşiyordu).
- **Tür kuralı:** zorunlu koşullar (ortak şirket, ≤2 gün) aynen geçerli.
  - Tür bilinmiyorsa ya da türler yalnız uyumluysa (`legal_regulatory` ~ `export_control`) birleşme **ancak** güçlü haber sinyaliyle olur.
  - Uyumsuz türler (ör. dava ~ bilanço) haber sinyali olsa da ayrı kalır.
- **Belirsiz adaylar:** tek güçlü eşleşme varken destek sinyali olmayan belirsiz adaylar artık engel değildir. Gerekçeye "engel sayılmadı" listesi yazılır.
  - Birden çok güçlü aday varsa açıkça en güçlüsü seçilir: önce daha çok ortak nadir sözcük, sonra başlık benzerliği.
  - Tam eşitlikte eski kural geçerlidir: belirsiz, öneri olarak `#/merges`'e gider.
  - Başka bir olayı gösteren "aynı haber kopyası" adayı varsa yeni kurallar uygulanmaz.
- **Yeniden gruplama:** `app/tools/regroup_events.py` aynı kuralları kullanır. Yeni `--hold EVENT_ID` seçeneği (tekrarlanabilir) o olayın otomatik birleşmesini durdurur; çift birleştirme önerisi olarak kaydedilir.
- **Gelen yol:** zamanlanmış toplama yeni kuralları bir sonraki çalıştırmada kendiliğinden kullanır (kod değişikliği, DB yazımı gerektirmez).
- **Kuru deneme (gerçek DB, salt okunur):** 50 birleştirme, 48 belirsiz olay (öneri).
  - Megaspeed iddianamesi kümesi: #828'e 10 olay katılır (#868, #871, #872, #888, #891, #893, #935, #939, #831, #870).
  - Doğrulama durumu `single_source` kalır: 13 kaynağın hepsi haber toplayıcı üzerinden geldiği için bağımsızlıkları bilinmiyor. Bu mevcut, bilinçli kuraldır.
  - Diğer örnekler: Trump–Xi görüşmesi (3), Gorilla Technology kredisi (2), Alice Huang/Megaspeed (2), Asya borsaları (2), Blanche "kanıt yok" açıklamaları, Lutnick ifadesi, Azure kesintisi.
- **Kuru denemede şüpheli bulunan 5 birleştirme** (ilgili ama farklı haber): #154→#130, #767→#654, #936→#879, #393→#231, #647→#221. Uygulanırsa `--hold` ile öneriye çevrilmeleri önerildi.
- **Testler:** backend 1452 geçti / 7 seçilmedi.
  - Yeni: `test_m1040_story_grouping.py` (15 test) ve `test_regroup_m73` içinde `--hold` testi.
  - `test_regroup_m73` gerekçe sırası beklentisi güncellendi.
  - `test_m103_excerpt` içindeki zamanlamaya bağlı kararsızlık düzeltildi: olay nesnesine güçlü referans tutuluyor. Bu testin hatası değil, test kodunun hatasıydı; ölçüt değişmedi.
- **Bilinen sınırlamalar:**
  - Sinyal yalnız başlığa bakar.
  - Büyük bir haberin kendi sözcükleri (ör. "megaspeed", havuzda %2,9) haber büyüdükçe nadirlik eşiğine yaklaşır; çok büyük bir haberde sinyal zayıflayabilir.
  - İlgili ama farklı gelişmeler ("CIA başkanı" ↔ "Nvidia avukatı") 3 ortak sözcükle birleşebilir. Yeniden gruplama birleştirmeleri ekrandan geri alınamaz; bu yüzden uygulama kurul onayı ve yedekle yapılır.
- **Uygulama (kurul: "Yes, apply with holds"):**
  - **İlk uygulama hatalıydı ve geri alındı.** Yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m73-regroup.20261214-203257.db`; 46 birleştirme yazıldı.
  - Sonrasındaki kontrolde iki sorun bulundu:
    1. Yeniden gruplama aracı `#/merges`'te **reddedilmiş** öneri çiftlerine bakmıyordu (M7.3'ten beri var olan hata). Reddedilmiş iki çift birleştirilmişti: #265→#225 (öneri #36), #463→#433 (öneri #111).
    2. `--hold` yalnız katılma yönünü durduruyordu. Bekletilen #767, gösterilen planda olmayan #828'i (Megaspeed kümesi) içine çekmişti.
  - Yedekten bu yana veritabanına başka hiçbir şey yazılmadığı doğrulandı: en yüksek olay/kaynak/ham kayıt/toplama kimlikleri, etiketler ve karar zamanları aynı.
  - Hatalı durum `haber_takip.post-m1040-first-apply.20261214-204115.db` olarak saklandı. Veritabanı, SQLite yedekleme API'siyle uygulama öncesi yedeğe döndürüldü.
- **Düzeltmeler:**
  - `regroup.plan` reddedilmiş çiftleri hiçbir zaman otomatik birleştirmez; bir üçüncü olay üzerinden dolaylı olarak da birleştirmez.
  - `--hold` iki yönde geçerlidir: bekletilen olay ne katılır ne de başka olay çeker.
  - Testler: `test_regroup_m73` içinde 2 yeni test; backend 1454 geçti / 7 seçilmedi.
- **İkinci uygulama:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m73-regroup.20261214-204137.db`. `regroup_events --apply --hold 154 --hold 767 --hold 936 --hold 393 --hold 647` çalıştırıldı.
  - Sonuç: 43 birleştirme, 54 kaynak taşındı, 79 yeni öneri, 15 öneri yeni olaya bağlandı, 7 öneri çözüldü.
  - Bu, gösterilen kuru deneme eksi 5 bekletme eksi 2 reddedilmiş çifttir; yeni birleştirme yok. İkinci kuru çalıştırma 0 birleştirme gösterdi.
  - Reddedilmiş öneriler #36 ve #111 yerinde. Kaynak sayısı 1229, sahipsiz kaynak 0. Bekleyen öneri 154.
  - Megaspeed kümesi #828'de (13 kaynak, 43/100, `single_source`).
  - Haftalık rapor 325 → 303 olay.
- **Kalan sınırlamalar:**
  - Birleşen olay hedefin (en eski olayın) türünü ve başlığını korur: #828 "sınıflandırılmamış", oysa katılan #868/#831 `legal_regulatory`.
  - Aynı davanın 12 Ara haberleri (#1120, #883) 2 günlük pencerenin dışında kaldığı için ayrı.
  - 154 bekleyen öneri kullanıcı/CEO kararını bekliyor.

## M10.39 — Haftalık rapor süzgeci: yorum/özet başlıkları ve türsüz tutar sınırı (2026-12-14)

Kurul kararı: "Fix report filter" (M10.38 durum incelemesinde görülen sorun: rapor başı Finnhub/Yahoo yorum başlıklarıyla dolu).

- **Teşhis:** 8–14 Ara haftasının 381 olayının 221'i Finnhub üzerinden gelen Yahoo haberi; ilk sıralar yorum, ünlü yatırımcı pozisyonu, kişisel finans ve piyasa özeti yazılarıydı. Puanları başlıktaki büyük tutar şişiriyordu (ör. "$551 Billion 13F Portfolio" → finansal büyüklük 0.9, 54,5/100).
- **Yeni yorum kuralları (yalnız `news_aggregated`; `kind=document`, olay listesine girmez):** `commentary.opinion_label` ("Opinion:"), `commentary.investor_portfolio` (milyarder/fon/Cathie Wood/13F + pozisyon; 2 sinyal), `commentary.pundit` (Jim Cramer, Dan Ives, Gary Black, Suze Orman, Scott Galloway, George Noble, Anthony Scaramucci, Zacks, Motley Fool), `commentary.personal_finance` ("57-Year-Old", IRS, "Would Be Worth", "Your $300,000"), `commentary.price_talk` (fiyat tahmini, "undervalued", "better buy", "Forget X:"), `commentary.framing` ("That's a big problem for…", "Bad News for…", "Chart of the Day", "That's $90 billion").
- **Yeni özet kuralı:** `roundup.market_wrap` ("Stock Market Today", "Dow Jones Futures", "Live Coverage", "Asian/European stocks", "Update: Equities…", "Social Buzz/Wallstreetbets").
- **Pazar araştırması kuralı genişletildi:** "Global Strategic Business Report", "Market 2026-2031", "Forecast to 2030", "2026 Edition", "key players".
- **Kuru denemede bulunan yanlış pozitifler çıkarıldı:** "Here's What That Means" ve "Experts Weigh in" kalıpları gerçek haberin (Nvidia 10-Q gecikmesi) kuyruğunda görüldü; eklenmedi.
- **Türsüz tutar sınırı:** hiçbir içerik kuralı eşleşmeyen başlıkta tutarın olaya ait olduğu doğrulanamaz ("Jensen Huang's stake has lost $81 billion"). Bu başlıklarda finansal büyüklük en çok 0.5 (`UNCLASSIFIED_MAGNITUDE_CAP`); gerekçe sınıflandırma notuna yazılır. Türü belli olaylarda tutar tam sayılır.
- **Sınır gerçek haberleri düşürmesin diye iki dar içerik kuralı:** `content.legal_phrase` genişletildi (iddianame, "smuggling/diversion/fraud/bribery case"); yeni `content.deal_won` ("lands/wins/secures" + deal/contract/order + tutar; 3 sinyal).
- **Uygulama aracı:** `reclassify --cap-unclassified-amounts` yalnız türsüz olayların `financial_magnitude` değerini sınırlar; diğer girdilere dokunmaz. **Bulgu:** bayraksız `reclassify`, M10.24'te duyuru türüne göre ayarlanmış resmî düzenleyici puanlarını başlık-öncülü puana geri döndürüyor (#12: 37,5 → 33,0). Bu yüzden yalnız `--type-changes-only` + `--cap-unclassified-amounts` kullanılmalı.
- **Kuru deneme (DB'nin geçici kopyasında):** tür değişikliği 157 olay (149'u yorum/özet/pazar araştırması olarak listeden çıkar), tutar sınırı 10 olay. Haftalık olay sayısı 381 → 325. Yeni ilk sıralar: Megaspeed iddianamesi (58), DOJ çip saptırma davası (58), Amazon $10 milyar (54,5), AMD $8,2 milyar anlaşma (48,5), Fed faiz kararı ve FOMC açıklamaları (44–46,5), Senato oturumu haberleri (43).
- **Testler:** backend 1436 geçti (yeni: `test_m1039_report_filter.py`, `test_reclassify` sınır testi).
- **Bilinen sınırlamalar:** kurallar yalnız başlığa bakar; yorumcu adı listesi elle tutulur. Yorum kuyruğu olan gerçek haberlerin bir kısmı (ör. "Microsoft green card… That's a cost problem") yorum sayılır; aynı gelişme başka kaynaklardan gelirse olay olarak kalır. Megaspeed iddianamesi ~8 ayrı olaya dağılmış durumda (gruplama sorunu, bu adımda ele alınmadı).
- **Uygulama (kurul: "Yes, apply"):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1039-report-filter.20261214-201312.db`. `reclassify --type-changes-only --apply` → 157 olay; `reclassify --cap-unclassified-amounts --apply` → 10 olay (kuru denemeyle aynı). Backend yeniden başlatıldı; arayüzde haftalık rapor 325 olay, en üstte Megaspeed iddianamesi (58/100), DOJ çip saptırma davası (58), Amazon $10 milyar (55), AMD $8,2 milyar anlaşma (49), Fed faiz kararı (47).

## M10.38 — Backend açılışında Ollama'yı otomatik başlatma (2026-12-14)

Kullanıcının isteği: "Ollama bilgisayar açılışında başlıyor ama ben oyun oynadığım için kullanmadığım zamanlarda kapatıyorum. belki uygulama başlangıcında ollama da başlatılır eğer açık değilse."

- **Durum incelemesi (aynı gün, "uygulamayı çalışır hale getir"):** son 6 günde zamanlanmış toplama düzenli çalıştı (olay 803 → 1.184; Kongre işlemi 39.502; fiyatlar 11 Ara'ya kadar). Ollama kapalı olduğu için detaylı analiz üretilemiyordu. Bulunan sorunlar (düzeltilmedi, kurul kararı bekliyor):
  - Haftalık raporun üst sıraları Finnhub/Yahoo kaynaklı yorum ve tık tuzağı başlıklarıyla dolu (haftanın 381 olayından 221'i Yahoo). Başlıktaki büyük dolar tutarı finansal büyüklük puanını şişiriyor; ilk 5 olay 55/100.
  - Aynı haberler birleşmiyor (Gorilla $1,7 milyar kredi: 3 olay; Nvidia çip kaçakçılığı davası: 2 olay). 370 olay "tek kaynak"; 82 birleştirme önerisi bekliyor.
  - Kongre ekranında aynı işlem iki kez görünüyor; veri doğru: satırlar farklı hesaplara ait (`subholding_of_raw`: 401(k) ve Schwab ortak hesabı). Ekranda hesap sütunu yok.
- **Değişiklik:** yeni `app/analysis/ollama_autostart.py`, lifespan'den arka planda çağrılıyor (açılışı geciktirmez):
  - Yalnız yerel adres (127.0.0.1/localhost/::1); uzak adres için hiçbir şey başlatılmaz.
  - Önce `GET /api/tags` ile yoklanır; açıksa dokunulmaz.
  - Kapalıysa `ollama serve` penceresiz ve backend'den bağımsız başlatılır (`OLLAMA_HOST` ayardaki adres). En çok 20 sn yanıt beklenir. Dosya bulunamaz, başlatılamaz ya da yanıt gelmezse yalnız log; açılış asla düşmez.
  - Çalıştırılabilir dosya sırası: `OLLAMA_EXE_PATH` → PATH'teki `ollama` → `%LOCALAPPDATA%\Programs\Ollama\ollama.exe`.
  - `ollama serve` model yüklemez; model yalnız analiz istenince belleğe alınır ve Ollama'nın kendi bekleme süresinden sonra boşaltılır. Backend kapanınca Ollama açık kalır.
  - Zamanlanmış toplama (`python -m app.ingestion`) bu kodu çalıştırmaz; oyun sırasında Ollama'yı yalnız uygulamanın açılması başlatır.
  - Ayarlar: `OLLAMA_AUTOSTART=true` (varsayılan), `OLLAMA_EXE_PATH=` (`.env.example`'a eklendi). Testlerde `conftest` ile kapalı.
- **Doğrulama:** Ollama durduruldu (yoklama: kapalı), backend yeniden başlatıldı → Ollama ~3 sn sonra yanıt verdi, `/api/analysis/providers` yerel modeli `available: true` gösterdi. Ayrıca olay #1021 için yerel model analizi arayüzden üretildi ve görüntülendi.
- **Testler:** backend 1404 geçti (9 yeni: `test_m1038_ollama_autostart.py`; gerçek süreç başlatılmaz). Not: testin ilk sürümü bir kez uygulama açılışını gerçek veritabanına karşı çalıştırdı (backend'in her açılışında yapılan, idempotent adımlar); test sonra veritabanına dokunmayacak şekilde yeniden yazıldı.
- **Sonraki adım (kurul kararı):** rapordaki yorum başlıklarının süzülmesi ve Kongre ekranına hesap sütunu.

## M10.37 — Tesla izleme listesinde, makro/enerji başlık kuralları, atlanan kayıtları yeniden değerlendirme (2026-12-08)

Kurul kararları: "Yes, add Tesla" ve "evet makro başlıklar için de kural yazalaım".

- **Tesla:** `watchlist.py`'ye `TSLA` / "Tesla, Inc." (us_tech, "Elektrikli araç ve enerji depolama") eklendi; takma ad `tesla` (tam kelime). "Nikola Tesla" ve "Tesla coil(s)" eşleşmeden önce silinir. Sağlayıcı sorgu listeleri (SEC, Finnhub, Alpaca, GNews ticker'ları) **değişmedi**: Tesla yalnız başlık eşleşmesiyle (NPR, GDELT, akışlar) yakalanır. GDELT sorgusu izleme listesinden üretildiği için artık "tesla" terimini de içerir. `test_m26_adapters` "izlenmeyen ticker" örneği TSLA'dan F'ye (Ford) alındı; testin amacı aynı.
- **Makro/enerji kuralları (`classify.py`):** hepsi İKİ bağımsız sinyal ister, tür `macro_policy` (konu "Makroekonomi ve para politikası"); kural kimliği alt türü söyler.
  - `content.macro_rates`: merkez bankası (Fed, ECB, BoJ, BoE, PBOC, Powell…) + faiz kararı/hareketi.
  - `content.macro_data`: gösterge (enflasyon, TÜFE/CPI, PCE, istihdam raporu, işsizlik, GDP, perakende satışlar…) + veri hareketi (rose/fell/cooled, "% ", "added 150,000"…).
  - `content.energy_market`: enerji emtiası (petrol, Brent, doğal gaz, benzin, LNG, OPEC) + fiyat/arz hareketi.
  - Dışlananlar: soru/açıklayıcı başlıklar ("How/Why…", "…?"), kişisel finans, önizleme/beklenti ("in focus", "due", "expected to", "could"), piyasa özetleri ("Stock Market Today", "futures", "live coverage"), yorum ("Opinion", "Here's").
  - `content.m_and_a_terminated` (m_and_a): iptal fiili (call off, scrap, terminate, walk away from; "end merger talks") + birleşme/satın alma.
- **Kuru deneme (gerçek başlıklar, salt okunur):** DB'deki 2.614 başlıktan (kaynaklar + atlanmış ham kayıtlar) makro kuralları yalnız 2'sine eşleşti ("New Jobless Claims Fall to 1969 Levels…", "Trump demands giant Fed rate cuts…"). İlk sürüm 10 eşleşme veriyordu; 8'i önizleme/özet/yorumdu, dışlama listesi bunun üzerine yazıldı. İptal kuralının ilk sürümü "November Still Ends in the Red" başlığına yanlış eşleşti; "ends" yalnız "end merger talks" kalıbıyla sınırlandı.
- **Yeni araç:** `python -m app.tools.renormalize_skipped --provider npr` (kuru çalıştırma, salt okunur); `--apply` yedek alır. Toplayıcı atlanan ham kaydı bir daha işlemediği için kural değişince eski atlananlar bununla yeniden değerlendirilir. Ağ isteği yok; adaptörün `normalize` kuralı + mevcut gruplama katmanı. İdempotent.
- **Gerçek DB'ye etkisi (önce kuru deneme):**
  - `renormalize_skipped --provider npr`: 29 atlanmış NPR kaydından 2'si artık olay adayı (Tesla–SpaceX birleşmesinin iptali, iki haber, `m_and_a`).
  - `reclassify --type-changes-only`: 2 mevcut olay türsüzden `m_and_a`'ya geçer (#696, #733; ikisi de "Tesla, SpaceX End Merger Talks" içeren piyasa özeti başlıkları), puan değişmez.
- **Testler:** backend 1395 geçti (35 yeni: `test_m1037_tesla_watchlist.py`, `test_m1037_macro_rules.py`, `test_m1037_renormalize_skipped.py`); frontend 156 geçti.
- **Bilinen sınırlama:** kurallar yalnız başlığa bakar; şirket anan makro başlık ("Tesla sales fall as economy slows") da `macro_policy` alabilir. Tesla için sağlayıcı sorgusu açılmadı (Finnhub/Alpaca/SEC). "Why 5 major U.S. stock exchanges are extending trading hours" gibi piyasa yapısı haberleri hâlâ kapsam dışı.
- **Uygulama (kurul: "Yes, back up and apply"):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1037-renormalize-npr.20261208-184144.db`.
  - `renormalize_skipped --provider npr --apply`: 29 atlanmış kayıttan 2'si olay oldu (#802, #803; `m_and_a`, şirket "Tesla, Inc.", puan 33,5). 27'si atlanmış kaldı; notları güncel gerekçeyle yenilendi. Olay sayısı 801 → 803.
  - Gruplama iki haberi otomatik birleştirmedi ("birleştirme belirsiz"). **Birleştirme önerisi #164 (#803 ↔ #802) `#/merges`'te bekliyor**; karar kurulda/CEO'da.
  - `reclassify --type-changes-only --apply`: #696 ve #733 türsüzden `m_and_a`'ya geçti, puan değişmedi (33,5). Bu iki piyasa özetinde şirket alanı boş olduğu için Tesla olaylarıyla öneri üretilmedi.
- **Sonraki adım (kurul kararı):** `#/merges`'te öneri #164.

## M10.36 — NPR zamanlanmış toplamaya açıldı (2026-12-08)

Kurul kararı: "npr açılsın".

- **Değişiklik:** `backend/.env` dosyasına `NPR_ENABLED=true` eklendi; dosyadaki diğer satırlar okunmadı ve değişmedi. `NPR_FEED_KEYS` boş (dört akışın tamamı), `NPR_MAX_ITEMS` varsayılan 10. Adaptör `runner.py` üzerinden zamanlanmış toplamaya zaten bağlı; 60 dk zamanlama, istekler arası ≥2 sn. Kod değişikliği yok.
- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre_M10.36_npr.20261208-171553.db`.
- **Doğrulama çalıştırması:** `python -m app.ingestion --providers npr --days 7` (çalıştırma #456). Dört akış `ok`, 10'ar kayıt. 23 kayıt son 7 günde; 12'si M10.29'dan tekrar, **11 yeni ham kayıt, 0 yeni olay**, 11 atlandı. Önce: 793 olay / 817 kaynak (5'i NPR); sonra olay ve kaynak sayısı değişmedi.
- **Atlama nedeni (11'inin de):** "piyasa ilgisi belirsiz: izlenen şirket anılmıyor ve başlık kuralı eşleşmedi". Örnekler: borsaların işlem saatlerini uzatması (23/5), ABD nüfus kaybının ekonomiye etkisi, nükleer santral seri üretimi, Tesla–SpaceX birleşmesinin iptali (iki haber). **Tesla izleme listesinde yok**, bu yüzden Tesla haberi şirket eşleşmesi alamadı. Bu kurallara uygun davranış; süzgeç gevşetilmedi.
- **Bilinen sınırlama:** NPR başlıkları çoğunlukla şirket adı içermeyen makro/genel başlıklar. M10.29'daki makro başlık kuralları (istihdam, enflasyon, faiz) ve izleme listesi kapsamı karara bağlanmadıkça NPR'den az olay çıkacak. Uygulama başka kullanıcılara açılırsa NPR'den yazılı izin gerekir; NPR içeriği harici YZ'ye gönderilmez.
- **Sonraki adım (kurul kararı):** (1) Tesla izleme listesine eklensin mi; (2) makro başlık kuralları yazılsın mı.

## M10.35 — House PTR: satır sonunda bölünen "Spouse/DC Over" tutarı (2026-12-08)

Kurul kararı: "Evet, düzelt" (M10.34'te görülen 22 belge).

- **Neden:** yeni biçim ayrıştırıcısında (`house_ptr_pdf`) "Spouse/DC Over $1,000,000" etiketi bazı belgelerde satır sonunda bölünüyor: "Spouse/DC Over" bir satırda, "$1,000,000" alt satırda. Düzenli ifade yalnız tek satırlık biçimi kabul ettiği için satır reddediliyordu. "$15,001 -" için zaten olan alt satır birleştirmesi artık "…Over" ile biten etiketlere de uygulanıyor; alt satır gelmezse satır yine "tutar aralığı eksik" sorunu olur. "Over" yalnız tam sözcük olarak tanınır (ör. "Overseas" etiket sayılmaz). Etiket belgedeki gibi saklanır; "Over" etiketlerinde `amount_min/max` boş kalır, aralık uydurulmaz.
- **Ayrıştırıcı sürümü DEĞİŞMEDİ (`m5.3-3`):** sürümü değiştirmek ~5 bin ayrıştırılmış PDF'in yeniden indirilmesine yol açardı. Yalnız bu notu taşıyan belgeler `backfill_house_history --apply --skip-index --reparse-split-over` ile yeniden kuyruğa alındı.
- **Gerçek DB'ye uygulandı:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-house-history.20261208-151739.db`. 23 belge yeniden indirildi (22 "Spouse/DC Over" + 1 "Over"), başarısız 0. Bu belgelerdeki işlem 200 → 249; toplam 39.414 → 39.463. 18 belge `parsed`; 5'i başka nedenlerle (açıklama taşması riski) elle kontrolde; 1 satırda "Spouse/DC Over"dan sonra tutar satırı yok ve eksik olarak raporlandı.
- **Fiyatlar:** yeni satırların sembolleri için fiyatlar zamanlanmış görevin günlük fiyat adımıyla (en çok 20 saatte bir) eklenir; ayrıca çalıştırılmadı.
- **Kontroller:** backend 1357 geçti / 7 seçilmedi (4 yeni test: bölünmüş etiket birleştirme, eksik etiket sorunu ve "Overseas" yanlış pozitifi, tek satırlık biçim, yalnız hedef belgelerin yeniden kuyruğa alınması).
- **Sonraki adım:** Senato, Office of Public Records yanıtını bekliyor.

## M10.34 — Kongre ekranı: elle kontrol listesi sayfalı (2026-12-08)

Kurulun talimatı: "tamam devam et" (Senato beklemede; sıradaki iş "Tüm işlemler" hızının ölçülmesi).

- **Ölçüm (gerçek DB, 39.414 işlem):** "Tüm işlemler" API'si sayfalı ve hızlı: ilk sayfa 67–90 ms, üye/sembol filtresi 79–104 ms; yalnız son sayfaya atlama (offset 39.000) ~1 sn. Asıl yavaşlık elle kontrol listesindeydi: `GET /api/congress/review` 3.371 belgeyi tek seferde (1,6 MB) döndürüyordu ve ekran hepsini çiziyordu. Kongre sayfası 61.844 DOM öğesi ve ~485.000 px yükseklik; iki listenin görünmesi ~6,2 sn.
- **Ne değişti:** `/api/congress/review` artık sayfalı (`limit` 1–200, varsayılan 50; `offset`) ve `{total, limit, offset, items}` döndürüyor (`CongressReviewPage`). Ekranda "N belgeden a–b gösteriliyor" ve "Önceki belgeler / Sonraki belgeler" düğmeleri. Sıralama aynı (bildirim tarihi, en yeni önce). Liste içeriği ve alanlar değişmedi.
- **Sonuç:** Kongre sayfası ~6,2 sn → ~0,5 sn; DOM öğesi 61.844 → 2.070.
- **Gözlem (bu adımda değiştirilmedi):** yeni biçim ayrıştırıcısının (`m5.3-3`) 22 belgede notu "tutar biçimi tanınmadı ('Spouse/DC Over')". Düzenli ifade "Spouse/DC Over $…" etiketini zaten kabul ediyor; bu belgelerde tutar kısmı büyük olasılıkla alt satıra bölünmüş (not verified, PDF'ler incelenmedi). Satır uydurulmadı; ayrı bir düzeltme olarak ele alınabilir.
- **Kontroller:** backend 1353 geçti / 7 seçilmedi (1 yeni: sayfalama + üst sınır 422); frontend 156 geçti (1 yeni: 50'lik sayfalar ve düğmeler), `tsc -b` ve `oxlint` temiz. Ekran tarayıcıda kontrol edildi.
- **Sonraki adım:** Senato, Office of Public Records yanıtını bekliyor. (Bölünmüş "Spouse/DC Over" tutarı M10.35'te düzeltildi.)

## M10.33 — Kongre "İlk 10 üye" hızlandırma (2026-12-08)

Kurulun talimatı: "okay lets load things faster".

- **Ölçülen darboğaz:** ilk istekte 5,4 milyon fiyat satırının tamamı belleğe alınıyordu (~11 sn okuma, istek ~28 sn). Önbellekli istekte de imza için tablo sayımı (~2,6 sn) ve `max(fetched_at)` taraması (~3,9 sn) vardı.
- **Ne değişti** (`backend/app/routers/congress.py`, `backend/app/congress_performance.py`):
  - **Yalnız gereken fiyat pencereleri:** her işlem için işlem gününe ve 90. güne kadar olan son 10 günlük pencere (`price_windows`); aynı sembolün çakışan pencereleri birleşir; SPY tamamen yüklenir. Geçici tablo + tek birleştirme sorgusu. 10 günden eski bir kapanış zaten reddedilirdi (başlangıçta 5 gün kuralı, bitişte SPY ile aynı gün kuralı), bu yüzden sonuç tam yüklemeyle aynıdır. Gerçek veride doğrulandı: 30.458 puanlanan işlemin hepsi aynı, fark 0 (salt okunur karşılaştırma).
  - **Ucuz önbellek imzası:** en büyük fiyat satırı id'si ve o satırın alma zamanı (fiyat aracı her çalıştırmada yeni satırları en büyük id'lerle ekler). Tablo sayımı yalnız yeniden hesaplamada yapılır.
  - **Hazır yanıt:** aynı veriyle aynı parametreler için yanıt bellekte tutulur; veri değişince silinir.
  - **Açılışta ısıtma:** backend başlarken sıralama arka plan iş parçacığında hesaplanır (açılışı geciktirmez); bu sırada gelen istek ikinci kez hesaplamaz, onu bekler. Hata loglanır, istek yolu yine çalışır.
- **Sonuç (gerçek DB, aynı makine):** hesaplama ~28 sn → ~3 sn ve açılışta arka planda; ekrandan gelen istek 40–75 ms. Sıralama sonuçları değişmedi (eşiği geçen üye 166, dönem 2016-12-27 – 2026-09-08).
- **Bilinen sınırlamalar:** bilgisayar yeniden başladıktan sonraki ilk hesaplama disk önbelleği soğuk olduğu için birkaç saniye daha uzun sürebilir (ölçülmedi). Önbellek süreç belleğindedir; çok kullanıcılı/çok süreçli dağıtımda paylaşılmaz. Şema değişmedi (kapsayan indeks eklenmedi).
- **Kontroller:** backend 1352 geçti / 7 seçilmedi (4 yeni test: pencereli yükleme = tam yükleme, yanıt önbelleği ve fiyat değişince yenilenme, açılış ısıtması, ısıtma hatasının loglanması). Ekran tarayıcıda kontrol edildi.
- **Sonraki adım:** Senato kararı kurulda; isteğe bağlı olarak "Tüm işlemler" listesinin 39 bin satırla hızı ölçülebilir.

## M10.32b — Kongre: eski House PTR biçimi (2016–2022) ayrıştırıldı (2026-12-08)

Kurul kararı: "Varlık türü kodu olmayan sembollü eski satırlar hisse sayılsın mı?" sorusuna "No, skip those rows".

- **Ne yapıldı:**
  - `backend/app/ingestion/house_ptr_old.py` (sürüm `m10.32-old-1`): eski biçim metin KONUMLARINDAN ayrıştırılıyor. Sütunlar her sayfanın başlığından okunur, satır tarih çizgisinden başlar, sayfaya taşan satırlar ve tam genişlikteki açıklamalar izlenir (ayrıntı: DATA_SOURCES "M10.32b").
  - `house_ptr_pdf` eski biçimi tanıyınca bu ayrıştırıcıya geçer; iki sürüm de "güncel" sayılır, birbirini yeniden kuyruğa sokmaz. Kimlik kontrolü (Filing ID + State/District) aynen geçerli.
  - Sembol ve varlık kodunda yalnız harf büyüklüğü düzeltilir; varlık adı ve tutar etiketi belgedeki gibi. Kesin tutar yazılmış satırlar reddedilir. Kodsuz satırlar alınmaz; belge "elle kontrol"de kalır.
  - `backfill_house_history --reparse-old`: M10.32'de eski biçim nedeniyle reddedilmiş elektronik PTR'leri yeniden kuyruğa alır.
  - `fetch_congress_prices`: son gün `last_closed_day()` ile hesaplanıyor. Yalnız tarih verilen bitiş New York günü sonuna kadar sayıldığından, Türkiye saatiyle gece yarısından sonra `end=dün` HTTP 403 veriyordu (Basic plan son 15 dakikanın SIP verisine izin vermez). Zamanlanmış görevin fiyat adımı da bu yüzden belirli saatlerde başarısız olabiliyordu.
- **Gerçek DB'ye uygulandı:**
  - **Yeniden ayrıştırma:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-house-history.20261208-031052.db`. 3.317 PDF yeniden indirildi, başarısız 0. 2.044 belge ayrıştırıldı, 1.273 elle kontrolde (1.103 belgede kodsuz satır atlandı, 170 belgede tanınmayan tutar biçimi, ör. kesin tutar).
  - İşlem satırı 18.415 → 39.414. Filing yılına göre: 2018: 3.087, 2019: 5.168, 2020: 6.215, 2021: 5.502, 2022: 3.504 (önce 2.477). 2016–2017: 0 (o yıllarda varlık kodu yok; kurul kararı).
  - **Fiyatlar:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-congress-prices.20261208-050159.db`. İlk deneme HTTP 403 ile hiçbir şey yazmadan durdu (yukarıdaki bitiş günü hatası); düzeltmeden sonra `--full`: 2.831 sembol, 5.446.208 kapanış satırı, 1.495 sembolün geçmişi yenilendi, reddedilen 0, 449 sembolden veri gelmedi (çoğu yabancı OTC/ADR).
  - **Sıralama:** eşiği geçen üye 99 → 166; puanlanan işlem tarihleri 2016-12-27 – 2026-09-08. Sıralama ve puanlar bu belgeye yazılmadı.
- **Bilinen sınırlamalar:**
  - 2016–2017 bildirimlerinden işlem yok; 2018'de de kodsuz satırlar atlandı.
  - Örneklerde görülmeyen bir alt alan etiketi varlık adına karışırsa satır kodsuz sayılıp atlanabilir (yanlış satır yazılmaz, işlem eksik kalabilir).
  - Taranmış belgeler (OCR yok) puanlanmıyor.
  - "İlk 10 üye" isteği backend yeniden başladıktan sonra ilk seferde ~28 sn, sonra ~2,7 sn (5,4 milyon fiyat satırı).
- **Kontroller:** backend 1348 geçti / 7 seçilmedi (M10.32b: 7 yeni test). Frontend 155 geçti; `tsc -b` ve `oxlint` temiz. Ekran tarayıcıda yeni verilerle kontrol edildi.
- **Sonraki adım:** ilk yükleme süresi için fiyat sorgusunu daraltmak (yalnız puanlanacak pencereler) veya önbelleği diske almak; Senato kararı kurulda.

## M10.32 — Kongre: House geçmiş yılları (2016–2025) ve SIP fiyatları (2026-12-07/08)

- **Kurulun talimatı:** "10 yıllık historical datayı da kullanalım".
- **Ne yapıldı:**
  - **Araç:** `python -m app.tools.backfill_house_history` (`backend/app/tools/backfill_house_history.py`). Varsayılanı kuru çalıştırmadır (salt okunur, ağ yok). `--apply` şunları yapar:
    - yedek alır;
    - mevcut adaptörlerle yıllık indeksleri çeker (en yeni yıl önce, koşullu istek);
    - bekleyen PTR PDF'lerini 25'lik partilerle işler (≥2 sn aralık, her PDF bir kez, her PDF'den sonra commit).
    - Parti tamamen başarısızsa veya yetki/kota hatasında durur. `--skip-index` ile kaldığı yerden sürer; `--max-pdfs N` ile sınırlanır.
  - **Fiyatlar** (`fetch_congress_prices`):
    - Alpaca `feed=sip` (konsolide) kullanılıyor. IEX geçmişi ~2020-08'de başlıyor; SIP 2016'dan veri verdi (DATA_SOURCES "M10.32").
    - Kaynağı farklı (eski IEX) satırları olan sembolün tüm geçmişi SIP'ten alınıp değiştirilir.
    - `--full` tüm sembollerin tüm geçmişini yeniden alır. Kayıtlı bir sembole sonradan daha eski işlem eklenirse gerekir, çünkü artımlı güncelleme eski boşluğu doldurmaz.
    - Tahmin takibi IEX'te kaldı.
  - **Hız:**
    - `close_on_or_before` artık ikili arama yapıyor.
    - `/api/congress/top-members` işlem sonrası hareketleri bellekte önbelleğe alıyor (işlem ve fiyat tablolarının sayım, en büyük id ve son alma zamanıyla anahtarlı).
    - İlk istek ~12 sn, sonrakiler ~1,8 sn.
  - **Metinler:** yöntem metni ve ekrandaki kapsam notu güncellendi (SIP; ayrıştırılan işlemler 2022'den bu yana).
- **Gerçek DB'ye uygulandı:**
  - **House:**
    - Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-house-history.20261207-225030.db`.
    - 10 indeksten 6.512 PTR geldi. 6.839 PDF indirildi (2026'nın bekleyenleri dahil); başarısız 0.
    - İşlem satırı 1.524 → 18.415. Filing yılına göre: 2022: 2.477, 2023: 3.321, 2024: 2.615, 2025: 6.057, 2026: 3.945.
    - 2016–2021: 4.492 PTR'nin hiçbiri ayrıştırılmadı. Elektronik olanlar (3.170) eski biçim nedeniyle kimlik kontrolünde reddedildi; kalanlar taramadır. Hepsi "elle kontrol" durumunda; satır uydurulmadı. 2022'de de 148 eski biçimli belge var.
  - **Fiyatlar:**
    - Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-congress-prices.20261208-023936.db`.
    - `--full`: 1.754 sembol, 3.641.844 yeni satır; 419 sembolün IEX geçmişi SIP ile değiştirildi; reddedilen 0.
    - 257 sembolden veri gelmedi (çoğu yabancı OTC/ADR; ör. TCEHY, ADYEY); bu işlemler puanlanmıyor.
  - **Sıralama:** eşiği geçen üye 15 → 99. Puanlanan işlem tarihleri 2017-01-05 – 2026-09-04. Bunun nedeni 2022 sonrası bildirimlerde eski tarihli işlemlerin de bulunması. Sıralama ve puanlar bu belgeye yazılmadı.
- **Bilinen sınırlamalar:**
  - **2016–2021 YOK (henüz):** eski PDF biçiminde metin harfleri rastgele büyük/küçük çıkıyor (`gA12`, `(aRlP)s`), sözcükler bölünüyor ve 2017 örneğinde `[ST]` varlık kodu yok. Ayrı bir ayrıştırıcı ve kurul kararı gerekiyor: varlık kodu olmayan, sembollü satırlar hisse sayılsın mı?
  - **Taranmış belgeler:** ~1.700 tarama (OCR yok) puanlanmıyor.
  - **Küçük örneklem:** ilk 10'un çoğu 12–25 puanlanan işleme dayanıyor; eşik hâlâ 10.
  - **Veri hatası:** ham veride en az bir yanlış işlem tarihi var (2220-04-07; belgede böyle). Değiştirilmedi; vadesi gelmediği için puanlanmaz.
  - **Zamanlanmış görev:** PDF adımı yeni gelen belgeleri işlemeye devam eder. Yıllık indeks adımı yalnız içinde bulunulan yılı yeniler.
- **Kontroller:** backend 1341 geçti / 7 seçilmedi (8 yeni test: yıl doğrulama, indeks/koşullu istek, parti sınırı, kesinti durması, `feed` parametresi, kaynak değişiminde yenileme, `--full`, önbellek yenilenmesi). Frontend 155 geçti; `tsc -b` ve `oxlint` temiz. Ekran tarayıcıda yeni verilerle kontrol edildi.
- **Sonraki adım:** eski (2016–2021) PDF biçimi için ayrıştırıcı. Önce kurul kararı gerekiyor: varlık kodu yazılmayan satırlar. (M10.32b'de yapıldı.)

## M10.31 — Kongre: işlem sonrası fiyat hareketine göre ilk 10 üye (2026-12-07)

- **Kurulun talimatı:** "Son 10 yılda en çok getiri elde eden 10 kongre üyesinin işlemleri gözüksün üyeler de en çok kar eden üyeden en aza göre sıralansın. Sonrasında bildirim tarihi en yeni önce şeklinde sıralansın."
- **Kurul kararı** (kâr hesaplanamadığı ve 10 yıllık veri olmadığı açıklandıktan sonra): "Post-trade price move", "Use current data".
- **Neden "kâr" değil:** bildirimler yalnız tutar aralığı veriyor (işlemlerin %71'i "$1,001 - $15,000"); fiyat, adet, pozisyon ve tam portföy bildirilmiyor. Kâr hesabı tutar uydurmayı gerektirirdi (CLAUDE.md §6 yasaklıyor).
- **Ölçü** (`backend/app/congress_performance.py`):
  - **Kapsam:** belgede sembolü yazan HİSSE (`ST`) alış, satış ve kısmi satışları.
  - **Başlangıç ve bitiş:** başlangıç işlem günündeki kapanış, bitiş 90 gün sonraki (veya öncesindeki son) kapanış; yalnız 90 günü dolmuş işlemler puanlanır.
  - **Puan:** alışta hisse getirisi − SPY getirisi, satışta bunun tersi.
  - **Üye puanı:** en az 10 puanlanan işlemin EŞİT ağırlıklı ortalaması. Tutar aralığı hiç kullanılmaz.
  - **Fiyat yoksa:** işlem puanlanmaz.
- **Ne yapıldı:**
  - **Tablo:** `daily_closes` (`DailyClose`), fiyat önbelleği.
  - **Komut:** `python -m app.tools.fetch_congress_prices`. Varsayılan kip kuru çalıştırmadır (salt okunur, ağ yok). `--apply` yedek alır, Alpaca `v2/stocks/bars` (IEX, düzeltilmiş) ile 20'lik sembol gruplarını ister ve yalnız eksik satırları ekler. Reddedilen grup sembol sembol denenir.
  - **API:** `GET /api/congress/top-members?limit=10&min_trades=10`. Üyeler puana göre sıralanır; her üyenin TÜM işlemleri (puanlanmayanlar dahil) bildirim tarihi en yeni önce listelenir.
  - **M5.4 kuralı:** "puan/sıralama yok" kuralı yalnız bu uç nokta için kurul kararıyla aşıldı; diğer uç noktalar değişmedi.
  - **Ekran:** Kongre sekmesinde "Tüm işlemler" / "İlk 10 üye (işlem sonrası hareket)" görünüm düğmeleri; varsayılan görünüm değişmedi. Her üye açılır bir blokta gösterilir. "KÂR DEĞİLDİR" uyarısı, yöntem metni ve dönem bilgisi var.
- **Gerçek DB'ye uygulandı:**
  - Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-congress-prices.20261207-221313.db`.
  - 432 sembol (SPY dahil) istendi, 211.375 kapanış satırı eklendi, reddedilen sembol 0. 13 sembolden veri gelmedi (çoğu yabancı OTC; ör. ACLLY, BNPQF); bu işlemler puanlanmadı.
  - Eşiği geçen üye: 15. Puanlanan işlem tarihleri: 2024-11-26 – 2026-09-04. Uç nokta yaklaşık 1 sn'de yanıt veriyor.
  - Sıralama ve puanlar bu belgeye yazılmadı (Alpaca kaynaklı türetilmiş veri Git'e girmez).
- **Bilinen sınırlamalar:**
  - **10 yıl YOK:** yalnız 2026'da yapılan House bildirimleri var; Senato yok. (M10.32: 2022–2025 eklendi; M10.32b: eski biçim 2018–2022 eklendi, 2016–2017'de varlık kodu olmadığı için işlem yok.)
  - **Küçük örneklem:** üst sıradaki üyelerin bir kısmı 10–12 puanlanan işleme dayanıyor; tek bir işlem sıralamayı değiştirebilir.
  - **Eşit ağırlık:** $1.000'lık ve $5 milyonluk işlem aynı ağırlıkta. Eş/bağımlı hesapları da sayılıyor.
  - **İşlem zamanı:** işlem gün içinde bilinmeyen bir fiyattan yapıldı; başlangıç olarak kapanış kullanılıyor. Bildirimler 45 güne kadar gecikebildiği için bir okuyucu işlemi ancak bildirim tarihinde görebilirdi.
  - **Üye adları:** belgedeki ham haliyle (ör. "Scott Scott Franklin", "Richard Dean Dr McCormick"); düzeltilmedi.
  - **Fiyat akışı:** IEX tek borsadır.
  - **Günlük güncelleme (kurul: "Yes, daily"):** `scripts/collect-due.cmd` toplamadan ve tahmin takibinden sonra `fetch_congress_prices --apply --no-backup --once-per-hours 20` çalıştırır (`backend/fetch_congress_prices.stamp`, Git dışı; damga hata durumunda da yazılır). Artımlıdır: kayıtlı semboller en yeni kayıtlı günden 10 gün geriye örtüşmeyle, yeni semboller tüm dönemle istenir. Fiyatlar bölünmeye göre düzeltildiğinden örtüşen günde %0,5'ten fazla sapan sembolün önbellekteki geçmişi silinip yeniden alınır (önbellek; Alpaca'dan yeniden üretilebilir). Elle deneme 2026-12-07: ilk çağrı 8 yeni satır, yenilenen 0, reddedilen 0; ikinci çağrı "atlandı"; ikisi de çıkış 0.
- **Kontroller:** backend 1333 geçti / 7 seçilmedi (16 yeni test; artımlı güncelleme, bölünme sonrası yenileme ve günlük kapı dahil). Frontend 155 geçti (2 yeni). `tsc -b` ve `oxlint` temiz. Ekran tarayıcıda gerçek verilerle kontrol edildi.
- **Sonraki adım:** Senato ve 2016–2025 House verisi ayrı kurul kararlarıdır.

## M10.30 — Tahmin takibi (2026-12-07)

- **Kurulun talimatı:** "şuan uygulama düzgünce çalışabilir durumda mı? yani her hafta durum özetlerine bakıp tahmin alabilir miyim" sorusuna verilen yanıtta tahminlerin doğruluğunun hiç ölçülmediği söylendi. Kurul seçimi: "Prediction tracking". Fiyat kaynağı ve yeni tablo için onay: "Alpaca prices + new table".
- **Ne yapıldı:**
  - **Tablo:** `prediction_outcomes` (`PredictionOutcome`). Her DEMO olmayan analizin her tahmin öğesi için bir kayıt; kod şablonu (`generic`) öğeler hariç.
  - **Kurallar** (`backend/app/prediction_tracking.py`):
    - Sembol yalnız izleme listesinden alınır; eşleşmezse `untrackable` (ör. "ABD").
    - Başlangıç fiyatı, tahmin GÜNÜNDEN ÖNCEKİ son kapanıştır. Bitiş fiyatı, tahmin günü + 7/30/90 gün tarihinde veya öncesindeki son kapanıştır; kayıt yalnız bu tarih geçtikten sonra çözülür.
    - "Tuttu": getirinin işareti tahmin yönüyle aynı. "SPY'ye göre tuttu": hissenin SPY'den farkı tahmin yönünde.
    - Çözülen kayıt bir daha hesaplanmaz. Fiyat bulunamazsa `no_data` olur (fiyat uydurulmaz) ve en çok günde bir yeniden denenir.
  - **Fiyat kaynağı:** `backend/app/ingestion/alpaca_bars.py`. Alpaca Market Data `v2/stocks/bars`, `feed=iex`, `adjustment=all`, günlük. Anahtarlar yalnız başlıkta gönderilir ve hata metinlerinde maskelenir. Fiyatlar yalnız yerel veritabanında tutulur; Git'e ve harici YZ'ye girmez.
  - **Komut:** `python -m app.tools.track_predictions`. Varsayılan kip kuru çalıştırmadır (salt okunur, ağ isteği yok). `--apply` yedek alır, fiyatları çeker ve yazar; `--no-backup` zamanlanmış görev içindir.
  - **API:** `GET /api/predictions/outcomes` (salt okunur, ağ isteği yok).
  - **Ekran:** `#/predictions` ("Tahmin takibi"). Özet, ufka göre tablo ve kayıt listesi gösterir; "yatırım tavsiyesi değildir" ve "az sayıda sonuçla oran anlamlı değildir" uyarıları vardır.
- **Gerçek DB'ye uygulandı:**
  - Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-track-predictions.20261207-195513.db`.
  - 4 tahmin kaydedildi. 3'ü NVDA tahmini ve `pending` durumda; başlangıç kapanışları yazıldı (Alpaca'ya tek canlı istek: NVDA, SPY). 1'i "ABD" tahmini ve `untrackable`.
  - İkinci çalıştırma: 0 yeni kayıt, fiyat isteği yok.
  - Henüz çözülen tahmin yok. İlk vade 2026-12-08 (iki adet 1 haftalık NVDA tahmini). Fiyat değerleri bu belgeye yazılmadı (Alpaca kaynaklı veri Git'e girmez).
- **Bilinen sınırlamalar:**
  - **Tahmin günü:** UTC tarihi kullanılır. ABD kapanışından sonra verilen tahminlerde (ör. #5 ve #6, 1 Aralık 21:16 ve 22:23 UTC) o günün kapanışı zaten bilinirdi; başlangıç bir önceki kapanış olduğu için ölçüm biraz tutucudur.
  - **Fiyat akışı:** IEX tek borsadır; konsolide kapanıştan biraz farklı olabilir.
  - **Sayım:** aynı olay için birden çok analiz ayrı sayılır (ör. #327'nin iki tahmini).
  - **Yön:** getiri tam 0 ise "tutmadı" sayılır. Yön dışında büyüklük ölçülmez.
  - **Örneklem:** çok küçük (3 izlenebilir tahmin). Anlamlı bir oran için çok daha fazla sonuçlanmış tahmin gerekir.
  - **Zamanlama (kurul: "Yes, daily"):** `scripts/collect-due.cmd` toplamadan sonra `track_predictions --apply --no-backup --once-per-hours 20 --quiet` çalıştırır. `backend/track_predictions.stamp` (Git dışı) son 20 saatteyse araç hiçbir şey yapmaz; damga fiyat hatasında da yazılır (kalıcı yetki hatası 15 dakikada bir istek göndermez). Takibin çıkış kodu görevin sonucunu değiştirmez; özet satırı `backend/ingest.log`'a yazılır. Elle deneme 2026-12-07: ilk çağrı çalıştı (fiyat isteği gerekmedi), hemen ardından ikinci çağrı "atlandı"; ikisi de çıkış 0. Bir vade, vade gününden SONRAKİ UTC gününde çözülür (8 Aralık vadeleri en erken 9 Aralık).
- **Kontroller:** backend 1317 geçti / 7 seçilmedi (10 yeni test; günlük kapı testi dahil). Frontend 153 geçti (3 yeni). `tsc -b` ve `oxlint` temiz. Ekran tarayıcıda gerçek verilerle kontrol edildi.
- **Sonraki adım:** 2026-12-09'dan sonra ilk iki sonuç `#/predictions`'ta görülür. Anlamlı bir ölçüm için daha çok olayda yerel analiz üretmek gerekir (tahminler otomatik üretilmiyor).

## M10.29 — NPR bölüm akışları adaptörü (2026-12-06; varsayılan kapalı)

- **Kurulun talimatı:** "kanka npr kullanalım devam et" (M10.28'deki NPR kararı: kişisel kullanım için uygun).
- **Akış doğrulaması:** NPR RSS dizini (`/rss/`) 404 verdiği için adresler npr.org bölüm sayfalarındaki `<link rel="alternate" type="application/rss+xml">` etiketinden alındı: Business `1006`, Technology `1019`, Economy `1017`, Energy `1131` (`https://feeds.npr.org/<id>/rss.xml`). Biçim tek salt-okunur istekle denendi (Business: HTTP 200, 10 kayıt). World (`1004`) kapsam dışı bırakıldı.
- **Ne yapıldı:** `backend/app/ingestion/npr_rss.py` (`npr`):
  - Saklanan alanlar yalnız başlık, bağlantı, yayın zamanı, guid ve yazar (`dc:creator`). Akıştaki özet ve tam metin (`description`, `content:encoded`) ham kayda bile girmez.
  - `source_type="news"`, yayıncı "NPR" (tek özgün köken). Yazarı Associated Press olan haber `wire_origin="AP"` ile ajans kopyası sayılır.
  - Yayın zamanı yoksa kayıt atlanır (uydurulmaz); npr.org dışı bağlantı atlanır; aynı haber birden çok akışta görünürse tek ham kayıt tutulur; bir akışın hatası diğerlerini durdurmaz (akış düzeyinde ok/hata/boş durumu).
  - **Gürültü süzgeci:** kayıt olaya ancak izlenen bir şirketi anıyorsa veya başlık kuralı bir olay türü buluyorsa dönüşür; 3'ten çok izlenen şirket anan başlıklar derleme sayılır.
  - Kayıtlar: `SCHEDULE` (60 dk, 24 saat eşiği), `PERMISSIONS` (`external_ai="prohibited"` — NPR şartları içerikle YZ geliştirmeyi yasaklıyor; yerel model kurul kararıyla kişisel kullanımda), `config.py`/`.env.example` (`NPR_ENABLED=false`, `NPR_FEED_KEYS`, `NPR_MAX_ITEMS=10`). `official_rss.parse_feed` artık `creator` alanını da döndürür (boşsa `None`).
- **Bilinen sınırlama:** başlık kuralları şirket odaklı. "Fed raises interest rates as inflation stays high" veya "Oil prices jump after OPEC cuts output" gibi şirket anmayan makro/enerji başlıkları sınıflandırılmıyor, bu yüzden süzgeç onları atlar. NPR'nin makro/enerji kapsamı bu haliyle sınırlı kalır; atlananlar gerekçesiyle `skip_reasons`'ta görünür.
- **Yapılmayan:** canlı toplama, gerçek DB yazımı ve `backend/.env`'de açma (kurul onayı ve yedek gerekir). Uygulama başka kullanıcılara açılırsa NPR'den yazılı izin gerekir.
- **Kontroller:** backend 1295 geçti / 7 seçilmedi. 8 yeni test eklendi: kayıt listeleri, saklanan alanlar ve akışlar arası tekilleştirme, şirket haberi → `news` olayı, şirketsiz sınıflandırılmış haber, atlama gerekçeleri, AP kopyası, akış hatası/boş akış, varsayılan kapalı. Mevcut kayıt testlerine (`test_runner`, `test_source_status_m42`, `test_official_rss`) yeni adaptör ve `creator` alanı eklendi; hiçbir doğrulama gevşetilmedi. Frontend değişmedi.
- **Tek canlı çalıştırma (kurul: "Yes, back up and run"):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre_M10.29_npr.20261206-234949.db`. NPR yalnız bu süreç için ortam değişkeniyle açıldı; `backend/.env` değişmedi, zamanlanmış görev NPR'yi toplamaz. `python -m app.ingestion --providers npr --days 7` → 4 akış da `ok` (10'ar kayıt), son 7 günde 23 ham kayıt, **5 yeni olay**, 18 atlandı, mevcut olaya ekleme 0 (çalıştırma #352). Önce: 645 olay / 664 kaynak.
  - **5 olayın hepsi** Nvidia CEO'sunun Kongre ifadesiyle ilgili ve `single_source`. Puanları 33.5 (4 olay) ve 43.0 (1 olay).
  - **Bulgu 1 (gruplama):** aynı konudaki 5 NPR haberi tek olayda birleşmedi, 5 ayrı olay oldu. CLAUDE.md "aynı olaya ilişkin haberleri tek olay altında birleştir" diyor. Bu haberler farklı açılardan yazılmış (ifade, milletvekili yorumu, röportaj), ama raporda tekrar gibi görünecek. Düzeltilmedi.
  - **Bulgu 2 (sınıflandırma):** "Nvidia's Huang said 'I do not recall' 138 times…" başlığı `restructuring` (işten çıkarma) olarak sınıflandı. Bu yanlış pozitif. Düzeltilmedi.
  - **Bulgu 3 (sınırlama doğrulandı):** 18 atlanan kaydın hepsinin gerekçesi "piyasa ilgisi belirsiz". Atlananlar arasında piyasa için önemli haberler de var: "U.S. job growth stalls in November with loss of 6,000 jobs", "Legendary investor Warren Buffett dies", bir borsa saatleri değişikliği haberi. Kalanlar çoğunlukla genel ilgi haberleri.
- **Bulgu düzeltmeleri (kurul: "Yes, fix them"):**
  - **Neden birleşmediler:** gruplama kuralları türü boş olayları hiç eşleştirmiyor (öneri bile üretilmiyor). 5 NPR olayından 4'ünün türü boştu. Türlü olan #650 zaten 10 birleştirme önerisi üretmişti. Sorun gruplamada değil sınıflandırmadaydı; birleştirme eşikleri GEVŞETİLMEDİ (kurul kararıyla belirlenmiş tutucu kurallar, birleştirme kararı insanda).
  - **`content.congress_hearing` kuralı genişletildi:** "testimony", "questioned/questioning", "under oath", "deposition", "congressional", "House panel/intelligence/oversight", "by the House" eklendi. Böylece NPR'nin #646 ve #648 olayları `legal_regulatory` oluyor. #647 ve #649 (röportaj/yorum başlıkları; ifade sözcüğü yok) türsüz kalıyor.
  - **"recall" yanlış pozitifi:** `content.restructuring` artık "do not / don't / could not / I recall" kalıplarını (hatırlama) ürün geri çağırma saymıyor; "recalls 2 million vehicles" yine `restructuring`.
  - **`reclassify --type-changes-only` (yeni):** yalnız türü/kind'ı değişen olaylara dokunur. Önceden var olan bir sorun bulundu: genel `reclassify` kipi resmî duyurularda M10.24'teki duyuru türü puanını başlık-öncülü puana geri çevirir (kuru çalıştırmada türü değişmeyen 31 olayda puan girdisi/not değişiyor; bunların çoğu resmî duyuru, ör. #13 23→33, #18 44→36.5). Bu kip o sorunu önler; genel kip DEĞİŞTİRİLMEDİ. `npr` başlıkla sınıflandırılan sağlayıcılara eklendi.
  - **Gerçek DB'ye UYGULANDI (kurul: "Yes, apply", 2026-12-07).** Yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre_M10.29b_reclassify.20261207-001714.db`; `reclassify --type-changes-only --apply` → 11 olay, ikinci kuru çalıştırma 0. Yedekle karşılaştırma: yalnız bu 11 olay değişti; olay 658 = 658, kaynak 678 = 678, birleştirme önerisi 96 = 96; resmî duyuru puanları korundu (#13 23.0, #18 44.0). Değişenler: 9 Nvidia/Kongre olayı `legal_regulatory` oldu (#246, 286, 296, 382, 477, 513, 523, 577, 646; puan 33.5→43.0), #648 `restructuring`→`legal_regulatory`, #596 `restructuring`→tür yok (aynı "could not recall" hatası, başka kaynak).
  - **Geçici kopyada önizleme** (`regroup_events` kuru çalıştırma, yeniden sınıflandırılmış kopya): **0 otomatik birleştirme**; #646 14, #648 7, #650 16 olayla birleştirme ÖNERİSİ (insan onayına). Tüm DB'de 183 belirsiz çift var; `regroup_events --apply` hepsini `#/merges`'e öneri olarak yazacağı için çalıştırılmadı.
- **Kontroller:** backend 1307 geçti / 7 seçilmedi (12 yeni test: "recall" anlamı, Kongre ifadesi kuralı, `--type-changes-only`; mevcut `test_m71` kural testi değişmeden geçiyor).
- **Sonraki adım:** kurul kararı — (1) ~~yedekten sonra `reclassify --type-changes-only --apply`~~ (yapıldı, 2026-12-07); (2) bu olaylar için `#/merges` önerileri üretilsin mi; (3) makro başlık kuralları (istihdam, enflasyon, faiz); (4) ~~NPR zamanlanmış toplamaya açılsın mı~~ (açıldı, M10.36, 2026-12-08).

## M10.28 — Özgün muhabirlik yapan yayıncılar araştırması (2026-12-06; yalnız belge)

- **Kurulun talimatı:** "devam"; okunacak siteleri kurul seçti: "NYT (developer.nytimes.com), BBC (bbc.co.uk / bbc.com), CNBC ve NPR (cnbc.com, npr.org), SCMP (scmp.com)".
- **Ne yapıldı:** resmî şart/SSS/RSS dizin sayfaları uygulama içi tarayıcıda okundu; hesap, anahtar, şart/çerez kabulü ve haber çağrısı yok. Ayrıntı: `docs/DATA_SOURCES.md` → "M10.28".
- **Sonuç:**
  - **NYT API ❌:** yeni hesap kaydı kapalı; içerikle "yazılım ürünü geliştirme" ve YZ eğitimi yasak; gelecekte ücretli katmanı olacak uygulama da ticari sayılıyor.
  - **BBC RSS ❌:** bireyin akıştan meta veri çıkarması yasak; "bilgisayarla analiz" izne bağlı.
  - **CNBC ❌ (şimdilik):** RSS dizini HTTP 403; şartlar okunamadı.
  - **SCMP ❌:** "China Tech" akışı var ama her türlü otomatik erişim, metin-veri madenciliği ve meta verinin ML ile işlenmesi yasak → Çin teknoloji kapsamı kapanmadı.
  - **NPR 🟡:** başlık/özet/bağlantı akışı kişisel site/uygulamada gösterilebilir ve alıntılanabilir; YZ eğitimi/geliştirmesi yasak; yerel modelle yorum ve veritabanında işleme için açık madde yok → **kurul kararı gerekir**. Akış dizini 404, akış adresleri doğrulanmadı.
- **Kod/DB değişikliği yok.** Bağımsız editoryal haber açığı **kapanmadı**; ürünleştirilebilir özgün muhabirlik yine yalnız lisansla (AP, Reuters, Dow Jones, MT Newswires — M9.0).
- **Sonraki adım:** kurulun NPR kararı (DATA_SOURCES "Kurul kararı gereken madde"); "uygun" denirse önce resmî akış dizini doğrulanır, sonra varsayılan kapalı bir adaptör yazılır.

## M10.27 — Korumanın çıkardığı ifadenin tam metni (2026-12-06)

- **Kurulun talimatı:** "Evet, düzelt" (M10.26'da bulunan sınırlama: koruma çıkardığı ifadenin yalnız ilk 120 karakterini saklıyordu; 24 ifadenin 9'u kesikti).
- **Ne yapıldı:** `Unknown` şemasına isteğe bağlı `removed_text` (en çok 2000 karakter). `service.ground_detailed` çıkardığı ifadenin tamamını buraya yazar; analiz panelinde görünen soru ("…: «ilk 120 karakter»") aynen kalır. Değerlendirme ekranı (`/api/review/items`) tam metin varsa onu kullanır ve "kesik" işaretlemez; eski kayıtlarda önceki gibi ilk 120 karakter + kesik işareti.
- **Etki:** şema sürümü (`SCHEMA_VERSION`) değişmedi, kayıtlı analizlerin önbelleği geçersizleşmedi; veritabanı şeması değişmedi (alan analiz JSON'unun içinde). Eski 9 kesik ifadenin tam metni geri getirilemez; yalnız bundan sonra üretilen analizler tam metinle saklanır.
- **Kontroller:** backend 1287 geçti / 7 seçilmedi (3 yeni: tam metnin saklanması ve kısa sorunun korunması, eski kayıtların geçerliliği, değerlendirme ekranında tam metin tercihi). Frontend değişmedi.

## M10.26 — AI analizlerinin insan değerlendirmesi (altın küme) (2026-12-06)

- **Kurulun talimatı:** "devam"; seçenekler arasından "Değerlendirme ekranı + tablo onayı" seçildi (yeni `human_labels` tablosu açıkça onaylandı).
- **Neden:** şimdiye kadarki kalite ölçümleri tek değerlendiricili (Claude) idi; bağımsız insan etiketi yoktu (yol haritası: "Bağımsız insan incelemesi ve altın küme ölçümü").
- **Ne yapıldı:**
  - Yeni tablo `human_labels` (analysis_id, layer, item_index, item_text, label, note, labeled_at; öğe başına tek kayıt). Gerçek DB'de YALNIZ bu tablo oluşturuldu, mevcut tablolara dokunulmadı. Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1026-human-labels.20261206-183914.db`.
  - API: `GET /api/review/items` (salt okunur), `POST /api/review/labels` (etiket yaz/değiştir; geçersiz etiket/katman 422, öğe yoksa veya DEMO analizse 404, metin uyuşmazsa 409 — hiçbir şey yazılmaz), `GET /api/review/summary` (katman × etiket sayıları).
  - Ekran `#/review` ("AI değerlendirmesi"): tek soru "Kaynak bu ifadeyi destekliyor mu?" — Destekleniyor / Desteklenmiyor / Bozuk Türkçe / Karar veremedim, isteğe bağlı not. Analiz başına kaynak başlıkları ve kısa özetleri, modelin alıntısı, korumanın çıkarma gerekçesi; "Yalnız etiketsizleri göster".
  - Kapsam: yalnız yerel model (DEMO olmayan) analizleri; modelin yorumları, izleme maddeleri, tahmin gerekçeleri ve korumaların ÇIKARDIĞI yorumlar (bunlarda "Destekleniyor" korumanın fazla katı davrandığını gösterir). Olgu ve kaynak iddiaları kodla üretildiği için listelenmez; korumanın özet soruları da listelenmez.
- **Gerçek veri:** 11 analizde 64 öğe (11 yorum, 25 izleme maddesi, 4 tahmin, 24 korumanın çıkardığı yorum). Hiç etiket yazılmadı (`human_labels` 0 satır): düğmeler tarayıcıda gerçek DB'ye karşı TIKLANMADI, çünkü her tıklama altın kümeye etiket yazar; yazma yolu testlerle doğrulandı.
- **Bulunan sınırlama:** koruma, çıkardığı ifadenin yalnız ilk 120 karakterini saklıyor (`service.ground_detailed`). 24 ifadenin 9'u bu yüzden kesik; ekranda "…" ve açıklama gösteriliyor ("Karar veremedim" önerilir). Eski analizler için tam metin geri getirilemez.
- **Kontroller:** backend 1284 geçti / 7 seçilmedi (4 yeni), frontend 150 geçti (4 yeni), `tsc -b` ve `oxlint` temiz; tarayıcıda gerçek veriyle ekran açıldı, konsolda hata yok, 390 px'de yatay taşma yok.
- **Sonraki adım:** sizin etiketlemeniz. Etiketler geldikçe `GET /api/review/summary` ile korumanın yanlış pozitif oranı ve modelin desteklenmeyen yorum oranı ölçülebilir; korumanın çıkardığı metnin tamamını saklamak (120 karakter sınırı) ayrı küçük bir iş.

## M10.25 — EIA gösterge revizyon bildirimi (2026-12-06)

- **Kurulun talimatı:** "diğer adıma geçelim"; seçenekler arasından "EIA revizyon bildirimi" seçildi (yol haritası: "Revizyon bildirimi/uyarı mekanizması yok", M2.7).
- **Sorun:** M2.7'den beri EIA revizyonları `indicator_revisions`'a kaydediliyor, ama yalnız gösterge detayında görünüyordu. Göstergeler varsayılan raporda (yalnız olaylar) olmadığı için bir revizyon fark edilmeden geçebiliyordu.
- **Ne yapıldı:**
  - `GET /api/indicators/revisions?days=7` (1–90): son N günde TESPİT edilen revizyonlar (ilk alınan değer hariç), yeniden eskiye; seri Türkçe adı, veri dönemi, önceki → yeni değer ve birim, fark (yalnız birim aynıysa, uygulama hesabı), birim değişimi kalite durumu, gösterge kaydı bağlantısı, DEMO bayrağı. Salt okunur; şema/veritabanı değişikliği YOK.
  - Haftalık rapor ekranında, dönem çubuğunun altında uyarı bandı: "Son 7 günde N gösterge değerinin kaynakta revize edildiği tespit edildi." Her satır gösterge kaydına bağlanır. Tespit zamanının EIA'nın revizyon yayın zamanı olmadığı bantta yazar. Birim değişiminde fark yerine "karşılaştırılamaz" ve uyarı.
  - Revizyon yoksa veya istek başarısızsa bant hiç görünmez; rapor bundan etkilenmez.
- **Kontroller:** backend 1280 geçti / 7 seçilmedi (4 yeni: taklit EIA yanıtıyla uçtan uca revizyon, zaman penceresi, birim değişimi, parametre doğrulama); frontend 146 geçti (3 yeni), `tsc -b` ve `oxlint` temiz. Canlı uygulamada uç nokta 200 döndü, konsolda hata yok.
- **Bilinen sınırlamalar:** gerçek veritabanında henüz hiç revizyon yok (32 gözlem, hepsi ilk değer); bant gerçek veride görülmedi, yalnız testlerle doğrulandı. Bildirim uygulama içidir (e-posta/masaüstü bildirimi yok). Pencere sabit 7 gün; rapor döneminden bağımsızdır.
- **Sonraki adım:** EIA göstergeleri için olaya terfi kuralı hâlâ beklenti verisine bağlı; yol haritasındaki diğer açık maddeler kurul kararı bekliyor.

## M10.24 — Resmî düzenleyici duyurularında tür bazlı önem puanı (2026-12-05)

- **Kurulun talimatı:** "devam edelim" (yol haritasındaki açık madde: "resmî duyuruların türünü/önemini ayıran sınıflandırma (rutin seminer ile uygulama kararı aynı puan bandında)").
- **Sorun (gerçek veri):** düzenleyici duyurularının önem girdileri yalnız konuya bakıyordu. "Yaptırımın **sona erdirilmesi**" yeni yaptırımla, bir bankanın **eski çalışanına** verilen yaptırım American Express'e verilenle, "SEC Morgan Stanley'i suçladı" rutin bir rehberle (hepsi 33), FOMC **kararı** iskonto oranı toplantı **tutanağıyla** (36,5) aynı puandaydı.
- **Çözüm:** `app/ingestion/regulator_kind.py` — başlıktan, sıralı ve açıklanabilir kurallarla 7 tür. Tür yalnız **düzenleyici etki, piyasa yayılımı ve yenilik** girdilerini ayarlar; **finansal büyüklük (başlıktaki tutar) ve varlık önemi (izleme listesi) değişmez**. Eşleşme yoksa girdiler değişmez. Türün adı arayüzde gösterilen `classification_note` alanına eklenir ("Duyuru türü: …").

  | Tür | Düzenleyici etki | Yayılım | Yenilik |
  |---|---|---|---|
  | Para politikası kararı / projeksiyonu | 0,4 | 0,9 | 0,9 |
  | Kurum veya şirkete yönelik yaptırım / suçlama | 0,7 | 0,3 | 0,6 |
  | Kural önerisi / kabulü | 0,6 | 0,4 | 0,6 |
  | Toplantı tutanağı (karar daha önce açıklandı) | 0,2 | 0,4 | 0,3 |
  | Bir kişiye yönelik yaptırım | 0,2 | 0,1 | 0,4 |
  | Rehber / bilgilendirme / etkinlik | 0,15 | 0,1 | 0,4 |
  | Yaptırımın sona erdirilmesi | 0,15 | 0,1 | 0,3 |

  Değerler sezgiseldir, kalibre edilmemiştir; amaç sıralamayı düzeltmek.
- **Toplama:** `official_rss` yalnız düzenleyici akışlarında (SEC, Fed) türü uygular; şirket akışları değişmez. Zamanlanmış toplama çalışma ağacından çalıştığı için **yeni** düzenleyici duyuruları bir sonraki çalıştırmadan itibaren yeni puanla gelir.
- **Kayıtlı olaylar:** `python -m app.tools.rescore_regulator` — varsayılan kuru çalıştırma (DB salt okunur açılır); `--apply` önce SQLite yedeği alır; `--db` başka dosya. Yalnız TÜM kaynakları `official_rss` + `regulator` olan olaylar; tekrar çalıştırmak değişiklik üretmez.
- **Kuru çalıştırma (gerçek DB, yazma yok):** 23 olay değişir. Örnekler: FOMC kararı ve projeksiyonlar 36,5 → **44**; SEC kripto dolandırıcılığı ($37M) 26,5 → 41; şirket yaptırımları 33 → 38; kural önerileri 33 → 37,5; tutanaklar 36,5 → **26,5**; bireysel yaptırımlar 33 → 23; proxy rehberi 33 → 22; yaptırımın sona ermesi 33 → **21**. Kopya DB'de `--apply` + ikinci çalıştırma (0 değişiklik) doğrulandı. **Gerçek DB'ye UYGULANDI (2026-12-06, kurul: "Evet, yedekle ve uygula")** — yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1024-rescore.20261206-001614.db`; 23 olay yazıldı, ikinci kuru çalıştırma 0 değişiklik. Ek: #79 (Backward Hat Capital, tutarlı) 42 → 47. **M10.24b (kurul: "Evet, düzelt"):** #13 "Former Western Asset Co-CIO" bireysel kurala uymadığı için şirket yaptırımı sayılmıştı (38). Bireysel kural artık "former … CEO/CFO/CIO/Co-CIO/president/portfolio manager/trader/…" unvanlarını da tanıyor; "X and (Its) Former CEO" (şirket de suçlanıyor) yaptırım olarak kalır. Araç eski "Duyuru türü" etiketini artık yerinde güncelliyor (ikinci kez eklemiyor). Gerçek DB'ye UYGULANDI — yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m1024-rescore.20261206-175540.db`; yalnız #13 değişti (38 → 23), ikinci kuru çalıştırma 0. Backend 1276 geçti / 7 seçilmedi.
- **Bilinen sınır:** American Express yaptırımı ile küçük bir bölge bankasının (Ontario Bancorporation) yaptırımı aynı puanda (38): ikisi de izleme listesinde değil, varlık önemi eşit. Bu, ayrı bir konu (izleme listesi dışı şirketlerin büyüklüğü).
- **Testler:** `tests/test_m1024_regulator_kind.py` (18 test: 14 gerçek başlık, eşleşmeyen başlık, sıralama, yeniden puanlama idempotent ve haber olaylarını atlıyor, Fed akışı uçtan uca). Backend tam paket **1271 geçti**, 7 seçilmedi (tek uyarı önceden var olan httpx uyarısı). Frontend değişmedi.

## M10.23 — Dil denetimine iki kalıp (2026-12-05)

- **Kurulun talimatı:** "Evet, ekle" (M10.22'de görülen iki kalıbın dil denetimine eklenmesi).
- **Eklenenler** (`app/analysis/glossary.py`):
  1. **Cümle ortasında çift çekince** (`BAD_TERMS`): "olabilir" cümle sonunda değilse ve aynı yan cümlede ikinci bir "-abilir/-ebilir" geliyorsa ("…ihracatı olabilir bu durumdan etkilenerek azalabilir"). Virgül, noktalı virgül veya bağlaçla (ve, veya, ya da, ama, ancak, fakat) ayrılan iki yan cümle geçerli sayılır.
  2. **Türkçe cümlede İngilizce parça** (`english_fragment`): tahmin denetimindeki İngilizce ülke/bölge adı listesi (M10.4) artık yorumlara ve izleme maddelerine de uygulanıyor; ayrıca İngilizce iyelik eki ("Nvidia's", "chips' ban"). « » / tırnak içindeki alıntılar ve olayın kendi şirket/sektör/ülke adları (ör. "McDonald's") hariç.
  - Üç dil denetimi noktası (yorum, izleme maddesi, tahmin) tek giriş `language_problem(text, names)` üzerinden çalışıyor.
- **Yanlış pozitif ölçümü:** bugüne kadar üretilmiş **1086 Türkçe metin** (veritabanındaki analizler, `docs/eval` değerlendirme dosyaları, M10.22 ölçümü) üzerinde: yeni kurallar 7 metni işaretledi, **7'si de gerçek hata** (5 İngilizce bölge adı, 2 çift çekince); yanlış pozitif görülmedi (Claude'un okuması). **Uyarı:** hedeflenen kötü cümleler bu setin içinde; kurallar onlara bakılarak yazıldı.
- **Yeniden ölçüm (aynı 10 olay, `ollama-13`, kayıt yok; model çıktısı `temperature=0` ile M10.22 ile aynı):**

  | | Eski istem (`ollama-12`) | `ollama-13` | `ollama-13` + M10.23 |
  |---|---|---|---|
  | Kalan yorum | 13 | 16 (3'ü kötü) | **13 (hepsi düzgün)** |
  | Hiç yorumu kalmayan olay | 4 | 1 | 3 (#130, #151, #225) |
  | Alıntı denetiminden düşen | 10 | 2 | 2 |

- **Sonuç:** kötü yorumlar artık gösterilmiyor. Bedeli: #130 ve #225 yorumsuz kalıyor (kullanıcı "yorum üretilemedi" görür; uydurma ya da bozuk metin görmez). Eski isteme göre yorumsuz olay 4 → 3. Darboğaz hâlâ 8B modelin Türkçe yazımı.
- **Testler:** `tests/test_m1023_language_guard.py` (15 test: 5 kötü, 8 geçerli cümle, ad istisnası, `ground_detailed` uçtan uca). Backend tam paket **1253 geçti**, 7 seçilmedi (tek uyarı önceden var olan httpx uyarısı). Frontend değişmedi.
- **Etki:** yalnız yeni üretilen analizler; kayıtlı analizler değişmez.

## M10.22 — Yorum istemi düzeltmesi: alıntı seçimi (2026-12-05)

- **Kurulun kararı (kurulun sözü: "istemi düzeltelim kanka donanımım elvermiyor çünkü"):** daha güçlü model yerine istem düzeltmesi.
- **Değişiklik:** `prompts.py` 2. kural netleştirildi (yeni kural eklenmedi; istem zaten 18 kural). Alıntı **3–8 sözcük, en çok 60 karakter**; başlığın ilk sözcüğünden kopyalamaya başlamamak, yalnız cümleyi destekleyen sözcükleri seçmek, başlığın/cümlenin tamamını kopyalamamak. **Kurgu** bir örnek eklendi ("Acme halts battery shipments…" → "halts battery shipments"); değerlendirme olaylarından örnek alınmadı. `PROMPT_VERSION` `ollama-12` → **`ollama-13`**. JSON şeması (100 karakter) ve korumalar **değişmedi**.
- **Etki:** istem sürümü önbellek anahtarına girdiği için kayıtlı Ollama analizleri **bayat** görünür ("Güncel kaynaklarla yeniden üret" düğmesi); yeniden üretim kullanıcı isteğiyle olur, otomatik değil.
- **Değerlendirme (kayıt yok, olay başına tek çalıştırma, `temperature=0`):** 10 olay — M10.20'nin 5'i + daha önce kullanılmamış 5 (#214, #417, #476, #225, #12).

  | | Eski (`ollama-12`) | Yeni (`ollama-13`) |
  |---|---|---|
  | Yazılan / kalan yorum | 33 / 13 | 33 / 16 |
  | Hiç yorumu kalmayan olay | 4 | 1 (#151: 4 yorum kavram denetiminden) |
  | Alıntı denetiminden düşen | 10 | 2 |
  | Ortalama alıntı uzunluğu | 11–16 sözcük çoğunlukla | 2–8 sözcük çoğunlukla (#214, #417'de hâlâ başlığa yakın) |

- **Kalite (Claude'un tek değerlendirici okuması, insan incelemesi değil):** eski istemde kalan 13 yorumun neredeyse hepsi düzgün. Yenide kalan 16'nın **3'ü kötü**: #130 Türkçe cümlede İngilizce "Southeast Asian"; #225 "NVIDIA AI chips' ban olabilir…" (İngilizce sözcük + bozuk yapı) ve "…olabilir bu durumdan etkilenerek azalabilir" (çift çekince). Düzgün yorum sayısı ikisinde de **~13**.
- **Sonuç:** hedeflenen sorun (uzun alıntı) belirgin biçimde azaldı ve yorumsuz kalan olay sayısı düştü; toplam kalite artışı küçük. Yeni istem, **dil korumasının yakalamadığı iki kalıbı** ortaya çıkardı: cümle ortasında çift çekince ("olabilir … -abilir") ve Türkçe cümlede İngilizce sözcük/bölge adı. Örneklem küçük (10 olay).
- **Kontroller:** backend tam paket **1238 geçti**, 7 seçilmedi; tek test güncellemesi `test_m39_compose.py` (istem sürümü). Frontend değişmedi.
- **Sonraki adım adayı:** dil korumasına bu iki kalıbı eklemek (çift çekince; Türkçe cümlede çevrilmemiş İngilizce sözcük/bölge adı), sonra aynı 10 olayla yeniden ölçmek.

## M10.21 — Yorumların tamamen çıkarılmasının incelenmesi ve Kongre/Congress düzeltmesi (2026-12-05)

- **Kurulun talimatı:** "Evet, incele" (M10.20'de #130 ve #151'de modelin tüm yorumları çıkarılmıştı).
- **Yöntem:** kayıtlı analizlerdeki koruma gerekçeleri (`unknowns`, `origin="guard"`) okundu; model aynı ayarlarla (`temperature=0`, `seed=0`) **kayıt yapmadan** yeniden çalıştırılıp ham çıktı ve `ground_detailed` gerekçeleri incelendi. DB'ye yazma yok.
- **Neden:** 8 yorumun 8'i alıntı denetiminden (`evidence_ref`) düştü. İstem alıntıyı "2–12 sözcük, başlığın tamamı değil" diye tanımlıyor; denetim en çok 14 sözcük kabul ediyor; ama JSON şeması 100 karaktere izin veriyor. Model 100 karakteri dolduruyor: 15–16 sözcük, çoğu başlığın neredeyse tamamı, sınırda kesilmiş ("data centeroperators", "…on December␣"). Denetim **tasarlandığı gibi** çalışıyor: başlığın tamamını alıntılamak diğer denetimleri (niyet, neden-sonuç, kavram) anlamsız kılar.
- **Denenen iki seçenek (5 olay, kayıt yok):**
  1. Şemada alıntı sınırı 75 karakter: 18 yorumun **8'i** kaldı (mevcut durumla aynı). Model yine uzun metnin başından kopyalayıp sınırda kesiliyor; kesilme yerinde bozuk çıktı üretti ("chip销售", "FOM,").
  2. Denetimde uzun alıntının ilk 12 sözcüğünü arama: **10** yorum kaldı. Eklenen ikisi zayıf: biri Türkçe metinde İngilizce "Southeast Asian", diğeri bozuk Türkçe ("…yasal risklerini artırmak ve…").
- **Sonuç:** darboğaz alıntı kuralı değil, 8B modelin yorum kalitesi. Alıntı denetiminden geçenlerin çoğunu diğer korumalar (niyet, dil, kavram) çıkarıyor. Alıntı kuralı ve şema **değişmedi**.
- **Bulunan yanlış pozitif:** #151'in tahmini "ABD Kongresi" yüzünden düştü, oysa kaynaklarda "US Congress" geçiyor. Ad korumasının Türkçe–İngilizce eşlemesinde "Senato → Senate" vardı, "Kongre → Congress" yoktu. Eşleme eklenince `test_congress_m55.py::test_ai_analysis_does_not_read_congress_data` kırıldı: bu mimari test, Kongre işlem verisinin yapay zekâya gitmediğini `app/analysis/*.py` içinde "congress" **sözcüğü** geçmemesiyle güvenceye alıyordu. Test kendiliğinden zayıflatılmadı; değişiklik geri alınıp kurula soruldu.
- **Kurul kararı (kurulun sözü: "Testi daralt, düzelt"):**
  - **Test daraltıldı:** sözcük yerine **erişim** düzeyinde (AST) kontrol: Kongre/House modüllerinin içe aktarılması (`congress_match`, `routers.congress`, `ingestion.house_*`), `Congress*` modelleri (`CongressTrade`, `CongressFiling`, `CongressIndexFile`; doğrudan ya da `models.` üzerinden) ve Kongre tablo adları yasak. **Güçlendirme:** eski test yalnız `app/analysis/` üst klasörüne bakıyordu; yenisi alt klasörleri de (`providers/`) tarıyor. Dedektörün gerçek erişimi yakaladığı 7 örnekle, çeviri sözcüğüne izin verdiği 1 örnekle test edildi.
  - **Eşleme eklendi:** `guards.py` `EXONYMS`'e `"kongre": ("congress", "congressional")`. Türkçe "Kongre/Kongresi" artık yalnız kaynakta "Congress/Congressional" geçiyorsa yerinde sayılıyor; geçmiyorsa yine işaretleniyor (test: `test_m1021_kongre_matches_congress_in_sources`).
  - **Etki:** yalnız yeni üretilen analizleri etkiler; kayıtlı analizler değişmez (girdi anahtarı aynı olduğu için #151 önbellekten gelir).
- **Kontroller:** backend tam paket **1238 geçti**, 7 seçilmedi (tek uyarı önceden var olan httpx uyarısı). Frontend değişmedi.

## M10.20 — İddia düzeyi doğrulamanın gerçek veride denenmesi (2026-12-04)

- **Kurulun talimatı:** "devam edelim o zaman" (M10.19 sonunda önerilen: birkaç çok kaynaklı olayı yerel Ollama ile analiz etmek).
- **Yapılan:** DB yedeği `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.20_20261204_204552.db`. Yerel Ollama (`qwen3:8b`) ile 5 yeni analiz (kayıt 7–11): çok kaynaklı #130 (4 kaynak), #244 (6 kaynak, biri şirket açıklaması), #151 (7 kaynak); resmî belge #8 (NVIDIA 8-K finansal sonuçlar), #18 (FOMC açıklaması). Süre 30–100 sn/analiz. Kod değişmedi.
- **Seçim kısıtı:** gerçek veride `corroborated` veya `disputed` olay **yok** (439 `single_source`, 27 `confirmed_by_primary_source`): haberler toplayıcıdan geldiği için toplamda tek köken sayılıyor.
- **Sonuç — ifade düzeyi:** 38 ifade (19 olgu + 19 kaynak iddiası): 34 `single_source`, 4 `confirmed_by_primary_source`; metin kontrolünde 38'i de "uyumsuzluk yok".
- **Önemli bulgu:** olgular ve kaynak iddiaları M3.7'den beri **kodla**, kaynak başına bir ifade olarak üretiliyor ("X … kaydını yayımladı", "Başlığa göre: «başlık»"). Bu yüzden her ifade tek kaynağa atıf yapıyor ve metin kontrolü yapısı gereği uyumlu çıkıyor. M10.18–M10.19 bugünkü akışta yeni bir hata yakalamıyor; durumu görünür kılıyor ve sağlayıcı değişirse, eski analizlerde veya birleştirme sonrası atıflar kaydığında güvenlik ağı oluyor. Bu, M10.18 tasarlanırken gözden kaçtı.
- **Model yorumları:** model yalnız yorum katmanını yazıyor. #244: 3, #8: 3, #18: 2 yorum (hepsi çekinceli, `low` güven, atıflı). **#130 ve #151'de modelin tüm yorumları korumalarca çıkarıldı** (5 ve 6 ifade); kullanıcı bu iki olayda yorum görmüyor. Ham model çıktısı saklanmadığı için hangi korumanın çıkardığı bu turda belirlenemedi.
- **Sonraki adım adayı:** #130/#151'de yorumların neden tamamen çıkarıldığını, ham çıktıyı salt okunur yeniden üretip `ground_detailed` gerekçeleriyle incelemek.

## M10.19 — İddia düzeyi doğrulama, ikinci dilim: metin kontrolü (2026-12-03)

- **Kurulun talimatı:** "devam" (M10.18 sonunda önerilen sonraki dilim).
- **Ne değişti:** M10.18'deki ifade düzeyi duruma, **yalnız atıf yapılan kaynağın saklanan metnine** (başlık, izinli kısa özet, yayıncı adı, yayın tarihi, kayıtlı yayıncı iddiası) karşı bir kontrol eklendi. Mevcut korumalar (M3.5) sayı ve adları **tüm** kaynaklarla karşılaştırıyordu; bu kontrol yanlış kaynağa yapılan atfı yakalar.
  - **Kaynakta olmayan anlamlı sayı** → ifade `unverified` olur. Gerekçe, kaynak kuralına göre hangi durumun çıkacağını da yazar.
  - **Kaynakta olmayan özel ad** → yalnız uyarı, durum değişmez (Türkçe çeviri/ek yanlış alarm üretebilir). Olayın şirket/sektör/ülke üst verisi ve Türkçe ülke adlarının İngilizce karşılıkları işaretlenmez.
  - **Uyumlu** → "uyumsuzluk yok". Bu ifadenin doğru olduğunu **kanıtlamaz**; gerekçe bunu açıkça söyler.
  - Saklanan metin yoksa → "kontrol edilemedi".
- **Arayüz:** doğrulama rozetinin yanında "Metin: …" rozeti (uyarılar renkli).
- **Değişmeyenler:** yeni model çağrısı, veritabanı veya şema sürümü değişikliği yok; hâlâ okuma anında hesaplanıyor, saklanmıyor.
- **Testler:** backend `tests/test_m1019_claim_text_check.py` (7 test); M10.18 API testi yeni alanlara göre gevşetildi. Frontend `m1018.test.tsx` metin rozetini de kontrol ediyor. Tam paketler: backend **1229 geçti**, 7 seçilmedi (tek uyarı önceden var olan httpx uyarısı); frontend **143 geçti**; `tsc -b` ve `oxlint` temiz.
- **Gerçek veri (salt okunur):** 4 analiz, 8 ifade; 8'i de "uyumsuzluk yok", hepsi `single_source`. İfadelerin çoğu başlığı doğrudan alıntıladığı için bu, kontrolü zorlayan bir örneklem değil; uyumsuzluk durumları yalnız testlerde görüldü.
- **Bilinen sınırlar:** sezgisel. Yazıyla yazılmış sayılar ("üç milyar") ve küçük harfle yazılan adlar yakalanmaz. "U.S." gibi kısaltmalar sözcük olarak ayrışmadığı için "ABD" ifadesi böyle bir başlıkta uyarı verebilir. Tam metin okunmadığından anlam düzeyinde destek kontrolü yok.

## M10.18 — İddia düzeyi doğrulama, ilk dilim (2026-12-03)

- **Kurulun seçimi:** "İddia düzeyi doğrulama".
- **Ne değişti:** olay analizindeki her **olgu** ("Ne oldu?") ve her **kaynak iddiası** artık kendi doğrulama durumunu ve gerekçesini gösteriyor. Durum, olayla **aynı kurallarla** (`verification.verify`: birincil belge, bağımsızlık, ajans kopyaları, toplayıcı kayıtları, şirket açıklaması, çelişki) ama **yalnız o ifadenin atıf yaptığı kaynaklardan** hesaplanıyor. Örnek: olay 3 bağımsız kaynakla "teyit edildi" olsa da tek kaynağa dayanan bir ifade "Tek kaynak" görünür.
- **Kurallar:** çözülebilen atfı olmayan ifade `unverified`. İfade çelişen kaynağa atıf yapıyorsa `disputed`; olayda atıf yapmadığı çelişen bir kaynak varsa gerekçeye not düşülür. Her gerekçe şu uyarıyla biter: atfın doğruluğu yapay zekânın kaynak göstermesine ve kod denetimine dayanır, kaynak metni ayrıca okunmadı.
- **Saklama yok:** durum analiz okunurken olayın **güncel** kaynaklarından hesaplanır (`app/claim_verification.py`, `service._with_claim_status`); birleştirme veya yeni kaynak sonrası analiz yeniden üretilmeden güncellenir. Kaynak olaydan ayrıldıysa analizin kendi kaynak kaydı kullanılır. Yeni model çağrısı, veritabanı veya şema değişikliği yok (`SCHEMA_VERSION` 4 kalır; yeni alan isteğe bağlı).
- **Arayüz:** olgu ve iddiaların yanında doğrulama rozeti ve kısa gerekçe; eski sabit "doğrulanmadı" rozeti yalnız alan yoksa (eski yanıt) gösterilir. Bölüm etiketi "Doğrulanmadı" yerine "Kaynağın iddiası".
- **Testler:** backend `tests/test_m1018_claim_verification.py` (9 test) ve tam paket **1222 geçti**, 7 seçilmedi (tek uyarı önceden var olan httpx kullanımdan kaldırma uyarısı). Frontend `m1018.test.tsx` (2 test) ve tam paket **143 geçti**; `tsc -b` ve `oxlint` temiz.
- **Gerçek veri (salt okunur):** veritabanında 4 analiz (2 Ollama, 2 mock), 8 ifade; hepsi tek kaynaklı olaylara ait, hepsi `single_source`, atıfsız ifade yok. Örneklem küçük; farklı durumlar yalnız testlerde görüldü.
- **Bilinen sınırlar:** kaynak gövdesi okunmadığı için "kaynak bu ifadeyi gerçekten destekliyor mu" kontrol edilmiyor (sonraki dilim adayı: izinli kısa alıntı/özetle metin eşleştirme). Eski `verified` alanı geriye uyumluluk için duruyor ve hep `false`.

## M10.17 — GDELT yeniden denemesi (2026-12-03, yalnız deneme)

- **Ne yapıldı:** adaptör üzerinden tek istek (en çok 5 kayıt, son 24 saat), yeniden deneme yok, DB'ye yazma yok.
- **Sonuç:** HTTP 429 (12,0 sn), ~2 ayın ilk isteği. Dört denemenin dördü 429. Sınır IP/trafik düzeyinde görünüyor.
- **Karar:** GDELT varsayılan kapalı kalır ve yeniden denenmez; yol haritasındaki açık maddeden çıkarıldı. Kod değişmedi. Ayrıntı: `docs/DATA_SOURCES.md` → "GDELT — 4. canlı deneme".

## M10.16 — Alphabet ve Amazon akış araştırması (2026-12-03, yalnız araştırma)

- **Alphabet:** resmî RSS hâlâ yok (`abc.xyz` akış adresleri 404). Değişiklik yok.
- **Amazon:** `aboutamazon.com` ana sayfası `https://www.aboutamazon.com/rss/feed.rss` akışını resmî olarak duyuruyor; HTTP 200, 10 öğe, hepsi tarihli, şirketin kendi duyuruları. `robots.txt` izin veriyor (`Crawl-delay: 10`).
- **Şartlar:** geçerli şartlar amazon.com Conditions of Use; sayfa Claude'u "yetkisiz yapay zekâ ajanı" diye engelledi, engel aşılmadı. Kurul metni kendisi okuyup sohbete kopyaladı: lisans kişisel/ticari olmayan kullanım için ve "data mining, robots, or similar data gathering and extraction tools" kullanımını kapsamıyor.
- **Kurul kararı (kurulun sözü: "tamam amazonu ekleme"):** akış **eklenmedi**, Amazon kapsam dışı. Amazon gelişmeleri SEC EDGAR ve Finnhub üzerinden gelmeye devam ediyor.
- **Ayrıntı:** `docs/DATA_SOURCES.md` → "M10.16". Kod değişmedi, test gerekmedi.

## M10.15 — AMD ve Google kullanım şartları (2026-12-03, araştırma; yol haritasındaki "AMD/Google şartları" açık maddesi)

- **Neden önemli:** uygulama `amd_ir` ve `google_blog` akışlarından zaten topluyordu ama şartlar M3.1'de okunamamıştı.
- **Okunanlar:** AMD "Terms of Use / Copyright" (`amd.com/en/legal/copyright.html`) ve Google Terms of Service (`policies.google.com/terms`, 30 Temmuz 2026 sürümü); iki `robots.txt` yeniden kontrol edildi. Ayrıntılı tablo: `docs/DATA_SOURCES.md` → "M10.15".
- **Bulgu:** AMD'de bot yasağı yok; kullanım "kişisel ve/veya bilgi amaçlı", ticari/kamusal amaçla çoğaltma, iletme ve yeniden yayımlama yasak. Google otomatik erişimi `robots.txt`'ye bağlıyor; `blog.google` RSS'i kapatmıyor.
- **Sonuç:** mevcut kullanım (kişisel, yerel, 60 dakikada 1 istek, yalnız başlık/bağlantı/tarih) çelişmiyor; kod davranışı değişmedi. **Ürünleştirmeden önce AMD'den yazılı izin gerekir.** AI izin kaydında `official_rss` `unverified` kalır; yalnız açıklaması güncellendi.
- **Kontroller:** yalnız açıklama metni değişti; backend 1213 geçti / 7 seçilmedi. Hukuki görüş değildir.

## M10.14 — EIA kalan seriler (2026-12-03, backend; yol haritasındaki "EIA kalan seriler" açık maddesi)

- **Doğrulama (canlı, anahtar hiçbir çıktıda yok):** `WGTSTUS1` ve `WDISTUS1` `petroleum/stoc/wstk` seri listesinde var; `natural-gas/stor/wkly` rotası geçerli (haftalık, `YYYY-MM-DD`, veri kolonu `value`); üç serinin her biri için son 3 dönem HTTP 200 ile geldi, birimler `MBBL`/`BCF`. Ayrıntı ve değerler: `docs/DATA_SOURCES.md` (EIA bölümü).
- **Ne yapıldı:** üç seri `verified=True` ve resmî adları API'deki `series-description`'dan birebir; benzin Türkçe adı "toplam benzin stokları" (resmî ad "Total Gasoline"). Birim açıklaması tek tabloda (`UNIT_EXPLAINED`: MBBL = bin varil, BCF = milyar fit küp); değerler dönüştürülmez. Yeni kayıt türü/kural yok: mevcut gösterge (`indicator`) ve revizyon takibi aynen uygulanır.
- **Yazmasız gerçek okuma (adaptör üzerinden):** 4 seri denendi, 0 hata; pencerede seri başına 1 gösterge kaydı, revizyon takibi için seri başına 6 dönem. Örnek kayıt: "EIA göstergesi: ABD (Alt 48) doğal gaz depolama — 2026-11-20", değer 3858 BCF, değişim −24 BCF (uygulama hesabı).
- **DB:** bu adımda yazılmadı. Zamanlanmış görev EIA'yı 6 saatte bir çalıştırıyor (son 08:00 UTC); bir sonraki çalıştırma (≈14:00 UTC) üç seriyi ilk kez kaydedecek.
- **Kontroller:** backend 1213 geçti / 7 seçilmedi. Mock yanıtları yalnız ham petrol satırı döndüren 11 test yardımcısı açıkça `series=CRUDE_ONLY` ile sabitlendi (önceden varsayılan listenin tek seri olduğuna dayanıyorlardı); varsayılan seri testi 4 seriyi ve resmî adların dolu olduğunu kontrol eder; yeni test BCF açıklamasını ve değişimi doğrular.
- **Sınırlar:** EIA her çalıştırmada 1 yerine 4 istek atar (6 saatte bir; sınırın çok altında). Göstergeden olaya terfi kuralı hâlâ yok (beklenti/konsensüs verisi gerekir).

## M10.13 — Akış düzeyinde uyarılar (2026-12-03, backend + frontend; kurul: "Evet, yedekle ve ekle")

- **Sorun:** `official_rss` 8 akışı (SEC, Fed ×2, NVIDIA, AMD, Microsoft, Google, Apple) tek kaynak olarak topluyor. Bir akış hata verince yalnız "kısmen başarılı" görünüyordu; HTTP 200 dönüp hiç kayıt okunamayan (boş) akış ise hiç görünmüyordu. Örnek: tüm son çalıştırmalar "başarılı" iken iki Fed akışından 27 Kasım'dan beri yeni kayıt yok (yeni yayın olmamasından da olabilir; artık ayırt edilebilir).
- **Ne yapıldı:**
  - Adaptör her akış için `{key, status: ok|error|empty, items, message}` üretir; **boş akış başarısız birim sayılır** (çalıştırma `partial` olur, sessiz geçmez).
  - Koşucu bunu `ingestion_runs.units` (JSON, boş olabilir) sütununa yazar; mesajlar aynı maskelemeden geçer.
  - `GET /api/sources/status`: kaynak başına `units` — her akışın son durumu, okunan kayıt sayısı, **üst üste sorunlu çalıştırma sayısı** ve son başarılı okuma zamanı (son 30 deneme; `units` olmayan eski çalıştırmalar atlanır).
  - Kaynaklar paneli: "Akışlar: 7/8 sorunsuz" satırı, yalnız sorunlu akışlar için ayrı uyarı ("…3 çalıştırmadır üst üste boş döndü; son başarılı okuma …"), özet satırında "N akışta sorun".
- **DB:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.13_20261203_130304.db` (bütünlük ok) → `ensure_columns` sütunu ekledi; mevcut 250 çalıştırma kaydı değişmedi (`units` boş), bütünlük ok.
- **Kontroller:** backend 1212 geçti / 7 seçilmedi (6 yeni test + eski DB'ye sütun ekleme testi; test fikstüründeki boş Fed akışına bir kayıt verildi, çünkü boş akış artık sorun sayılıyor). Frontend 141 geçti (3 yeni), `tsc -b`/`oxlint` temiz.
- **Gerçek çalıştırma (zamanlanmış görev, 10:30 UTC, #253):** 8/8 akış `ok` (SEC 25, Fed para politikası 15, Fed yaptırım 15, NVIDIA 20, AMD 10, Microsoft 10, Google 20, Apple 20 kayıt okundu); API aynı sonucu üst üste sorun 0 ile döndürdü. Fed akışları sağlıklı: 27 Kasım'dan beri yeni kayıt olmaması yeni yayın olmamasından.
- **Sınırlar:** yalnız `official_rss` akış sonucu kaydediyor (diğer kaynaklar tek birim ya da şirket/seri bazlı). "Boş" ile "yeni kayıt yok" farklıdır: Fed'in az yayın yapması uyarı üretmez, yalnız hiç kayıt okunamaması üretir. Çalışan arka uç yeniden başlatılana kadar API yeni alanı döndürmez.

## M10.12 — Toplama kilidi (2026-12-03, backend; yol haritasındaki "eşzamanlı çalıştırma kilidi" açık maddesi)

- **Sorun:** zamanlanmış görev (`scripts\collect-due.cmd` → `--due`) ile elle başlatılan toplama aynı anda çalışırsa ikisi de aynı "son çalıştırma" kayıtlarını okuyup aynı haberleri yazmaya çalışırdı.
- **Ne yapıldı:** `app/ingestion/lock.py` — kilit dosyası özel oluşturmayla (`O_CREAT|O_EXCL`) alınır; iki süreç aynı anda alamaz. CLI (`python -m app.ingestion`, her kip) kilidi alamazsa **hiçbir şey yazmadan** Türkçe iletiyle çıkış kodu **3** döner; iş bitince (hata olsa da) kilit bırakılır. Ayar: `INGEST_LOCK_PATH` (varsayılan `./ingest.lock`, `backend/` içinde; `.gitignore`'da).
- **Takılı kilit:** çöken bir çalıştırmanın bıraktığı dosya 3 saatten eski olunca devralınır (uyarı loglanır). Sahibi süreç yoklanmaz: Windows'ta `os.kill(pid, 0)` süreci sonlandırır. Dosyada yalnız pid ve başlangıç zamanı var.
- **Kontroller:** backend 1206 geçti / 7 seçilmedi (6 yeni test). Gerçek komut: kilit dosyası varken `--due` → `KİLİTLİ: …`, çıkış 3, `ingestion_runs` 247 → 247 (yazma yok); dosya silindi.
- **Sınırlar:** Görev Zamanlayıcı çıkış 3'ü "başarısız" gösterir (bilinçli: atlanan çalıştırma görünür kalsın). Yeniden gruplama/sınıflandırma araçları (`regroup_events`, `reclassify`) kilidi kullanmaz; elle ve seyrek çalıştırılıyorlar.

## M10.11a — "Failed to fetch" düzeltmesi (2026-12-02, frontend)

- **Neden:** uygulama oturum boştayken önizleme sunucularını (ön uç 5173 + arka uç 8000) durdurdu; sayfa açık kaldığı için ret isteği sunucuya hiç ulaşmadı ("Failed to fetch"). Veritabanında hiçbir karar yazılmadı (tüm öneriler `pending`).
- **Düzeltme:** `api.ts` ağ hatasını ve Vite vekilinin 502/503/504 yanıtını "Sunucuya ulaşılamadı … Hiçbir şey değişmedi" iletisine çevirir; işlem sonucu artık sayfanın altındaki yapışkan çubukta da görünür (üstteki liste ekran dışında kalabiliyordu). Başarısız retten sonra seçim ve öneriler yerinde kalır.
- **Kontroller:** frontend 138 geçti (2 yeni test), `tsc -b`/`oxlint` temiz. Tarayıcı: arka uç durdurulup ret denendi → anlaşılır hata, DB değişmedi; arka uç yeniden açılınca liste yüklendi.
- **Sınır:** sunucular oturum dışında çalışmaz; kendiniz kullanırken README'deki iki komutla (uvicorn + `npm run dev`) başlatın. Arka uç açılışında veri toplama yeni öneriler ekleyebilir (sayı 85 → 100).

## M10.11 — Güvenli toplu ret (2026-12-02, backend + frontend, kurul: "topluca reddetmek arada accurate olanların da reddedilmesine sebep olup bizi doğru yoldan uzaklaştırmasın" → "Evet, bu yoldan yap")

- **Ölçüm (yazmadan, 85 öneri başlıklarıyla tek tek okundu):** ~20 çift muhtemelen aynı olay (İsrail altyapı duyurusu 5, NVIDIA'nın kendi ihracat kontrolleri 8, Kongre ifadesi 5, Gigabyte 1, Güneydoğu Asya sevkiyat 1), ~10 belirsiz, ~55 açıkça farklı. Aynı olay olanların çoğunun KAYITLI benzerliği en düşük aralıkta (0,04–0,12 ya da yok); birebir aynı başlıklı #244↔#250 kayıtta 0,05. Kayıtlı değer öneri anındaki eski karşılaştırmadan kalma; benzerlik eşiğiyle toplu ret tam olarak doğru eşleşmeleri reddederdi. Bu sınıflandırma Claude'un başlık okumasıdır, karar değildir.
- **Ne yapıldı (eşik YOK):**
  - `GET /api/grouping/review`: her öneriye `current_title_similarity` (güncel başlıklarla, yalnız bilgi), `cluster` ve `cluster_event_ids` (öneriyle bağlı olayların bağlantılı bileşeni); liste kümelere göre sıralı.
  - `POST /api/grouping/suggestions/reject-batch {ids}`: yalnız verilen kimlikler (1–200); hepsi ya da hiçbiri (bilinmeyen 404 / karara bağlanmış 409 → hiçbir şey yazılmaz).
  - `GET /api/grouping/rejected` ve `POST …/{id}/reopen`: ret geri alınır (öneri yeniden `pending`).
  - Arayüz: kümeler bağlam olarak (olay listesi + "Küme yalnız bağlamdır" notu), her öneride "Reddetmek için seç" kutusu (hiçbiri seçili gelmez), seçim çubuğu → "Seçilileri reddet…" → kimlikleri listeleyen ikinci onay; "Reddedilenler (geri alınabilir)" listesinde "Geri al". Tekli ret düğmesi kaldırıldı (ret artık seçim + onayla). Birleştirmeden sonra liste sunucudan yeniden yüklenir.
  - **Bilinçli olarak YOK:** "kümedeki tümünü seç" düğmesi. Gerçek veride bir küme 15 olay / 54 öneriyi bağladı ve aynı olay olan çiftlerle farklı olayları birlikte içeriyordu; küme düzeyinde seçim doğru eşleşmeleri reddettirirdi (ilk sürümde vardı, tarayıcı kontrolünden sonra kaldırıldı).
- **Kontroller:** backend 1200 geçti / 7 seçilmedi (3 yeni test); frontend 136 geçti (`m1010.test.tsx` yeniden yazıldı: kümeler, hiçbir şeyin seçili gelmemesi, yalnız seçilenlerin reddi + onay, birleştirme sonrası yeniden yükleme, geri alma), `tsc -b`/`oxlint` temiz. Tarayıcı (gerçek veri, karar verilmedi): 85 öneri / 8 küme, 0 seçili; #244↔#250 ve #273↔#278 güncel benzerlik 1,00 (kayıtta 0,05 / yok), Apple #44↔#46 0,18.
- **Sınırlar:** benzerlik yalnız başlık sözcük örtüşmesi (Jaccard); farklı ifadeyle yazılmış aynı olay düşük görünebilir. Birleştirme hâlâ bu ekrandan geri alınamaz.

## M10.10 — Birleştirme önerileri için insan onayı (2026-12-02, backend + frontend, kurul: "devam edelim")

- **Sorun:** otomatik gruplamanın emin olamadığı çiftler `merge_suggestions`'ta birikiyordu (gerçek DB: 87, 85'i iki tarafı da canlı olay) ama yalnız ham `GET /api/grouping/suggestions` vardı; onaylama/reddetme yolu yoktu.
- **Backend:** `GET /api/grouping/review` (yalnız okur): bekleyen ve birleştirilebilir çiftler, iki olay + kaynakları, gerekçeler ve "birleşirse doğrulama" (aynı `verify` kuralı, yazmadan). `POST /api/grouping/suggestions/{id}/merge`: M7.3 `regroup.apply` ile aynı yol — yeni olayın kaynakları eski olaya taşınır, yeni olay `merged` olur, `event_merges` yönlendirmesi yazılır; hiçbir kayıt silinmez. `POST …/reject`: öneri `rejected` olur (silinmez; aynı çift gruplamada yeniden önerilmez; olay detayındaki "olası ilişkili kayıtlar"da gösterilmez). Karara bağlanmış öneriye ikinci karar 409; olay/belge değişmiş veya DEMO↔canlı çift 409.
- **Şema (ekleyici):** `merge_suggestions.status` (`pending` varsayılan) ve `decided_at`, `db.ensure_columns` ile açılışta eklenir (idempotent). Gerçek DB'de yedekten sonra eklendi: yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.10_20261202_134745.db`; 87 öneri `pending`, olay/kaynak sayısı değişmedi.
- **Arayüz:** üst menüde "Birleştirme önerileri" (`#/merges`). Her öneride korunacak (daha eski) ve taşınacak olay yan yana (dar ekranda alt alta), kaynaklar, kural gerekçesi, birleşirse kaynak sayısı ve doğrulama. "Birleştir…" ikinci onay ister ("Hiçbir kayıt silinmez ama bu ekrandan geri alınamaz"); "Ayrı tut (reddet)" tek tık. Açılışta hiçbir şey yazılmaz.
- **Kontroller:** backend 1197 geçti / 7 seçilmedi (7 yeni test); frontend 133 geçti (5 yeni), `tsc -b`/`oxlint` temiz. Tarayıcı: gerçek veride 85 öneri listelendi; 1280 ve 375 px görünüm, yatay taşma yok. Gerçek DB'de hiçbir öneri onaylanmadı/reddedilmedi (karar kullanıcının).
- **Sınırlar:** birleştirmeyi geri alma düğmesi yok (`event_merges.moved_source_ids` ile elle geri alınabilir). Önerilerin çoğu eski kurallardan ve düşük başlık benzerliğiyle (ör. #44 Apple TV ↔ #46 Apple Home Collection, 0.18) — büyük kısmı muhtemelen reddedilecek; toplu ret yok. 85 önerinin hepsi birleşse de "Tek kaynak" kalır (toplayıcı/şirket kaynakları bağımsız teyit sayılmaz).

## M10.9 — Olay tarihi ile yayın tarihi ayrımı (2026-12-02, backend + frontend, kurul: "devam et")

- **Sorun:** haber adaptörleri ayrı olay tarihi vermez; grup motoru o zaman yayın (ya da ilk görülme) zamanını `event_date`'e yazar. Arayüz bunu "Olay tarihi" diye gösteriyordu (CLAUDE.md: olay tarihi ile yayın tarihini ayır). Gerçek veride 351 canlı olayın 332'si yayın zamanına, 15'i ilk görülme zamanına dayanıyor; yalnız 4'ünde (SEC 8-K rapor tarihi) ayrı olay tarihi var.
- **Ne:** `presentation.event_date_basis` saklanan veriden türetir (şema değişmedi): olay tarihi bir kaynağın zamanına eşitse `publication` (o kaynak tahmini zamansa `first_seen`), değilse `event`; gösterge `period`. API `event_date_basis` alanı. Arayüz olay kayıtlarında `publication`/`first_seen` için "Olay tarihi: kaynakta yok" gösterir (ipucu: sıralama ve dönem filtresi yayın zamanını kullanır); yayın zamanı ayrı satırda kalır. Dönem başlığı: "(olay tarihi; kaynakta yoksa yayın zamanı, UTC…)".
- **Değişmeyen:** sıralama, dönem filtresi ve saklanan `event_date` (yayın zamanına düşmeye devam eder; yalnız sunum dürüstleşti). Belge ve göstergelerin etiketleri ("Belge tarihi", "Veri dönemi").
- **Kontroller:** backend 1190 geçti / 7 seçilmedi (6 yeni test); frontend 128 geçti (3 yeni), `tsc -b`/`oxlint` temiz. Tarayıcı: #327 "kaynakta yok" + "İlk yayın: 27 Kas 2026 16:01"; SEC 8-K #56 "Olay tarihi: 17 Kas 2026"; haftalık kartlar "kaynakta yok".
- **Sınır:** dayanak tarih eşitliğinden türetilir; bir kaynağın yayın zamanı tesadüfen gerçek olay tarihine eşitse `publication` görünür (yalnız SEC'te tarih-only 8-K ile tarih-only dosyalama aynı günse; o durumda da gösterilen değer yayın tarihidir).

## M10.8 — İş ortağı / ekosistem basın bültenleri (2026-12-02, backend, kurul: "devam et", Aşama B: "Evet, uygula")

- **Sorun:** Alpaca (ve diğer toplayıcılar) üzerinden gelen bazı kayıtlar başka şirketin basın bülteni; izlenen şirket yalnız platform/pazar yeri/rozet olarak geçiyor ("AnywhereNow Launches Tendfor 3.21 for Microsoft Teams", "TierPoint Earns Microsoft Azure Expert … Designation"). Bunlar izlenen şirket için olay değil.
- **Ne:** `classify.py` `ECOSYSTEM` kuralları (yalnız `news_aggregated`, M7.2/M7.4 yorum/derleme kurallarıyla aynı yerde): `ecosystem.platform` ("for/on/with <şirket> <platform>": Teams, Azure, Dynamics 365, Marketplace, Copilot, Omniverse, DGX, Jetson, CUDA…), `ecosystem.powered` ("<şirket>-powered", "powered by <şirket>"), `ecosystem.badge` (fiil + şirket + designation/certification…), `ecosystem.deploys` ("deploys <şirket> <platform>"). Yeni tür `partner_pr` → belge, konu "İş ortağı / ekosistem duyurusu".
- **Kapsam dışı:** başlık izlenen şirketle başlıyorsa (özne odur); gerçek ortaklık ("Collaboration with NVIDIA", platform adı yok); rakip haberi ("to Compete with Microsoft Office"); olay sözcüğü olan başlıklar (hack, breach, outage, vulnerability, lawsuit, probe, recall…). İlk kuru çalıştırmada "Hackers Breach US Air Force Cloud Platform Powered by …" (#67) yanlış yakalandı; olay sözcüğü istisnası bu yüzden eklendi.
- **Kuru çalıştırma (gerçek DB, yazılmadı):** 7 kayıt event → `partner_pr`/document: #315, #318, #319, #324, #333, #335 (Alpaca) ve #366 (Expensify, başka toplayıcı). Belgeler önem puanı almaz (33.5/35.0 → 0) ve haftalık olay listesine girmez.
- **Test yalıtımı düzeltmesi (M10.7'den kalan):** M10.7'de yerel `.env` varsayılanı `ollama` yapılınca 4 backend testi düştü (yerel `.env`'e bağımlıydılar; M10.7'de yalnız frontend testleri çalıştırılmıştı). `tests/conftest.py` artık testlerde varsayılan sağlayıcıyı `mock` sabitler.
- **Kontroller:** backend 1184 geçti / 7 seçilmedi (17 yeni test, `tests/ingestion/test_m108_partner_pr.py`).
- **Aşama B (UYGULANDI):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.8B_20261202_123944.db` (bütünlük ok) → `reclassify --apply`: 7 kayıt event → `partner_pr`/document, ikinci apply 0; #67 olay olarak kaldı. Olay 418 / kaynak 431 yedekle aynı (hiçbir kayıt silinmedi; M10.6'dan beri artış zamanlanmış toplamadan).

## M10.7 — Ollama varsayılan sağlayıcı (2026-12-02, yerel ayar + frontend, kurul: "devam edelim")

- **Ne:** yerel `backend/.env` içinde `ANALYSIS_PROVIDER=ollama` (dosya git'e girmez). `.env.example` yeni kurulumlar için `mock` kalır. Olay sayfası artık açılışta yerel modelin kayıtlı analizini gösterir; analiz yine yalnız kullanıcı isteğiyle üretilir.
- **Ollama kapalıysa / modeli görmüyorsa:** kayıtlı analiz okunmaya devam eder; yalnız "Yerel model: qwen3:8b (kullanılamıyor)" ve üretim düğmesi pasif. Mock (DEMO) seçilebilir. 2026-12-02 10:51'de Ollama uygulaması yeniden açıldı ve yine `C:\Users\Alf\.ollama\models` (boş) klasörüne bakıyor: kalıcı çözüm Ollama ayarlarında model konumunu `D:\OllamaModels` yapmak (kullanıcı ayarı).
- **Düzeltme:** yapay zekâ bandı "yalnızca başlık, yayıncı, tür ve tarih modele verildi" diyordu; M10.3'ten beri Alpaca kaynaklarında kısa özet de veriliyor. `excerpt_available` ise bant bunu söyler.
- **Kontroller:** frontend 125 geçti (2 yeni), `tsc -b`/`oxlint` temiz; tarayıcıda #327 açılışta yerel model analizi ve yeni bant metni görüldü.

## M10.6 — Uyum programı duyuruları kısıtlama sayılmaz (2026-12-02, backend, kurul: "devam edelim", Aşama B: "Evet, uygula")

- **Sorun:** "NVIDIA Announces Expanded National Security and Export Controls Compliance Programs" gibi şirketin kendi iç uyum adımı `content.export_control_phrase` kuralıyla `export_control` (olumsuz ton, kırmızı) sınıflanıyordu. M10.2 ölçümünde model de bu duyuruyu "risk azalır → Yükseliş" olarak okudu.
- **Ne:** `classify.py` iki ihracat kontrolü kuralına `none_of=compliance program(s)/programme(s)` eklendi. Bu başlıklar başka kurala uymadığı için sınıflandırılmamış (tonsuz) kalır. "compliance efforts" gibi başka ifadeler istisna değildir.
- **Kuru çalıştırma (gerçek DB, yazılmadı):** değişiklikten önce 0 kayıt, sonra 3 kayıt: #244, #250, #320 `export_control` → sınıflandırılmamış; önem puanı 43.0 → 33.5 (düzenleyici etki faktörü türe bağlı; Orta → Düşük).
- **Kontroller:** backend 1167 geçti / 7 seçilmedi (6 yeni test, `tests/ingestion/test_m106_compliance.py`).
- **Aşama B (UYGULANDI):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.6B_20261202_110324.db` (bütünlük ok) → `reclassify --apply`: 3 kayıt güncellendi, ikinci apply 0. Olay 406 / kaynak 419 yedekle aynı; doğrulama durumları değişmedi. Bu olayların kayıtlı analizleri (girdi türü değiştiği için) "güncel değil" görünür; yeniden üretim kullanıcı isteğiyle.

## M10.5 — Önem eşiği uyumu (2026-12-02, backend + frontend, kurul: "Önem eşiği uyumu")

- **Sorun:** aynı sayfada iki eşik vardı: renk ölçeği (M8.6, `labels.ts`, yuvarlanmış puan) Yüksek ≥55 / Orta 40–54; filtre (backend `routers/events.py` `LEVELS`) Yüksek ≥70 / Orta 40–70. Gerçek veride en yüksek puan 64 olduğu için "Yüksek (≥70)" filtresi her zaman boş dönüyordu (M8.6'dan beri açık karar).
- **Ne:** tek ölçüt renk ölçeği. Backend `IMPORTANCE_MEDIUM_MIN=40`, `IMPORTANCE_HIGH_MIN=55` (yuvarlanmış puan; ham puan sınırları 39.5 ve 54.5, JS `Math.round` yarımı yukarı yuvarlar). Filtre etiketleri "Yüksek (≥55)", "Orta (40–54)", "Düşük (<40)". Bir test `labels.ts` ile backend sabitlerini eşler.
- **Gerçek veri (canlı, kind=event):** ≥54.5: 2 olay, 39.5–54.5: 24, <39.5: 305. Sınırdaki (39.5–40 / 54.5–55) 1 olay artık rengiyle aynı seviyede filtrelenir.
- **Kontroller:** backend 1161 geçti / 7 seçilmedi (2 yeni test, 1 güncellendi); frontend 123 geçti, `tsc -b`/`oxlint` temiz.
- **Sınır:** önem puanı formülü değişmedi; "Yüksek" hâlâ az sayıda olayı kapsıyor.

## M10.4 — Tahmin kalite denetimi (2026-12-02, backend, kurul: "Evet, denetimi ekle")

- **Ne:** `app/analysis/predcheck.py`, gerçek model tahmininin GEREKÇESİNE (karşı argüman hariç) üç kelime-kalıbı denetimi uygular; yakalanan tahmin gösterilmez, nedeni bilinmeyenlere "Kalite denetimi: …" diye yazılır (`code: quality`). Mock/DEMO şablonu denetlenmez.
  1. **Yönle çelişki:** "Düşüş" gerekçesinde "risk azalır / değer kazanır", "Yükseliş" gerekçesinde "risk artar / baskı altında / hisse düşer". "Rakiplerin geliri artar" gibi başka şirkete ait ifadeler yön işareti sayılmaz.
  2. **İngilizce ülke/bölge adı** (Türkçe karşılığı olan; ör. "Southeast Asian", "China"). Şirket adları önce çıkarılır ("Korean Air" yer adı sayılmaz).
  3. **Kalıp mekanizma listesi:** "Gelir, talep ve rekabet …" (virgül + 've'). Tek neden-sonuç zinciri ("rekabet artınca gelir ve talep düşer") liste sayılmaz; ilk sürüm 3 farklı sözcüğü saydığı için zincirleri de yakalıyordu, ölçümden sonra daraltıldı.
- **İstem `ollama-12`:** yer adları Türkçe yazılır (Güneydoğu Asya, Brezilya, İsrail…); "hisse değer kazanır" yalnız up, "baskı altında kalır" yalnız down; ters yöndeki sonuç karşı argümana. Korumaya `güneydoğu`/`asya` karşılıkları eklendi.
- **Ölçüm (DB'ye yazılmadı; ham çıktılar Alpaca metni içerdiği için `docs/eval/m104/` git dışında):** `ollama-12` ile korumadan geçen tahmin genel 10 olayda 5/10, 11 Alpaca olayında 7/11. Yeni denetimin elediği 4 tahminin hepsi gerçekten kusurlu (1 çelişki #214, 3 kalıp liste #30/#244/#316). Önceki ölçümlerden (8/10, 10/11) düşüşün kalanı model çıktısının sürümler arasında değişmesi ve var olan korumalardır ("Kongresi", "Bankacılık Komisyonu", kaynakta olmayan kavram). Aynı çıktıyı yeniden denetlemek için `backend/scripts/reground_predictions.py` (model çağırmaz, DB'ye yazmaz).
- **Kontroller:** backend 1159 geçti / 7 seçilmedi (17 yeni test, `tests/test_m104_predcheck.py`).
- **Kurul kararı (2026-12-02, "Gizle, commit'le"):** kusurlu tahmin uyarıyla gösterilmez, gizlenir. **Sınırlar:** denetim kelime kalıbıdır, anlam çıkarmaz; daha fazla olayda "tahmin üretilemedi" görülür. Gerekçe bazen tek cümle ve sonuçsuz kalabiliyor (#327: yön cümlesi yok) — denetlenmiyor.

## M10.3 — Yayıncı özeti model girdisinde (2026-12-02, backend + frontend, kurul: "Evet, özeti ekle")

- **Ne:** İzin kaydında `local_excerpt_key` tanımlı kaynakların (yalnız `alpaca` → ham kayıttaki `summary_excerpt`, ≤280 karakter) özeti `SourceRef.excerpt` olarak YEREL modele verilir (ana analiz + tahmin çağrısı, `summary_excerpt` etiketiyle). Harici sağlayıcıya özet hiç okunmaz. Özet korumaların metnine (sayı/ad/kavram/alıntı dayanağı) o kaynağın metni olarak girer. Önbellek anahtarına yalnız özet varsa eklenir (özetsiz olayların anahtarı değişmedi). `AnalysisMeta.excerpt_available` yeni.
- **İstem `ollama-11`:** sistem metinleri "başlık ve en çok kısa özet" diye güncellendi; tahmin mesajına zaman kuralı (geniş/geçmiş zaman, en çok 2 cümle).
- **Arayüz:** analiz kaynak listesinde "Yayıncı özeti (kısaltılmış, modele verildi): …"; "Haber gövdesi yok" bandı özet varsa özeti anar.
- **Önceden var olan hata düzeltildi:** `'İ'.casefold()` birleşik nokta (U+0307) üretiyordu; "İsrail/İtalya/İspanya/İsveç/İngiltere" çevirileri korumada hiç eşleşmiyordu (`guards._fold_tr`).
- **Ölçüm (11 Alpaca olayı, DB'ye yazılmadı, `ollama-11`):** özetsiz → korumadan geçen 5/11, çekinceli gerekçe 2/11; özetli v1 → 8/11, 7/11; özetli v2 (zaman kuralı + İ düzeltmesi) → **10/11, 3/11**. Gerekçeler somutlaştı (#327 bölge ve lisans şartı, #331 yönetim endişesi). Ham çıktılar `docs/eval/m103/alpaca_*` YEREL tutulur, git'e girmez (`.gitignore`; Alpaca MSA §20(d) silme yükümlülüğü).
- **Kontroller:** backend 1142 geçti / 7 seçilmedi (15 yeni test, `tests/test_m103_excerpt.py`); frontend 123 geçti (2 yeni, `m103.test.tsx`), `tsc -b` ve `oxlint` temiz.
- **Sınırlar:** yalnız Alpaca kaynaklarında özet var (22 kaynak). Gerekçede hâlâ mekanizma listesi ("gelir, talep ve maliyet"), İngilizce sızıntı ("Southeast Asian") ve çelişki görülebiliyor (#336: "hukuki risk azalır, hisse baskı altında kalır"). "Senate Banking Committee" Türkçeye çevrilince eleniyor. 4 cümlelik gerekçe şema gereği sessizce atlanıyor (#325, v1). Gerçek sayfada özetli analiz görülmedi (DB'ye yazmak gerekir); arayüz testlerle doğrulandı. Not: M10.2 ölçüm dosyaları (`docs/eval/m102/`, commit `5f0562e`) #327'nin Alpaca başlığını ve model çıktısını içeriyor.
- **Sonraki adım:** kurul isterse özetli yeniden üretim (DB'ye yazma) veya kalan dil sorunları için hafif bir tahmin denetimi (çelişki/liste).

## M10.2 — Tahmin kalitesi (2026-12-01, backend, kurul: "tahmin kalitesini arttıralım")

- **Ölçüm aracı:** `backend/scripts/eval_prediction.py` — 10 olayda Ollama'yı çağırır, VERİTABANINA YAZMAZ (rollback). Ölçütler: tahmin üretildi mi, korumadan geçti mi, gerekçede çekince, dil sorunu, kural tabanlı tür tonuyla uyum (yalnız işaret). Sonuçlar `docs/eval/m102/`.
- **Bulgu:** aynı çağrıda "yorumlarda her cümlede çekince" ve "tahminde çekince yok" talimatlarını 8B model ayıramıyor; prompt içi örnek ise birebir kopyalanıyor.
- **Ne değişti (`ollama-10`):**
  - Tahmin **ayrı bir model çağrısında** üretilir (`prompts.PREDICTION_SYSTEM`, `prediction_schema`); ana analiz çağrısı tahmin istemez. Tahmin adımı başarısız olursa analiz korunur, tahmin bölümüne neden yazılır (yeniden deneme yok).
  - Tahmin istemi: tek yön sorusu (gelir/talep/maliyet/hukuki risk/rekabet daha iyi mi kötü mü), risk azaltan adım = olumlu, 2 kesin cümle ve tek mekanizma, olaya göre ufuk kuralı, somut karşı argüman, yeni sayı hesaplama yasağı.
  - Girdiye `event_type` eklendi (kural tabanlı etiket; yalnız bağlam).
  - Korumalar: ek almış ülke adları (ör. "Çinli" ← "Chinese") yalnız İngilizcesi girdide varsa kabul edilir; "senato" ← "senate"; yeni dil kalıpları "olası olarak", "kompensasyon". Başka koruma gevşetilmedi.
- **Ölçüm (aynı 10 olay, DB'ye yazılmadı):**

  | | ollama-9 | ollama-10 (aynı çağrı) | ollama-10 ayrı çağrı | + ufuk/tek mekanizma (son) |
  |---|---|---|---|---|
  | Tahmin üretildi | 10/10 | 9/10 (1 model hatası) | 10/10 | 10/10 |
  | Korumadan geçti | 7/10 | 4/10 | 7/10 | **8/10** |
  | Çekinceli gerekçe | 10/10 | 7/9 | 1/10 | 2/10 |
  | Ufuk çeşitliliği | hep 1 ay | hep 1 ay | hep 3 ay | 1 hafta / 1 ay |

  #244 (uyum programı) artık "risk azalır → Yükseliş"; kural tabanlı tür tonu (export_control = olumsuz) ile ayrışması doğru.
- **Kontroller:** backend 1127 geçti / 7 seçilmedi (10 yeni test; 5 dosyada sözleşme güncellemesi: iki çağrı, ana şemada tahmin yok, sürüm karşılaştırması sayısal).
- **Sınırlar:** 8B model + yalnız başlık: mekanizma bazen liste hâlinde ("gelir, talep ve rekabet"), #49'da gerekçe anlamsız (karşı argüman doğru teşhis ediyor), #8'de içeriksiz. "Kongresi" çevirisi korumaya takılıyor: `app/analysis` kodunda "congress" sözcüğü bilinçli olarak yasak (`test_congress_m55`), bu yüzden eşleme eklenmedi. Model yanlış yazımları (ör. "Malazya") elenir. Analiz süresi ~+12 sn (ikinci çağrı). Tek koşu, tek değerlendirici (ben); insan etiketi yok. DB'deki #327 Ollama analizi eski sürümle; yeniden üretim kullanıcı isteğiyle.
- **Sonraki adım:** kurul isterse daha büyük bir model ya da haber metni/özet girdisi (Alpaca özeti ≤280 karakter yerelde kullanılabilir) — yön ve mekanizma kalitesinin asıl sınırı girdinin yalnız başlık olması.

## M10.1 — Ollama tahmini zorunlu (2026-12-01, backend, kurul: "Evet, düzelt")

- **Neden:** Olay #327'de canlı Ollama (qwen3:8b) denemesi (yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.0b_20261201_171423.db`, 1 analiz yazıldı) tahmin bölümünü boş getirdi. Ham çıktıda model `prediction.items` için `[]` döndürmüştü; korumalar bir şey elemedi. Sebep `ollama-8` kural 18'in "0–2 öğe; destek yoksa boş liste" izniydi.
- **Ne:** `prompts.py` `ollama-9`: her zaman 1–2 öğe; zayıf/çelişen kaynakta da tek yön, zayıflık `strongest_counter`'a; gerekçe/karşı argümanda yalnız girdide geçen şirket/ülke/pazar adları. JSON şemasında `prediction.items` `minItems: 1`. Korumalar değişmedi (uydurma ad içeren tahmin yine kaydedilmez).
- **Doğrulama (DB'ye yazmadan, #327):** ilk deneme tahmin üretti ama karşı argümanda kaynakta olmayan "Çin" vardı → koruma eledi. Ad kuralı eklendikten sonra: NVIDIA Corp. ↓ Düşüş, 1 ay, [S1] korumalardan geçti.
- **Kontroller:** backend 1117 geçti / 7 seçilmedi (1 yeni test).
- **Sınırlar:** tek olay, tek koşu; kalite ölçülmedi. Gerekçe hâlâ çekinceli ve dili zayıf ("olası olarak etkileyebilir", "kompensasyon"); "ABD pazarındaki gelirler" mantıkça zayıf. Model yalnız başlık görüyor. DB'deki #327 Ollama analizi `ollama-8` ile üretildi (tahminsiz) ve artık güncel değil; yeniden üretim kullanıcı isteğiyle. Ollama uygulaması model klasörünü `C:\Users\Alf\.ollama\models` olarak ayarlı; sunucu bu oturumda `OLLAMA_MODELS=D:\OllamaModels` ile elle başlatıldı.
- **Sonraki adım:** kurul karar verirse birkaç olayda tahmin kalitesi ölçümü (gerekçe dili, yön mantığı).

## M10.0b — Analiz panelinde "Tahmin" bölümü (HABA-74, 2026-12-01, frontend)

- **Ne:** `AnalysisPanel.tsx` Yorum sicilinde "4. Tahmin · yapay zekâ yorumu" bölümü: her öğe için büyük yön rozeti (↑ Yükseliş yeşil / ↓ Düşüş kırmızı, metin + ok), varlık, ufuk, gerekçe + [S#], "En güçlü karşı argüman", şablon öğede "Genel şablon" rozeti. Tahmin yoksa backend'in `unknown` metni; `prediction` null/eksik (eski önbellek) ise açıklayıcı not. Sonraki başlıklar 5–8 olarak yeniden numaralandı. Etiket metinleri eski→yeni: `docs/review/M10.0_notes.md` "Frontend".
- **Kontroller:** vitest 121 geçti (17 dosya; taban 116; 5 yeni test `src/m100.test.tsx`, 1 eski metin beklentisi `m33.test.tsx`'te güncellendi; önceden var olan hata yok), `tsc -b` ve `oxlint` çıkış 0. Ekran görüntüleri `docs/review/m100_event_{1280,390}_{light,dark}.png` (Vite + headless Edge; `/api` kurgusal DEMO fixture'dan, backend/DB kullanılmadı).
- **Sınırlar:** gerçek backend yanıtıyla tarayıcıda görüntülenmedi (yalnız fixture + vitest); bilinmeyen `direction` değeri rozetsiz kalır (backend yalnız up/down üretir); Kongre, haftalık kartlar, önem notu ve lejant değişmedi.
- **Sonraki adım:** kurul incelemesi; ardından Ollama ile gerçek tahmin kalitesinin ölçülmesi (ayrı görev).

## M10.0a — Analiz şemasına kesin yön tahmini (HABA-73, 2026-12-01, backend)

- **Ne:** `AnalysisContent.prediction` (yorumlardan ayrı katman; `up`/`down`, ufuk, gerekçe, ≥1 S# atfı, en güçlü karşı argüman; olasılık yok). `SCHEMA_VERSION` 4, `ollama-8`, `mock-2`; çekince denetimleri yalnız tahminde gevşer, uydurma/atıf korumaları aynen. Feragat ve "kesin etki tahmini yapılmaz" metinleri değişti. Ayrıntı: `docs/AI_PROVIDERS.md` §4, `docs/review/M10.0_notes.md`.
- **Kontroller:** backend 1116 geçti / 7 seçilmedi (taban 1079, önceden var olan hata yok; 37 yeni test `tests/test_m100_prediction.py`; 4 dosyada 6 eski test sürüm/şema/metin sözleşmesi için güncellendi). DB: yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M10.0a_20261201_155433.db`, 1 mock (DEMO) analiz (olay 327, `export_control` → NVIDIA Corp. `down`). Ollama canlı üretim yapılmadı.
- **Sınırlar:** Ollama'nın şemaya uymayan tahmin öğesi sessizce atlanır; çelişen kaynakta tahmin yalnızca istemle engellenir; sembol (ör. NVDA) kaynakta/üst veride yoksa tahmin kaydedilmez; mock yön yalnız olay türünden türetilir (DEMO).
- **Sonraki adım:** M10.0b frontend — `content.prediction` gösterimi (null = eski analiz).

## M9.1 — Alpaca Market Data News adaptörü (HABA-71, 2026-12-01, backend)

- **Ne:** `backend/app/ingestion/alpaca_news.py` (sağlayıcı `alpaca`, varsayılan KAPALI); ayarlar `config.py` + `.env.example`; `schedule.py` 60 dk / 24 sa; `permissions.py` yerel izinli, harici AI `prohibited` (MSA §9(i)); `congress_match` güçlü sağlayıcı ve `reclassify` başlık sınıflandırma listelerine eklendi. Kayıtlar `news_aggregated` (bağımsız teyit sayılmaz); `publisher` = Alpaca `source`, `author` yalnız ham kayıtta; `content`/`images` saklanmaz; `summary` ≤ 280 karakter yalnız ham kayıtta.
- **Kontroller:** backend 1079 geçti / 7 seçilmedi (27 yeni test `tests/ingestion/test_alpaca_news.py`; 2 kayıt testi yeni kaynağa göre güncellendi). Canlı: yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M9.1_alpaca_20261201-133948.db`, 1 istek HTTP 200, 50 kayıt → 22 yeni olay, 0 bağlanan, 0 commentary/roundup, 28 atlandı. `scripts\collect-due.cmd` exit 0 (alpaca `disabled`). DB/log'da anahtar yok.
- **Sınırlar:** canlı 50 kaydın tümü `fiscal.ai` (Benzinga yok, `author` boş); en yeni haber istekten ~13 saat önce (gecikme mi, haber yokluğu mu doğrulanmadı). Başlık eşleşmesi üçüncü şirket bültenlerini (ör. "… for Microsoft Teams") şirkete bağlayabiliyor.
- **Sonraki adım:** kurul kararı — zamanlanmış toplamayı açmak (`ALPACA_NEWS_ENABLED=true`) ve `fiscal.ai`-ağırlıklı akışın değerini değerlendirmek.

## M8.7 — Görsel ince ayar: oval küçük öğeler, özet/başlık karışımı, Yüksek = açık mavi (HABA-69, 2026-12-01, yalnız `frontend/src/index.css`)

- Rozetler, etiketler, düğmeler hap (`--radius-pill: 999px`), puan kutusu daire; yönetici özeti çizgisiz, kenarlara sönen radyal ton; başlığın kendi zemini/çizgisi kaldırıldı, tonu sayfa arka planına katıldı; Önem Yüksek macenta → açık gök mavisi (kart üst kenarı açık modda ≥3:1 için koyulaştırılmış aynı ton). Kartlar değişmedi.
- **Kontroller:** vitest 116/116, `tsc -b`/`oxlint` temiz, sloplint 1/3/5/2 (M8.6 ile aynı). Yüksek metin/zemin 10.64 / 11.05, kenar ≥3.13 / 9.68. Notlar/görüntüler: `docs/review/M8.7_notes.md`, `docs/review/m87_*`.
- **Sonraki adım:** kurul görsel onayı; eşik uyumsuzluğu (görsel ≥55, filtre ≥70) ürün kararı bekliyor.

## M8.6 — Renklendirme: olay türü tonu, önem ölçeği, degradeler (HABA-67, 2026-12-01, yalnız frontend)
- **Ne:** `labels.ts`'te tek eşleme tablosu (`eventTone`): 8 tür "Olumsuz gelişme türü" (kırmızı), 6 tür "Olumlu gelişme türü" (yeşil), diğerleri renksiz; yalnız `kind=event`. Kartta ve olay detayında metinli rozet + kartta ince sol şerit/hafif degrade. Önem ölçeği `importanceLevel` (yuvarlanmış puan; Düşük < 40, Orta 40–54, Yüksek ≥ 55; sabitler `IMPORTANCE_MEDIUM_MIN/HIGH_MIN`): koyu arduvaz → kehribar → parlak macenta, yanında "Önem: …" metni; kart, öne çıkan olaylar ve detay başlığı aynı bileşen (`ImportanceScore`). Sayfa/üst bant/yönetici özeti/kart/uyarı ve AI bantlarında sakin degradeler (`--grad-*`, açık+koyu). Yönetici özeti altında renk lejantı. Kongre alım/satım ve analiz senaryoları renksiz kaldı.
- **Kontroller:** vitest 116 geçti (111 + 5 yeni; 2 testte seçici/erişilebilir ad beklentisi güncellendi), `tsc -b`/`oxlint` temiz, sloplint 1 FAIL (önceden var olan uyum etiketi) + 2 yeni WARN 3 (kurul kararı ton şeritleri). Tüm yeni metin/zemin çiftleri ≥ 4.5:1. Notlar/görüntüler: `docs/review/M8.6_notes.md`, `docs/review/m86_*`.
- **Sınır:** görsel "Yüksek" eşiği (≥ 55) filtredeki "Yüksek (≥70)" ile aynı değil (filtre backend tanımı); canlı verinin çoğu (133/156) türsüz olduğu için renksiz. Kurul/CEO kararına sunuldu.

## M9.0a — Bağımsız editoryal haber kaynağı araştırması, ücretli dahil (HABA-65, 2026-12-01, yalnız belge)
- **Yapılan:** 12 aday (Alpaca, Benzinga, Tiingo, Massive/Polygon, FMP, EODHD, NewsAPI.ai, AP, Reuters, NYT, Dow Jones/Factiva, MT Newswires) yalnızca herkese açık sayfalardan incelendi → `docs/DATA_SOURCES.md` "M9.0". Hesap, anahtar, API çağrısı, kod değişikliği yok.
- **Sonuç:** ayda 0–50 USD bandında özgün muhabirlik yapan bağımsız kaynak **doğrulanamadı**; bu banttakiler toplayıcı (`news_aggregated`, bağımsız teyit sayılmaz). Öneri: 1) Tiingo Power $30 (koşullu), 2) Alpaca Basic $0 (şart PDF'leri okunamadı → kurul okumalı). NewsAPI.ai $90 bütçe üstü alternatif.
- **Okunamayan:** FMP (403), Benzinga ana site (403), Alpaca şart PDF'leri, AP/Reuters/NYT/Dow Jones sayfaları (araç erişemedi).
- **Kurul kararı (HABA-64, 2026-12-01, kurulun sözleri: 'Alpaca (ücretsiz)'):** Alpaca Market Data News, Basic ($0). Koşul: kurul iki şart PDF'ini okuyup saklama, kişisel kullanım, harici AI ve Benzinga koşullarını onaylar; hesabı kurul açar; anahtarlar yalnız `backend/.env`.
- **Sonraki adım:** kurulun bu adımları tamamlayıp ayrıca söylemesi; o zamana kadar adaptör görevi AÇILMAZ. Bilinen sınır: Alpaca/Benzinga kayıtları `news_aggregated` kalır (bağımsız teyit sayılmaz).

## M8.5 — Son temizlik: biçim, durumlar, dokunma alanları (HABA-63, 2026-11-30, yalnız frontend)

- **Ne:** meta satırlarında ` · ` yerine ayrı öğeler (`MetaItems`, CSS gap); nav iki ayrı bağlantı + `aria-current`; dönem düğmelerinde glif yok; "⚠" → "Uyarı:"; "ÇELİŞİYOR" → "Çelişiyor"; ortak `Loading` (`role="status"`), olay hatası `role="alert"`; olay detayında tek dönüş bağlantısı "Haftalık rapora dön" (sayfa sonunda); kontroller ≥ 36 px (390 px/dokunmatikte 44 px), birincil eylem dolu, `:disabled`, `caret-color`, seçili sağlayıcı ayırt edilir; kalan uyarılar `banner-warn`; ilişkili kayıt gerekçeleri katlı ("Gerekçe", yeni metin). Uyum etiketlerinin metni değişmedi.
- **Kontroller:** vitest 111 geçti (107 + 4 yeni; 4 testte metin/seçici beklentisi güncellendi), `tsc -b`/`oxlint` temiz, sloplint tüm `src/` 4 → 1 FAIL (metni değişmez uyum etiketi). 1280/390 × açık/koyu: yatay taşma yok, en küçük kontrol 36/44 px. Notlar/görüntüler: `docs/review/M8.5_notes.md`, `docs/review/m85_*`.
- **Sınır:** "Gerekçe" yeni metin (kurul onayı); güncellik uyarısı "Uyarı: Bayat veri: …" iki iki nokta; satır içi bağlantılar 44 px kapsamı dışında; ekran okuyucu denemesi yok.

## M8.4 — Kongre İşlemleri ekranı düzeni (HABA-61, 2026-11-30, yalnız görünüm)

- **Ne:** Kongre sayfasında tablo bölümü `--container-wide` (1120 px), düzyazı 860 px; üye sütunu yapışkan; grup başlığı "Tarihler (gecikme 45 güne kadar olabilir)" (yeni metin, kurul kabulü) + işlem/bildirim tarihi arasında `--rule-bar` çizgi; işlem türü nötr (CSS yorumu); boş durumlar `.empty` + `role="status"`; elle kontrol satırları `dl` (yeni etiket "Durum"), "Resmî PDF" ayrı satırda. Olay detayı paneli aynı tabloyu kullanıyor, 860 px'te kendi kabında kayıyor.
- **Ölçüm (1280 px, 50 satır):** 43 satır 3, 7 satır 4 metin satırı (önce 5–9); yatay kaydırma yok.
- **Kontroller:** vitest 107 geçti (104 + 3 yeni, eski beklenti değişmedi), `tsc -b`/`oxlint` temiz, sloplint 0 FAIL. Notlar/görüntüler: `docs/review/M8.4_notes.md`, `docs/review/m84_*`.
- **Sınır:** görüntüler son küçük CSS düzeltmesinden (grup başlığı alt çizgisi) önce alındı, sunucular sonra kapalıydı; 7/50 satır 4 satıra kırılıyor; olay panelindeki bant hâlâ düz `.banner`.

## M8.3 — Haftalık rapor düzeni, filtreler açık (HABA-59, 2026-11-30, yalnız görünüm)

- **Ne:** sıra DEMO bandı → dönem çubuğu → filtreler (her genişlikte açık, kurul kararı) → yönetici özeti → olaylar. Kart başlığı: puan kutusu (`role="img"`, ad "Önem puanı N/100, fiyat tahmini değil") + başlık + doğrulama rozeti; diğer rozetler ikinci satırda. Meta iki sütunlu `dl` (mono tarih), öne çıkanlarda sağa hizalı puan, kategori/doğrulama sayıları küçük tablolar. Görünür değişiklik: "N kaynak" → "Kaynak sayısı: N"; `data-testid`/rota aynı.
- **Kontroller:** vitest 104 geçti (102 + 2 yeni; `m70`/`m26` beklentileri güncellendi), `tsc -b` ve `oxlint` temiz; sloplint `index.css` 0 FAIL / 2 WARN. Notlar ve görüntüler: `docs/review/M8.3_notes.md`, `docs/review/m83_*`.
- **Sınır:** yeniden yüklemede dönem çubuğu kısa süre kaybolup filtreler kayıyor; orta nokta/ok temizliği M8.5'te.

## M8.2 — Bant türleri + olgu/iddia/Yorum sicilleri (HABA-57, 2026-11-30, yalnız görünüm)

- **Ne:** `.banner` → `banner-demo` (DEMO, en ağır), `banner-warn` (Kongre uyarısı, gövde yok, güncel değil), `banner-ai` (gerçek YZ çıktısı). Analiz bantları "Bu analiz hakkında" grubunda sabit sırada (DEMO → YZ → gövde yok → güncel değil). Olgu düz sayfa, iddia kesik çerçeve, Yorum `--color-interp-bg` + 3 px sol kenar; "Yorum" etiketi `--text-xs` kalın (`.tag-interp`). `.notice`/`.exec` yan şeritleri kaldırıldı. Metin, rota, mevcut `data-testid` değişmedi.
- **Kontroller:** vitest 102 geçti (98 + 4 yeni: bant sınıfları, sıra, sicil kapları; Kongre testine sınıf kontrolü; CEO incelemesinde bulunan zamanlamaya bağlı `m76` hash kontrolü `waitFor` ile sarıldı, tam paket 3 kez üst üste geçti), `tsc -b` ve `oxlint` temiz; sloplint `index.css` 0 FAIL / 2 WARN (gerekçeli). Kontrast (açık/koyu) ve görüntüler: `docs/review/M8.2_notes.md`, `docs/review/m82_*`.
- **Sınır:** uzun Yorum etiketi 390 px'te kırılıyor (M8.5); `RevisionHistory` `.warn` ve SourcesPanel uyarısı henüz `banner-warn`'a taşınmadı.

## M8.1 — Almanac token'ları + Floor tabanı (HABA-56, 2026-11-30, yalnız görünüm)

- **Ne:** `index.css` §3 token'larına taşındı (koyu mod yalnız `prefers-color-scheme`), `:focus-visible`, `overflow-x: clip`, `tabular-nums`, reduced-motion yedeği; `.muted` opaklık yerine renk. `TradeTable` `role="region"` kaydırma kabına alındı (olay detayı dahil). `.hallmark/` `.gitignore`'da. Metin, `data-testid`, rota değişmedi; alım/satım ve puan renksiz.
- **Kontroller:** vitest 98 geçti (97 + 1 yeni kap testi), `tsc -b` ve `oxlint` temiz; sloplint 0 FAIL / 3 WARN (gerekçeli). Ölçülen kontrastların hepsi AA üstünde (açık ve koyu): `docs/review/M8.1_notes.md`.
- **390 px:** gerçek 390 px görünüm alanında üç ekranda `scrollWidth` = 390; Kongre uyarı bandı tamamen okunuyor. Görüntüler: `docs/review/m81_*_{1280,390}_{light,dark}.png`.
- **Sınır:** 1280 px'te Kongre tablosu hâlâ 860 px kapsayıcıda sıkışık (M8.4). Bant türleri (M8.2), filtre katlama (M8.3), orta nokta/ok (M8.5) yapılmadı.

## M8.0 — Arayüz tasarım denetimi ve öneri (2026-11-30, yalnız belge)

- **Ne:** Hallmark tabanlı denetim + öneri: `docs/review/M8.0_design_proposal.md`, ekran görüntüleri `docs/review/m80_*_{1280,390}.png` (yalnız koyu mod). Kod değişikliği yok (`frontend/src` temiz), yeni bağımlılık yok.
- **Öne çıkan bulgular:** 390 px'te sayfa taşıyor ve Kongre uyarı bandının sağ yarısı kesiliyor; renk token'ı ve `:focus-visible` yok; `single_source` rozeti kontrastı 3.08:1; "Yorum" etiketi çok küçük; DEMO bandı diğer uyarılarla aynı görünüyor. Statik sloplint: 40 FAIL / 5 REFLEX / 5 WARN.
- **Öneri:** tema A Almanac (macenta tek vurgu, al/sat rengi yok); ilk dilim M8.1 = token'lar + Floor tabanı + 390 px taşma + Kongre tablo kaydırma kabı (yalnız görünüm).
- **Açık:** kurul kararı bekleniyor (tema, ilk dilim, koyu mod düğmesi, filtre katlama). OKLCH taslağının kontrastı henüz ölçülmedi (M8.1'de ölçülecek).

## House PTR toplama açıldı (2026-11-30, kullanıcı onayı "Yes, enable both")

- **Ayar:** `backend/.env` (Git dışı) içine `HOUSE_FD_ENABLED=true`, `HOUSE_FD_PDF_ENABLED=true`, `HOUSE_FD_PDF_MAX_PER_RUN=10` eklendi. Kod değişmedi.
- **İlk çalıştırma** (`python -m app.ingestion --providers house_fd_index,house_fd_pdf`, exit 0): indeks `2026FD.zip` 483 PTR, yeni 0 (House indeksi en son 26 Kas 2026 14:00 GMT'de güncellenmiş); PDF 10 indirildi, 10 `parsed`, başarısız 0. `congress_trades` 194 → 232. Bildirim durumu: 14 `parsed`, 1 `needs_manual_review` (taranmış), 468 `not_parsed`.
- **Zamanlanmış görev:** `scripts\collect-due.cmd` exit 0 (House kaynaklarının zamanı henüz gelmemişti). Bundan sonra indeks günde en çok 1 istek, PDF 6 saatte bir en çok 10 (en yeni bildirim önce, istekler arası ≥2 sn); birikim yaklaşık 12 günde erir.
- **Arayüz:** Kongre İşlemleri ekranı 232 kaydı gösteriyor; gecikme/portföy/yatırım sinyali uyarıları yerinde.
- **Sınır:** taranmış PDF'ler okunmaz (OCR yok), "elle kontrol gerekli" kalır. Senate hâlâ kapalı (e-posta yanıtı bekleniyor).

## M7.6 — Birleştirilmiş olay notu (arayüz, 2026-11-30)

- **Ne:** M7.3 ile birleştirilen eski bir olay bağlantısı (ör. `#/event/186`) açılınca, API'nin `redirected_from` alanına göre olay detayının üstünde not gösterilir: açılan kaydın hangi olayla birleştirildiği, kaynak makalelerin taşındığı ve silinmediği, aynı başlıklı yayınların bağımsız doğrulama sayılmadığı. Adres çubuğu `history.replaceState` ile hedef olaya (`#/event/183`) çevrilir; sayfa yeniden yüklenmez.
- **Dosyalar:** `frontend/src/EventDetail.tsx`, `types.ts` (`redirected_from`), `index.css` (`.notice`), test `frontend/src/m76.test.tsx`. Backend değişmedi.
- **Kontroller:** frontend vitest 97 geçti (14 dosya), `tsc -b` ve `oxlint` temiz. Tarayıcıda gerçek DB ile denendi: `#/event/186` → not görünür, adres `#/event/183`; doğrudan `#/event/183` açılınca not yok.
- **Sınır:** not yalnız eski bağlantıdan gelindiğinde görünür; hedef olayın kendisinde "şu kayıtlar birleştirildi" listesi yok (API bunu döndürmüyor).

## M7.5 Aşama B — `buy` düzeltmesi + yorum yazıları yeniden sınıflandırıldı (HABA-53, 2026-11-30, kurul onaylı)

- **Düzeltme:** `stock_question` ikinci sinyali yalnız `stock/stocks/shares/investors` (`buy` çıkarıldı; "Will Acme buy Widgetco?" gerçek satın alma sorusu). Negatif test eklendi. Backend 1052 geçti / 7 seçilmedi (kök `.venv`).
- **Kuru çalıştırma:** birebir aynı 8 kayıt (#60, #68, #129, #162, #163, #192, #196, #207).
- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M7.5B_20261130.db`.
- **Apply:** 8 event→commentary/document; ikinci apply 0. Yedekle tablo tablo karşılaştırma: yalnız bu 8 olayda sınıf/tür/not/puan alanları değişti; kaynak, doğrulama, tarih, sembol, gruplama, AI önbelleği ve Kongre tabloları aynı.
- **Varsayılan rapor:** ilk 5 değişmedi (#214, #154, #225, #220, #199); 105 → 97 olay. `collect-due` exit 0, yeni kayıt 0 (hiçbir kaynağın zamanı gelmemişti).
- **Kalan sınır:** "Will Acme buy Widgetco shares?" `shares` nedeniyle hâlâ yorum sayılır. Ayrıntı: `docs/review/M7.5_dry_run.md`.
- **Sonraki adım:** CEO/kurul sıradaki kilometre taşını seçer.

## M7.5 Aşama A — Yorum kuralı açıkları, kuru çalıştırma (HABA-52, 2026-11-30)

- **Kod:** `backend/app/ingestion/classify.py` `COMMENTARY` listesine 6 kalıp: `hype2`, `poised`, `listicle` (yalnız başlık/cümle bölümü başı), `dollar_invested`, `not_x_this_is`, `stock_question` (İKİ SİNYAL: `can/will/is/does/should/are` ile başlayan ve `?` ile biten soru + `stock/shares/investors/buy`; `why/how` soruları girmez). Önleyici: `buy_sell_now` BNPL'yi yakalamaz; `why_how_speculative` ay adı "May"i (`May 28`, `May, 2026`, `in/since/mid-… May`) saymaz, kip fiili "may" yine sinyal. Şema, puan ağırlığı, yayıncı listesi değişmedi.
- **Testler:** `backend/tests/ingestion/test_m75_commentary.py` (pozitif/negatif, kaynak türü, kuru/apply idempotent). Backend 1051 geçti / 7 seçilmedi (kök `.venv`).
- **Kuru çalıştırma (gerçek DB, salt okunur):** `docs/review/M7.5_dry_run.md` — tam olarak beklenen 8 event→document (#60, #68, #129, #162, #163, #192, #196, #207); önleyici düzeltmeler 0 kayıt; madde 3'teki açık bırakılanların hiçbiri yakalanmadı; varsayılan rapor 105 → 97, ilk 5 değişmiyor. `--apply` YAPILMADI. `collect-due` exit 0, yeni kayıt 0.
- **Sonraki adım:** kurul onayı → Aşama B (yedek, `--apply`, ikinci apply 0, alan karşılaştırması).

## M7.4 Aşama B — Derleme yazıları yeniden sınıflandırıldı (HABA-50, 2026-11-30, kurul onaylı)

- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m74-apply.20261130-103427.db`.
- **Uygulandı:** `reclassify --apply` → 4 kayıt (#147, #181, #187, #203) `roundup`/`document`, puan 0; arada yeni yakalanan yok. İkinci `--apply` 0.
- **Yedekle karşılaştırma:** yalnız bu 4 olayda event_type/kind/classification_note/puan alanları değişti; kaynaklar, doğrulama, tarih, sembol, gruplama, öneriler ve AI önbelleği birebir aynı.
- **Varsayılan rapor:** 107 → 103 olay; ilk 5: #214, #154, #225, #220, #199 (#203 çıktı). Ayrıntı: `docs/review/M7.4_dry_run.md` (Aşama B sonucu).
- **Kontroller:** backend 1019 geçti / 7 seçilmedi; `collect-due` exit 0, yeni kayıt 0. Kod değişikliği yok.
- **Sonraki adım:** M7.4 tamam; #146 gibi analist yorumu + takvim başlıkları gerekirse M7.2 açık konularıyla değerlendirilebilir.

## M7.4 Aşama A — Haftalık özet/derleme yazıları olay sayılmaz, kuru çalıştırma (HABA-49, 2026-11-30)

- **Kod:** `classify.py` → `ROUNDUP` kuralları (`this_week_prefix`, `what_to_watch`, `week_review`, `voices_this_week`, `periodic_digest`, `label`), tür `roundup` / konu "Haftalık özet / derleme yazısı". `classify_source` içinde, yalnız `news_aggregated`, rutin kurallardan sonra, yorum ve içerik kurallarından ÖNCE. Eşleştirmeden önce kıvrık tırnaklar düzleştirilir (`straighten_quotes`; saklanan başlık değişmez). Şema, puan ağırlıkları, gruplama değişmedi; frontend'e dokunulmadı (konu etiketi backend'den gelir).
- **Testler:** `backend/tests/ingestion/test_m74_roundup.py` (kalıp pozitifleri, negatifler, "Here’s why" commentary, company_pr/official_rss asla roundup, roundup önceliği, kuru/idempotent reclassify). Backend **1019 geçti / 7 seçilmedi** (kök `.venv`).
- **Kuru çalıştırma (gerçek DB, salt okunur):** `docs/review/M7.4_dry_run.md` — 4 event→document (#203, #147, #181, #187), şüpheli yok, tırnak düzeltmesiyle yeni commentary 0; varsayılan rapor 107 → 103, #203 ilk 5'ten çıkıyor. `--apply` YAPILMADI. `collect-due` exit 0, yeni kayıt 0.
- **Bilinen sınırlar:** `this_week_prefix` "X shares fell this week: …" gibi 3 kelimelik haber başlığını da yakalayabilir (canlı örnek yok). Yalnız başlık kalıbı; kalıpsız derlemeler yakalanmaz.
- **Sonraki adım:** kurul onayı → DB yedeği → `python -m app.ingestion.reclassify --apply` (Aşama B).

## M7.3 Aşama B — Yeniden gruplama uygulandı (HABA-47, 2026-11-30, kurul onaylı)

- **Yedek:** `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m73-regroup.20261130-013405.db` (araç her `--apply`'da yeni yedek alır; ikinci çalıştırmanınki `…-013408.db`).
- **Uygulandı:** kuru çalıştırma Aşama A ile aynıydı (175 olay). 1. `--apply`: `merged 7, sources_moved 7, suggestions_added 14, suggestions_resolved 5`; kümeler beklenen 4: #137←#138,#140 · #149←#150 · #170←#182 · #183←#186,#204,#205. 2. `--apply`: hepsi 0. `event_merges` tablosu oluştu (7 satır); 7 eski olay `kind="merged"`, silinmedi.
- **Yedekle karşılaştırma:** `source_articles` 212 = 212, aynı id'ler; yalnız 7 kaynağın `event_id`'si (ve `attached_by_rule`) değişti, diğer sütunlar birebir. Olay 205 = 205. Hiçbir olayda `verification_status` veya `importance_score` değişmedi (hepsi `single_source`). Öneri 11 → 20; birleşmiş olaya işaret eden öneri 0. AI önbelleği: tek analiz (#51) etkilenmedi.
- **Bağlantılar:** `GET /api/events/{138,140,150,182,186,204,205}` 200 → hedef olay, `redirected_from` dolu; analiz ucu yönlendirir; liste uçlarında eski olaylar yok (TestClient, gerçek DB). Kurulun 8000/5173 sunucuları bu sırada çalışmıyordu; başlatılmadı.
- **Varsayılan rapor ilk 5:** #203, #154, #199, #183 (4 kaynak), #168 — kuru çalıştırmadaki "sonra" ile aynı. Ayrıntı: `docs/review/M7.3_dry_run.md` (Aşama B sonucu).
- **Kontroller:** backend 988 geçti / 7 seçilmedi; `scripts\collect-due.cmd` exit 0 (hepsi zamanı gelmemiş/kapalı, yeni kayıt 0); sonrasında kuru çalıştırma 0 birleştirme.
- **Bilinen sınırlar:** arayüz eski id açıldığında hedef olayı gösterir ama "birleştirildi" notu göstermez (frontend işi); #170/#182 eşik sınırında (0.90); 9 belirsiz olay öneri olarak kaldı; "Tech This Week" (#203) sınıflandırma konusu, ayrı iş.

## M7.3 Aşama A — Yeniden gruplama ölçümü + araç, kuru çalıştırma (HABA-46, 2026-11-30)

- **Araç:** `python -m app.tools.regroup_events [--apply] [--db PATH]` (mantık `app/regroup.py`). Varsayılan kuru çalıştırma, DB'yi SQLite `mode=ro` ile açar (yazamaz). Karar canlı `grouping.decide`'ın kendisi; belirsiz → `MergeSuggestion`. Eşik değişmedi; sabit noktaya kadar tekrar eder → ikinci `--apply` 0.
- **Kopya istisnası (kurul kararı, madde 5 "Yes, copies only"):** `grouping.copy_similarity` + `decide`: benzerlik ≥ 0.9 (`COPY_TITLE_SIM`) + ortak şirket + aynı kaynak ailesi + ≤ 2 gün → tür boş olsa da birleşir; başka olaylarla yalnız düşük benzerlikli (< 0.5) belirsiz eşleşmeler engellemez; birden fazla kopya adayı (→ öneri) veya sayı çelişkisi → birleştirme yok; bilinen farklı tür → yok. Gerekçe `aynı haber kopyası (benzerlik X)`. **Gelen makale yolunda da geçerli.**
- **Birleştirme semantiği:** hedef = küçük id (önce kaydedilen; bağlantı/AI önbelleği/öneriler büyük olasılıkla ona bağlı, canlı yolla aynı yön). Kaynaklar taşınır (`attached_by_rule=True`), şirket/sektör/ülke birleşimi, `merge_tickers`, `score_inputs` anahtar bazında en büyük + `score`, `verify`. Eski olay SİLİNMEZ: `kind="merged"` (listelerde ve `kind=all`'da görünmez), `event_merges` satırı yönlendirir. `GET /api/events/{eski}` hedefi döner (`redirected_from`), analiz ve Kongre uçları da yönlendirir; eski olayın AI analiz satırları geçmiş olarak eski id'de kalır. Eski olaya bağlı öneriler hedefe taşınır; kendine/yinelenen hâle gelenler çözülmüş sayılıp silinir.
- **Şema:** `event_merges` tablosu ayrı `MetaData` üzerinde; uygulama/toplama `create_all` onu OLUŞTURMAZ, yalnız `--apply` (`ensure_merge_schema`). Gerçek DB'ye uygulanmadı.
- **Doğrulama (madde 4):** `verify()` farklı yayıncılarda aynı/çok yakın başlığı (≥ 0.9, resmî belgeler hariç) tek köken sayar, gerekçe "Aynı başlık, olası ortak ajans metni; bağımsız sayılmadı.". Gerçek DB'de durumu değişecek canlı olay 0.
- **Kuru çalıştırma (gerçek DB):** `docs/review/M7.3_dry_run.md` — 165 olayda 4 küme / 9 olay (kurulun beklediği gibi). Görev sonundaki `collect-due` iki kopya daha getirdi (#204, #205); #183 ve #186 gerçek DB'de hâlâ ayrı olduğu için gelen yolda iki kopya adayı oluştu ve kural 3 gereği birleşmediler. Son kuru çalıştırma (175 olay): 4 küme / 11 olay — #137←#138,#140; #149←#150; #170←#182 (⚠ benzerlik tam 0.90); #183←#186,#204,#205. Doğrulama hepsinde single_source kalıyor, puan değişmiyor. İlk 5'ten #204/#205 çıkar, #183 ve #168 girer. 9 olay belirsiz (öneri). Gelen yolda istisna çalıştı: #201'e bir kopya eklendi. Scratch kopyada `--apply` 5 birleştirme + 14 öneri, kaynak 203 = 203, ikinci çalıştırma 0.
- **Kontroller:** backend 988 geçti / 7 seçilmedi (kök `.venv`); eski "uncertain engeller" testi kurul kararına göre güncellendi; frontend'e dokunulmadı (`redirected_from` ek alan, arayüz kullanmıyor). `scripts\collect-due.cmd` exit 0.
- **Bilinen sınırlar:** 116 canlı olayda tür hâlâ boş (kopya olmayanlar için sınıflandırma işi); #170/#182 eşik sınırında; plan O(n²) (165 olayda anlık, binlerde yavaşlar); arayüz eski id açıldığında hedef olayı gösterir ama "birleştirildi" notu göstermez.

## M7.2 Aşama B — #76 düzeltmesi + uygulama (HABA-44, 2026-11-29, kurul onaylı)

- **Kural:** `commentary.heres_why` artık `here'?s why` + aynı başlıkta `stock|stocks|shares|buy|buying|sell|selling|investors` ister. Başka kalıp değişmedi.
- **Kuru çalıştırma yenilendi:** 11 değişiklik = Aşama A'nın 12'si eksi #76 (beklenenle birebir).
- **Uygulandı:** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip-M7.2B-20261129-233741.db`; `--apply` 11, ikinci `--apply` 0. Yedekle tablo/alan karşılaştırması: yalnız 6 sınıflandırma/puan alanı, yalnız bu 11 olayda değişti. Varsayılan rapor 98 → 87; ilk 5'ten #177, #65, #180 çıktı. Ayrıntı: `docs/review/M7.2_dry_run.md` (Aşama B bölümü).
- **Kontroller:** backend 968 geçti / 7 seçilmedi (kök `.venv`); `scripts\collect-due.cmd` exit 0 (hepsi zamanı gelmemiş/kapalı; yeni kayıt 0, yeni commentary 0); `graphify update .`.
- **Bilinen sınırlar:** kıvrık kesme işaretli "Here’s why" yakalanmaz (önceden de böyleydi); Aşama A'daki yakalanmayan 10 örnek açık; türü değişen olayların AI analizi yeni hash ile yeniden üretilecek.

## M7.2 Aşama A — Yorum/analiz yazıları olay sayılmaz, kuru çalıştırma (HABA-42/43, 2026-11-29)

- **Yeni tür `commentary` (kind=`document`)**, konu "Yorum ve analiz yazısı". Olay listesine girmez, puanı yok; `kind=document` görünümünde görünür.
- **`classify_source(title, publisher, source_type)`** (`classify.py`): `classify_title` imzası değişmedi. Yorum kuralları yalnız `source_type == news_aggregated` için, rutin kurallardan sonra ve içerik kurallarından ÖNCE uygulanır. `company_pr`, `regulator`, `news` vb. hiçbir zaman commentary olmaz.
- **Başlık sinyalleri:** özgül kalıplar (`should you buy…`, `what … investors should watch`, `is … a buy`, `stocks to buy`, `buy/sell now|before`, `^Prediction:`, `here's why`, `N reasons to`, `unstoppable`/`millionaire-maker`); `why|how` YALNIZ spekülasyon/karşılaştırma işaretiyle (`could|might|may|would|should|differs|vs|versus|better/worse than`). "Why Nvidia shares fell today" yakalanmaz (negatif test).
- **Yayıncı sinyali:** `OPINION_PUBLISHERS = {"seekingalpha"}` (yayıncı alanından); `Yahoo` yok. Not: "yayıncı görüş platformu: SeekingAlpha".
- **Canlı yol:** finnhub ve gnews adaptörleri `classify_source` kullanıyor; `reclassify` de (yalnız tüm kaynaklar aynı türdeyse; yayıncı sinyali yalnız tek yayıncıda). Ağ çağrısı/şema/puan ağırlığı değişmedi.
- **Kuru çalıştırma (gerçek DB, salt okunur):** `docs/review/M7.2_dry_run.md` — 12 event→document (11 başlık, 1 yayıncı), şüpheli ⚠ #76 ("… Here's why" haber başlığı olabilir); varsayılan rapor 98 → 86 olay, ilk 5'ten #177, #65, #180 çıkıyor. `--apply` YAPILMADI.
- **Kontroller:** backend 966 geçti / 7 seçilmedi (kök `.venv`); frontend'e dokunulmadı. `scripts\collect-due.cmd` exit 0 (tüm kaynaklar zamanı gelmemiş/kapalı; yeni kayıt 0, yeni commentary 0).
- **Bilinen sınırlar:** kalıba uymayan yorumlar (soru başlıkları "Can/Does …?", "5 AI Stocks Poised to Soar") açık kalıyor — 10 örnek raporda; `may` ay adıyla ("How … May sales …") yanlış eşleşebilir (şu an DB'de örnek yok); `unstoppable` haber başlığında da geçebilir; karışık kaynaklı olaylara yorum kuralı uygulanmaz.

## M7.1 Aşama A — Sınıflandırma/puanlama düzeltmesi, kuru çalıştırma (HABA-40/41, 2026-11-29)

- **Pazar araştırması → belge:** `routine.market_research` (pazar ifadesi + tahmin işareti), tür `market_research`, konu "Pazar araştırması raporu". Olay listesine girmez, puanı yok.
- **Tahmin tutarı puan sayılmaz:** başlıkta tutar + `by 20xx`/`CAGR`/`forecast`/`projected`/`expected to reach` varsa finansal büyüklük 0.2 (bilinmiyor); `classification_note` sonuna gerekçe eklenir. Ağırlıklar değişmedi.
- **Yeni içerik kuralları (gerçek DB başlıklarından):** `content.export_control_phrase` / `content.export_control` → yeni tür `export_control`, yeni konu "ABD-Çin ticaret ve teknoloji gerilimi" (CLAUDE.md'de ayrı olay türü; "dava" altında kaybolurdu; konu ön değeri dava/düzenleyiciyle aynı 0.5/0.3); `content.congress_hearing` → `legal_regulatory`; `content.management_return` (göreve iade/istifa) → `management_change`; `content.layoff` → `restructuring` (makro bağlam hariç); `content.guidance` → `earnings` (sonuçlarla aynı tür, çakışma yok). Çakışmada `unclassified` + neden.
- **`reclassify`:** kapsam provider bazlı `TITLE_CLASSIFIED_PROVIDERS` (official_rss, gnews, finnhub, gdelt, alpha_vantage). Güncellenen alanlar ve kuru çalıştırma varsayılanı aynı. GDELT ve Alpha Vantage adaptörleri de artık `classify_title` + `provisional_inputs_for_title` kullanıyor (ikisi de şu an kapalı; ağ çağrısı eklenmedi).
- **Kuru çalıştırma (gerçek DB, salt okunur):** `docs/review/M7.1_dry_run.md` — 134 → 115 sınıflandırılmamış, 2 event→document, 14 puan değişikliği; 5 şüpheli örnek işaretli. `--apply` YAPILMADI.
- **Kontroller:** backend 937 geçti / 7 seçilmedi (kök `.venv`); frontend'e dokunulmadı (etiket backend'den gelir). `scripts\collect-due.cmd` exit 0; zamanlanmış 21:30 çalıştırması 4 yeni finnhub olayı ekledi, yeni kurallarla gelen 0.
- **Aşama B — uygulandı (kurul onayı, 2026-11-29):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre-M7.1B_20261129-213952.db` (sqlite backup API, `integrity_check` ok, 190 olay). `reclassify --apply` → 19 kayıt güncellendi (kuru çalıştırmayla aynı 19); ikinci `--apply` → 0. Yedekle karşılaştırma: güncellenen 6 alan dışında hiçbir olay alanı değişmedi, `source_articles` 196 = 196. Canlı sınıflandırılmamış olay şimdi 119 (DB 190 olaya büyüdü). Varsayılan rapor ilk 5: önce #177, #126, #127, #65 (hepsi 54.5), #154 (36.5) → sonra #177, #65 (54.5), #154 (46.0), #180, #183 (43.0); iki pazar araştırması bülteni listeden çıktı. `collect-due.cmd` exit 0.
- **Bilinen sınırlar:** ilk 5'teki #177 ve #65 yorum/analiz yazıları; başlıktaki tutarlar tahmin işareti taşımadığı için hâlâ 0.9 finansal büyüklük alıyor → M7.2 (yorum yazıları) kapsamı. `content.guidance` için gerçek örnek yok; yorum yazıları (ör. "Should You Buy … Before CEO Testifies") olay türü alabiliyor; `--apply` sonrası türü değişen 1 olayın AI analizi yeni hash ile yeniden üretilecek (eski satır kalır).

## M7.0 — Haftalık rapor sunum kalitesi (HABA-38/39, 2026-11-29)

- **Varsayılan hafta:** `GET /api/report/weekly` tarih verilmezse bugün dahil son 7 gün (olay tarihine göre, UTC). `date_from`/`date_to` bunu ezer; `period=all` tüm tarihler. Yanıtta `period_start`, `period_end`, `period_default`.
- **Önce canlı:** `demo` verilmezse DB'de en az bir canlı kayıt varsa yalnız canlı; hiç yoksa hepsi (boş kurulumda DEMO görünür). Açık: `demo=false|true|all`. Seed ve `SEED_DEMO_DATA` değişmedi; DEMO bandı/öneki aynen.
- **Başlık tekrarı:** kart ve detayda özet, başlıkla (boşluk/büyük-küçük harf normalleştirilmiş) aynıysa gösterilmez; detayda "Kaynak başlıktan ayrı bir özet vermiyor." notu. Metin üretilmez.
- **Yapılandırılmış özet (kural tabanlı, AI yok):** `top_events` (en fazla 5, puana göre; belge/gösterge hariç), `category_counts`, `verification_counts` (beş durumun hepsi). Arayüzde liste + detay bağlantıları; "Önem puanı tahmin değildir" notu kaldı.
- **Arayüz:** dönem başlıkta; "◀ Önceki hafta / Sonraki hafta ▶" 7 gün kaydırır (bugünü geçen hafta yerine varsayılan haftaya döner); "Tüm tarihler" / "Bu hafta"; Veri filtresi: varsayılan / yalnız canlı / yalnız DEMO / hepsi.
- **Değişmeyenler:** `/api/events` (demo hâlâ bool, varsayılan aralık yok), puanlama, sınıflandırma, doğrulama, gruplama, AI, toplama, şema.
- **Güncellenen eski testler (gerekçeli):** `test_runner.py` karışık görünüm uyarısı artık `demo=all` ile kontrol ediliyor (varsayılan artık yalnız canlı); `test_m26_kinds_dates.py` EIA fikstür dönemleri 7 günden eski → `period=all`.
- **Kontroller:** backend 905 geçti / 7 seçilmedi (kök `.venv`); frontend vitest 95 geçti, `tsc -b` ve `oxlint` temiz. `scripts\collect-due.cmd` exit 0 (çalışan=3, zamanı gelmemiş=2, kapalı=4, hatalı=0).
- **Gerçek DB (salt okunur):** varsayılan rapor 96 olay, 0 DEMO, 2026-11-23 – 2026-11-29; `period=all` 169 canlı, `demo=all&period=all` 174.
- **Bilinen sınırlar:** ilk 5'in dördü piyasa araştırması bülteni / yorum yazısı (aynı 54.5 puan) → M7.1 sınıflandırma işi. Hafta UTC gününe göre; yerel saatle gece yarısı civarı bir gün kayabilir.

## M6.0 — Senate eFD yeniden değerlendirme (HABA-36/37, 2026-11-28)

- Yalnızca araştırma ve belge (`docs/DATA_SOURCES.md` "M6.0"); kod/test/yapılandırma değişikliği yok, testler çalıştırılmadı (gerek yok).
- Senate sunucularına 5 istek → 5×403 (Akamai kenar kuralı, `robots.txt` ve statik sayfalar dahil; oturum/CSRF değil, kesin neden not verified). Şart kabul ekranı geçilmedi.
- Şart metni NARA arşivinden (webharvest.gov, 2024-11-06): §13107(c) yasakları + "I understand the prohibitions…" onay kutusu; otomasyon/hız limiti ifadesi bulunamadı. Toplu indirme/API/RSS bulunamadı.
- **Karar:** otomatik toplama `not approved`; yarı manuel yol ve resmî yazılı soru `needs board decision`. Senate PTR alanları hâlâ not verified.
- **Kurul kararı (M6.0b):** (b) — kurul Senate PTR HTML'ini ve güncel şart metnini elle `C:\Users\Alf\HaberTakip-imports\senate\` altına kaydedecek; (c) yok.
- **Güncelleme:** eFD kurulun kendi tarayıcısında da "Access Denied" (www.senate.gov açılıyor); DNS'te iki alan adı ayrı Akamai yapılandırmasında (`conus1` / `conusw`) → (b) **beklemede**. 2024 şart metni kurulca görsel olarak doğrulandı. Kurul Office of Public Records'a e-posta gönderdi (2026-11-28); erişim kısıtını aşan yol (VPN vb.) kullanılmayacak.
- **Sonraki adım:** Senate yanıtına kadar ertelendi. Erişim sağlanırsa M6.1 ayrı görev (ağsız yerel içe aktarıcı; önce tek dosyanın yapısı belgelenir).

## M5.0 — Kongre bildirim kaynakları doğrulaması (HABA-22/23, 2026-11-27)

- Yalnızca araştırma ve belge: `docs/DATA_SOURCES.md` "M5.0 — Kongre bildirimleri". Kod, test, yapılandırma değişikliği yok; testler çalıştırılmadı (gerek yok).
- **House Clerk FD/PTR:** `approved with conditions` (kişisel/ticari olmayan, düşük hız, arama formuna otomatik POST yok, önce tek ZIP incelemesi). `robots.txt` 404; şart/limit sayfası bulunamadı; arama sayfasında 5 U.S.C. §13107(c) kullanım yasağı uyarısı var.
- **Senate eFD:** `not approved (şimdilik)` — site ve `robots.txt` otomatik okuyuculara 403; şart ekranı metni okunamadı.
- **Yasal:** §13107(c)(1)(B) "commercial purpose" yasağı → ürünleştirme öncesi hukuki inceleme gerekir. Tutarlar yasal olarak yalnızca aralık (§13104(d)); PTR işlemden ≤45 gün içinde dosyalanır (§13105(l)).
- CEO denetimi: ana URL'ler ve iki alıntı (House uyarısı, §13107(c)) yeniden açılıp doğrulandı.
- **Açık:** House ZIP içeriği, PTR PDF URL kalıbı, Senate şartları `not verified`. M5.1 kurul onayı bekliyor.

## M5.1 — House FD indeks yapısı (HABA-24/25, 2026-11-27)

- Kurul onayıyla 4 GET (ZIP + 3 PTR PDF), kod/test/yapılandırma değişikliği yok. Ayrıntı: `docs/DATA_SOURCES.md` M5.0 §7.
- `2026FD.zip` = `2026FD.xml` + `2026FD.txt` (aynı 1 880 kayıt; 9 alan: Prefix, Last, First, Suffix, FilingType, StateDst, Year, FilingDate, DocID). PTR = `FilingType` `P` (483 kayıt); diğer kodların anlamı `not verified`.
- **PTR URL kalıbı doğrulandı (3/3):** `https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{Year}/{DocID}.pdf`.
- `20034201` elektronik (metin katmanı, işlem satırları okunur); `9116249`, `8221321` taranmış (metin yok) → yalnızca bağlantı + "elle kontrol gerekli". DocID öneki (`2…` elektronik, 7 haneli `9…/8…` taranmış) yalnızca ipucu; biçim metin katmanıyla belirlenmeli.
- Taslak `CongressFiling`/`CongressTrade` modeli düzeltildi (ham tür kodu, boş olabilen `FilingDate`, `asset_type_code`, alt alanlar; `amends_doc_id` kaldırıldı). Senate ertelendi.
- **Sonraki adım:** M5.2 — House PTR adaptörü + model (CEO/mühendis; bu kararlara göre).

## M5.2 — House PTR indeks adaptörü ve model (HABA-27, 2026-11-27)

- Yeni tablolar: `congress_filings` (benzersiz `chamber + source_doc_id`), `congress_index_files` (ZIP'in ETag/Last-Modified/SHA-256 durumu), `congress_trades` (yalnızca şema, **doldurulmuyor**; M5.3). `create_all` ile oluşur, eski veri etkilenmez.
- Adaptör `backend/app/ingestion/house_fd_index.py`: `{Year}FD.zip` için tek koşullu GET (`If-None-Match`/`If-Modified-Since`; 304 → hiçbir şey yazılmaz), genel User-Agent (her istekte; `SEC_USER_AGENT`/kişisel bilgi yok), timeout + sınırlı yeniden deneme, istekler arası ≥2 sn. ZIP yalnızca bellekte, yalnızca `{Year}FD.xml` okunur (boyut sınırı, DTD/ENTITY reddi). Yalnızca `FilingType == "P"` upsert edilir; `document_url` = `…/ptr-pdfs/{Year}/{DocID}.pdf`; `document_format=unknown`, `parse_status=not_parsed`. PDF indirilmez.
- Çalıştırma: `python -m app.ingestion --providers house_fd_index` veya `--due`. `HOUSE_FD_ENABLED=false` varsayılan (`.env.example`); kapalıyken istek atılmaz, tazelik `disabled`. Aralık 1 440 dk (günde bir; indeks günlük güncelleniyor, sunucu `max-age` ~7,8 sa), bayatlık eşiği 72 sa (hafta sonu boşluğu).
- Testler: `backend/tests/ingestion/test_house_fd_index.py` (DEMO XML, gerçek ad yok, ağ yok). Tam paket kök `.venv`: **820 geçti, 0 başarısız, 7 seçilmedi**. Güncellenen eski testler: kayıtlı adaptör listesi/zamanlama tablosu (yeni kaynak nedeniyle).
- **Canlı çalıştırma (kurul onaylı, bir kez):** yalnızca 2026 ZIP, **1 istek** (yeniden deneme kapalı) → HTTP 200, 66 822 bayt, `Last-Modified: Thu, 26 Nov 2026 14:00:32 GMT` (M5.1 ile aynı → indeks değişmemiş). **483 PTR** eklendi (beklenenle aynı), 1 397 P-dışı kayıt atlandı, `congress_trades` 0 satır. Öncesinde DB yedeği: görev çalışma dizininde `haber_takip.db.pre-m52.bak` (repo dışı, Temp altında; kalıcı değil).
- **Sınırlamalar:** taranmış PTR PDF'leri elle kontrol gerektirir (OCR yok); bildirimler gecikmeli ve eksik olabilir, kişinin gerçek zamanlı portföyü değildir, yatırım sinyali değildir. Biçim (elektronik/taranmış) henüz belirlenmedi; işlem satırı yok (M5.3). Bozuk `FilingDate` tüm çalıştırmayı hata yapar (tahmin yok, yazma geri alınır). Arayüz ekranı yok.
- **Sonraki adım:** M5.3 — yeni PTR başına tek PDF, metin katmanı kontrolü, elektronik PTR satır ayrıştırma (kurul onayıyla).

## M5.6 — Olaylarda sembol alanı (HABA-34/35, 2026-11-28)

- **Şema (eklemeli):** `events.tickers` JSON, `NOT NULL DEFAULT '[]'` (`ensure_columns`; eski kayıtlar `[]`). Biçim: `[{"ticker": "NVDA", "basis": "…"}]`; (sembol, kaynak) çiftleri tekil ve sıralı.
- **Adaptörler — yalnızca elde olan yapılandırılmış veri:** `sec_edgar` → `sec_cik_watchlist` (CIK'i çözülen izleme listesi sembolü); `finnhub` → `finnhub_symbol` (yalnızca istek sembolü; `related`/başlıktaki diğer şirketler sembol almaz); `gnews` → `watchlist_query` (yalnızca sorgulanan sembol); `official_rss` şirket akışı → `company_feed_owner`; `alpha_vantage` → `alpha_vantage_ticker_sentiment` (sağlayıcının listesi, mevcut ilgi eşiği). Düzenleyici RSS, GDELT, EIA: **boş**. Metinden/başlıktan/ad benzerliğinden sembol çıkarılmaz.
- **Gruplama:** yeni olay adayın sembolleriyle açılır; bağlanan haberin sembolleri birleşir (`grouping_service.merge_tickers`, idempotent). Önem puanı ve doğrulama sembolü kullanmaz (testle korunuyor); AI istemi/önbelleği değişmedi.
- **Geriye dönük doldurma:** `python -m app.tools.backfill_event_tickers` (varsayılan dry-run: sayı + 10 örnek) / `--apply` (önce SQLite yedeği `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m56-backfill.<zaman>.db`; `--backup-dir` ile değişir). Yalnızca `tickers` boş olaylar: (1) olayın kaynaklarının saklı ham kaydı ilgili adaptörün `normalize()`'ıyla yeniden işlenir ve adayın sembolleri alınır (canlı toplamayla aynı kural, ağ yok); (2) yoksa M5.5 kural A (`watchlist_canonical_name`). Yeniden çalıştırma 0 değişiklik.
- **M5.5 eşleme:** önce `Event.tickers` (`ticker_basis="event_tickers"`, yanıtta `ticker_sources`); boşsa kural A (`ticker_basis="watchlist_canonical_name"`). Tam sembol eşleşmesi aynen. Arayüz: olay detayındaki Kongre bölümünde "Sembol kaynağı: …" etiketi (yeni ekran yok).
- **Testler:** `backend/tests/test_event_tickers_m56.py` (12 test, kurgusal DEMO): her adaptörün yazdığı/yazmadığı sembol, başlıktaki ikinci şirketin sembol almaması, birleşim, şema ekleme idempotent, backfill dry-run yazmaz / `--apply` yedekli ve idempotent, M5.5 önce `tickers` sonra geri dönüş, puan/doğrulama değişmez. `frontend/src/m55.test.tsx` +1. Kök `.venv`: backend **898 geçti, 0 başarısız, 7 seçilmedi** (önceden var olan 1 Starlette uyarısı); vitest **86 geçti**; `tsc -b`, `oxlint` temiz.
- **Gerçek DB:** şema değişikliğinden önce yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m56.db` (161 olay, `integrity_check` ok). Önce: 161 olay, 130 sembollü (kural A), 128 eşleşen (M5.5 anındaki 128/126'dan fark: toplama o arada 2 yeni sembollü olay ekledi). Dry-run 130 → `--apply` 130 yazıldı → ikinci `--apply` 0. Sonra: 130 sembollü, **tamamı yapılandırılmış kaynaktan** (`company_feed_owner` 61, `watchlist_query` 32, `finnhub_symbol` 30, `sec_cik_watchlist` 7 kayıt), kural A geri dönüşü 0; 128 eşleşen. Her olayda sembol kümesi kural A ile birebir aynı çıktı.
- `scripts\collect-due.cmd`: exit 0; 5 kaynak zamanı gelmemiş, 4 kapalı (Alpha Vantage, GDELT, House indeks, House PDF), hatalı 0.
- **Sınırlamalar:** sembol yalnızca 9 şirketlik izleme listesi için. Dry-run da eksikse `tickers` kolonunu ekler (eklemeli; uygulama açılışıyla aynı). `--apply` değişiklik 0 olsa da yedek alır. Ham kaydı olmayan veya ayarlardan çıkarılmış akışa ait olaylar kural A'ya düşer.
- **Sonraki adım:** kurul kararı — Senate (ertele / şart metni) veya M6.

## M5.5 — Olay detayında ilgili Kongre bildirimleri (HABA-33, 2026-11-28)

- **Bulgu:** `Event` sembol saklamıyor; `Event.companies` yalnızca izleme listesi kanonik adlarını tutuyor (adaptörler `WATCHLIST[t].name` yazar). Kurul kararı (HABA-33 karar kartı): **A** — kanonik ada birebir ters arama, şema değişikliği yok; **yalnızca güçlü kaynaklı olaylar** (en az bir kaynak `sec_edgar`/`finnhub`/`gnews` veya `source_type=company_pr`). Düzenleyici RSS/GDELT'te şirket başlıktaki takma addan geldiği için bu olaylara sembol verilmez.
- **Kod:** `backend/app/congress_match.py` (`event_tickers`: sembol listesi + boşsa neden). `GET /api/congress/events/{id}/trades?limit(1–100,vars. 20)&offset` (salt okunur): `event_tickers`, `ticker_basis="watchlist_canonical_name"`, `no_ticker_reason`, sayfa, `notice`; satırlar M5.4 alanları + `match="ticker"`, `matched_ticker`. Eşleşme: `UPPER(TRIM(congress_trades.ticker)) IN (olay sembolleri)`; sembolsüz satır ve ad benzerliği eşleşmez. Bilinmeyen olay → 404. Sıra: bildirim tarihi, en yeni önce (olay tarihine göre değil).
- **Arayüz:** olay detayının sonunda katlanabilir `<details>` "İlgili kamu bildirimleri (ABD Kongresi)" (`frontend/src/EventCongressPanel.tsx`): M5.4 uyarı bandı, "Yalnızca belgede yazan sembolle eşleştirilmiştir; olayla nedensellik veya bilgi avantajı ima etmez.", M5.4 tablosu (`TradeTable`, ortak), boş durum, sembolsüz olayda neden; sembol bağlantısı `#/congress?ticker=X` Kongre ekranını o filtreyle açar. Veri yalnızca bölüm açılınca çekilir.
- **Sinyal/ima yok:** zamanlama ("olaydan önce"), puan, toplam, yön yok. Bildirimler `SourceArticle` değildir; önem puanı, doğrulama ve AI analiz istemi/önbelleği değişmedi (testle korunuyor).
- **Testler:** `backend/tests/test_congress_m55.py` (10 test, kurgusal DEMO): tam eşleşme, büyük/küçük harf + boşluk, sembolsüz/benzer sembol eşleşmez, ad benzerliği → boş, şirketsiz olay → boş, düzenleyici-yalnız olay → boş, IR akışı güçlü sayılır, tutar etiketi birebir, üç tarih ayrı, sayfalama/404/422, olay puanı/doğrulama/kaynaklar değişmez, analiz paketi Kongre verisi okumaz. `frontend/src/m55.test.tsx` (4 test). Kök `.venv` ile backend **886 geçti, 0 başarısız, 7 seçilmedi** (1 önceden var olan Starlette uyarısı); frontend vitest **85 geçti**; `tsc -b`, `oxlint` temiz.
- **Gerçek DB (salt okunur, yeni ağ çağrısı yok, şema değişikliği yok → yedek gerekmedi):** 159 olay; 128'inde sembol var, 31'inde yok; **126 olay** en az bir bildirimle eşleşiyor (123 olay, 3 belge). Örnek: "NVIDIA Corp.: 8-K – Diğer olaylar" (NVDA, 3 bildirim), "All Systems Go: Global PC App Ecosystem Ready for NVIDIA RTX Spark" (NVDA, 3). Güçlü kaynak filtresi bugünkü veride hiçbir olayı dışlamadı (şirketli düzenleyici olayı yok).
- **Sınırlamalar:** sembol yalnızca izleme listesindeki 9 şirket için türetilir (sözlük/harici API yok); başka şirketler eşleşmez. Bir olaydaki tüm şirket sembolleri kullanılır (ör. GNews başlıkta ikinci şirket adı). Çok sayıda olay aynı birkaç bildirimi gösterir: eşleşme olaya özgü değil, şirkete özgüdür. Yalnızca House + ayrıştırılmış elektronik PTR satırları. Ekran görüntüsü alınmadı (vitest + API ile doğrulandı).
- **Sonraki adım:** kurul kararı — Senate (ertele / şart metni) veya M6.

## M5.4 — Kongre işlemleri salt okunur API + ekran (HABA-31, 2026-11-28)

- **API** (`backend/app/routers/congress.py`, yalnızca GET):
  - `GET /api/congress/trades` — filtreler `member` (ad içerir; `%`/`_` harfiyen), `ticker` (tam eşleşme, büyük/küçük harf duyarsız), `transaction_type` (`purchase|sale|partial_sale|exchange|other`), `tx_from/tx_to` (işlem tarihi), `filed_from/filed_to` (bildirim = dosyalama tarihi); `sort` izinli liste `filed_date|transaction_date|member|ticker`, `order asc|desc`, `limit` 1–200, `offset` ≥0; geçersiz girdi → 422. Varsayılan: bildirim tarihi, en yeni önce. Yanıtta `total`, sayfa bilgisi ve sabit `notice`.
  - Satır: üye adı (indeksteki ham parçalar birleştirilir, düzeltilmez), meclis, ham varlık adı, sembol (yalnız belgede varsa), ham + normalleştirilmiş işlem türü, `transaction_date` / `notified_date` / `filed_date` **ayrı**, `amount_range_label` **birebir**, sahip kodu + `owner_inferred`, resmî PDF, `retrieved_at` (indeks), `parsed_at` (PDF), `parse_status`, `parser_version`. `amount_min/max` bilinçli olarak döndürülmez.
  - `GET /api/congress/review` — `needs_manual_review` ve `failing` belgeler: neden (`parse_notes`), deneme sayısı, kaydedilen satır sayısı, resmî bağlantı.
  - **Sinyal yok:** puan, "en çok alınan", getiri, net alım-satım, toplam/ortalama tutar, tutara göre sıralama yok.
- **Arayüz:** `#/congress` ("Kongre İşlemleri", `frontend/src/CongressTrades.tsx`): sabit uyarı bandı (yükleniyor/boş/hata durumlarında da görünür), filtreler, tablo (İşlem tarihi ve Bildirim tarihi ayrı sütun; "haberdar olunma" tarihi bildirim hücresinde küçük not), tutar etiketi birebir, sahip varsayımı işaretli, resmî PDF bağlantısı, sayfalama, ayrı "Elle kontrol gerekli" bölümü.
- **PDF `failing` durumu:** `congress_filings.download_attempts` (yeni kolon, `ensure_columns`). PDF indirilemezse sayaç artar; **3** başarısızlıkta `parse_status='failing'`, `parse_notes='download_failed: …'`; `pending()` bunu seçmez, limitte yer kaplamaz. Başarılı indirme sayacı sıfırlar. Sayaç yalnızca aynı çalıştırmada başka bir PDF indirilebildiyse artar (tüm indirmeler başarısızsa büyük olasılıkla site/ağ kesintisidir; belgeler `failing` olmaz). 429/401/403 sayılmaz (çalıştırma durur).
  - **Elle sıfırlama** (belge kontrol edildikten sonra, `backend/` dizininde): `sqlite3 haber_takip.db "UPDATE congress_filings SET parse_status='not_parsed', download_attempts=0 WHERE source_doc_id='<DocID>' AND parse_status='failing';"` — sonraki `house_fd_pdf` çalıştırmasında yeniden seçilir.
- **Yanıt boyutu sınırı akış sırasında:** `HttpClient.get(..., max_bytes=N)` gövdeyi akışla okur; `Content-Length` sınırı aşıyorsa veya okunan (açılmış) bayt sınırı geçince indirme kesilir → `ProviderError`. PTR PDF (5 MB) ve House indeks ZIP (20 MB) adaptörleri kullanır; diğer adaptörler değişmedi.
- **Gerçek DB:** şema değişikliğinden önce yedek `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-m54.db` (194 satır, `integrity_check` ok). Uygulama açılışında yalnızca `download_attempts` kolonu eklendi; satırlar değişmedi (194). Yeni ağ çağrısı yapılmadı.
- **Ekran kontrolü:** yerelde backend (gerçek DB) + Vite, headless Edge ekran görüntüsü: "194 kayıttan 1–50", uyarı bandı, iki tarih sütunu, birebir tutar etiketleri, PDF bağlantıları; elle kontrol bölümünde 1 taranmış belge. Üye adları indeksteki ham hâliyle gösterilir (ör. bir kayıtta ilk ad "Robert For"); düzeltilmez.
- **Testler:** `backend/tests/test_congress_m54.py` (33 test, kurgusal DEMO): filtreler, tarih ayrımı, tutar etiketi değişmeden, 422'ler, sayfalama, boş DB, elle kontrol listesi, salt okunurluk, deneme sayacı → `failing`, kesintide sayılmama, limitten düşme, elle sıfırlama, akış boyut sınırı. `frontend/src/congress.test.tsx` (5 test). Kök `.venv` ile backend **876 geçti, 0 başarısız, 7 seçilmedi** (1 önceden var olan Starlette deprecation uyarısı); frontend vitest **81 geçti**; `tsc -b` ve `oxlint` temiz.
- **Sınırlamalar / ertelenenler:** yalnızca House ve yalnızca ayrıştırılmış elektronik PTR satırları (taranmış belgeler OCR olmadan elle kontrol listesinde); üye adları birleştirilmez/eşlenmez (aynı kişi farklı yazımla ayrı görünebilir); şirket ilişkilendirmesi yok; elle sıfırlama için arayüz/CLI yok (SQL); akıştaki gövde ortasında ağ hatası yeniden denenmez (belge hatası sayılır; eşik ve kesinti kuralı korur). Bildirimler gecikmeli ve eksik olabilir; yatırım sinyali değildir.
- **Sonraki adım:** kurul kararı — Senate (ertele / şart metni) veya bildirimleri olaylardaki şirketlerle (yalnız belgede yazan sembolle) ilişkilendirme.

## M5.3 — Elektronik PTR PDF ayrıştırma (HABA-28/29, 2026-11-27)

- Adaptör `backend/app/ingestion/house_ptr_pdf.py` (`house_fd_pdf`): `congress_filings.document_url`'den PDF (yalnızca `…/public_disc/ptr-pdfs/` öneki), genel User-Agent, timeout + en çok 2 yeniden deneme, istekler arası ≥2 sn, paralel yok, 5 MB sınırı, `%PDF-` kontrolü. PDF diske/DB'ye yazılmaz; yalnızca `content_sha256`.
- Biçim: pypdf düz metninde <20 karakter → `scanned_pdf` + `needs_manual_review` (OCR yok, satır yok); aksi halde `electronic_pdf`. Okunamayan PDF → `unknown` + `needs_manual_review`.
- Ayrıştırıcı satır düzenine dayanır (ayrıntı: `docs/DATA_SOURCES.md` M5.0 §9): sahip kodu (yazıldığı gibi; boşsa `self` + `owner_inferred=true`), ham varlık adı (çok satırlı birleştirilir), sembol yalnızca belgede `(SEMBOL) [XX]` olarak yazılıysa, ham + normalleştirilmiş işlem türü (`purchase`/`sale`/`partial_sale`/`exchange`/`other`), işlem ve bildirim tarihi ayrı, tutar etiketi birebir; `amount_min/max` yalnızca 9 resmî aralık etiketiyle tam eşleşmede. Sığmayan satır kaydedilmez, belge `needs_manual_review` + neden. Kimlik kontrolü: belgedeki `State/District` ve "Filing ID #" altbilgileri indeksle eşleşmezse hiç satır yazılmaz.
- İdempotentlik: `congress_trades (filing_id, row_index)` benzersiz; yeniden işleme satırları silip yeniden yazar. Yeni kolonlar `congress_filings.content_sha256/parser_version/parsed_at` (`ensure_columns`, eski DB'ye eklenir). Aynı `PARSER_VERSION` (`m5.3-3`) yeniden seçilmez; sürüm değişince yeniden indirilir (taranmışlar hariç).
- Bayrak/limit: `HOUSE_FD_PDF_ENABLED=false` (varsayılan), `HOUSE_FD_PDF_MAX_PER_RUN=10`, kod tavanı 25; CLI `python -m app.ingestion --providers house_fd_pdf --limit N` (yalnızca düşürür). Zamanlama 360 dk / bayatlık 72 sa: 10 PDF × ≥2 sn ≈ 20 sn/çalıştırma, günde ~40 istek; ~1,5 yeni PTR/gün + birikim.
- Bağımlılık: `pypdf==7.2.0` (saf Python, bağımlılığı yok, BSD-3-Clause). Neden: metin çıkarma için en küçük seçenek; `pdfminer`/`pdfplumber` daha büyük, PyMuPDF AGPL ve C eklentili.
- Testler: `backend/tests/ingestion/test_house_ptr_pdf.py` (kurgusal DEMO metin, üretilmiş boş PDF, ağ yok; 23 test). Güncellenen eski testler: adaptör listesi ve zamanlama tablosu. Tam paket kök `.venv`: **843 geçti, 0 başarısız, 7 seçilmedi** (1 önceden var olan Starlette deprecation uyarısı).
- **Canlı çalıştırma (kurul onaylı, bir kez, 5 PDF, ≥2 sn):** gerçek adaptörle; DB yedeği `C:\Users\Alf\HaberTakip-backups\haber_takip.pre-M5.3.20261127-222728.db`. Biçim tespiti 5/5 doğru, ama ilk parser sürümü (pypdf "layout" modu) 0 satır çıkardı. PDF'ler yalnızca görev geçici dizininde tutulup ayrıştırıcı bunlarla ağsız düzeltildi, DB son sürümle **ağsız** yeniden işlendi, ardından dosyalar silindi. Sonuç:

  | DocID | Biçim | parse_status | Satır |
  |---|---|---|---|
  | 20035776 | electronic_pdf | parsed | 169 |
  | 20036875 | electronic_pdf | parsed | 12 |
  | 20036908 | electronic_pdf | parsed | 12 |
  | 20036848 | electronic_pdf | parsed | 1 |
  | 9116403 | scanned_pdf | needs_manual_review | 0 |

- **Elle karşılaştırma:** 20036875 resmî PDF görüntüsüyle satır satır (12/12: sahip, varlık, sembol, tür, iki tarih, tutar, alt hesap, açıklama) → **uyuşmazlık yok**. 20036908 ayrıştırılan satırlar metinle kontrol edildi. 4 belgede satır sayısı bağımsız "Filing Status" sayımıyla eşleşti (169/12/12/1). Tutar etiketlerinin hepsi resmî kümeyle eşleşti; sembolsüz 2 satır (tahvil, `[GS]`/`[CS]`) sembolsüz bırakıldı.
- **Sınırlamalar:** bildirimler gecikmeli ve eksik olabilir, kişinin gerçek zamanlı portföyü değildir, yatırım sinyali değildir. Taranmış PDF = elle kontrol (OCR yok). Boş sahip sütunu = `self` çıkarımıdır. Çok satırlı açıklama düz metinde ayrılamaz: risk görülen satır kaydedilmez (elle kontrol). "Cap. Gains" dolu biçimi, `E` ve "Over …" etiketleri canlıda görülmedi. Değişiklik (amendment) PTR'leri ayrıca ele alınmıyor. Arayüz yok (M5.4).
- **Sonraki adım:** M5.4 — Kongre işlemleri arayüzü (tarih ayrımı, aralık etiketi, uyarı metinleri, elle kontrol işaretleri).

## M4 kapanış doğrulaması (HABA-18, 2026-11-27)

- Birleşik çalışma ağacında (M4.1+M4.2+M4.3, commit edilmemiş) kontroller CEO tarafından yeniden çalıştırıldı: backend tam paket **805 geçti, 0 başarısız, 7 seçilmedi** (1 önceden var olan deprecation uyarısı); `vitest` **76 geçti**; `tsc -b`, `vite build` başarılı; `oxlint` çıkış kodu 0.
- `--due` komutu gerçek DB/ağa karşı çalıştırılmadı; Görev Zamanlayıcı kaydı yapılmadı (kurul kuracak).

## M4.3 — Zamanlanmış toplama komutu (HABA-21, 2026-11-27)

- **Komut:** `python -m app.ingestion --due` (`--force` ile birlikte kullanılamaz; `--providers` ile alt küme seçilebilir). `runner.run_due`: yapılandırılmamış kaynak `disabled`; son **gerçek denemesi** (başarılı veya hatalı) `SCHEDULE` aralığı içinde olan kaynak `not_due` — hatalı kaynak her tikte yeniden denenmez. Tam aralıkta kaynak zamanı gelmiş sayılır. Çalışan kaynakların sonucu `ingestion_runs`'a yazılır (M4.2 durum kaydı); `disabled`/`not_due` **yazılmaz** (15 dk'lık zamanlayıcı tabloyu şişirmesin). Bir kaynağın hatası diğerlerini durdurmaz; hata varsa çıkış kodu 1, yoksa 0; son satırda Türkçe özet. GNews varsayılan kapalı kalır.
- **README:** elle çalıştırma + Windows Görev Zamanlayıcı için örnek `schtasks` (kök `.venv`); görev **kaydedilmedi**. `.gitignore`'a `*.log` eklendi (örnek komut `backend/ingest.log`'a yazar).
- **Kontroller (kök `.venv`):** backend tam paket **805 geçti, 0 başarısız, 7 seçilmedi** (4 yeni test, `tests/ingestion/test_scheduled_run.py`, yalnızca sahte adaptörler). Frontend değişmedi. Şema değişikliği yok.
- **Bilinen sınırlar:** üst üste binen iki çalıştırmaya karşı kilit yok (Görev Zamanlayıcı varsayılanı yeni örneği başlatmaz); `partial` bir kaynak aralık boyunca yeniden denenmez; elle `run_all` hâlâ yalnızca son `ok` çalışmaya bakar (önceki davranış).

## M4.2 — Kaynak güncellik durumu, API alanları ve Türkçe uyarı (HABA-20, 2026-11-27)

- **Tek yapılandırma:** `backend/app/ingestion/schedule.py::SCHEDULE` (asgari aralık dk + bayat eşiği saat), değerler `docs/DATA_SOURCES.md` "M4.1" tablosuyla birebir; bir test bunu sabitler. Adaptörlerdeki `min_run_interval_minutes` sabitleri silindi, `SourceAdapter` artık değeri buradan okur. **Davranış değişikliği:** aralıklar uzadı (ör. SEC 15→60 dk, EIA 60→360 dk, GNews 60→360 dk); `--force` yine aşar.
- **Durum kuralı** (`schedule.freshness`, modül başında belgelendi): kapalı → `disabled`; son gerçek deneme hata → `failing`; hiç `ok/partial` yok → `never_run`; son başarılı toplamadan bu yana süre eşiği **aşarsa** `stale` (tam eşikte `fresh`); eşiksiz kaynaklar (`alpha_vantage`, `gdelt`) bayat sayılmaz. `skipped_recent`/`disabled` deneme sayılmaz. Saatler UTC; naive değerler UTC kabul edilir, aware değerler UTC'ye çevrilir.
- **API:** mevcut `GET /api/sources/status` yanıtına `freshness`, `stale_after_hours`, `last_success_at`, `last_error_at`, `last_error_message` eklendi (geriye uyumlu). Değerler `ingestion_runs` tablosundan türetilir; **şema değişikliği / yeni kolon yok**. Hata mesajı runner'da zaten maskeleniyor. `now` sorgu parametresi yalnızca test/tekrar üretilebilirlik içindir.
- **Arayüz:** Kaynaklar panelinde bayat/hatalı/hiç çalışmamış kaynak için Türkçe uyarı, özet satırında uyarı sayısı; panelde "zamanlar sisteme son alınma zamanıdır, yayım tarihi değildir" notu.
- **Kontroller (kök `.venv`):** backend tam paket **801 geçti, 0 başarısız, 7 seçilmedi** (11 yeni test; `test_runner.py::test_min_interval_protects_quota_unless_forced` yeni 60 dk aralığa göre güncellendi). Frontend: `vitest` **76 geçti**, `tsc -b` ve `vite build` başarılı, `oxlint` çıkış kodu 0.
- **Bilinen sınırlar:** zamanlanmış toplama yok (M4.3); `official_rss` alt akışları için ayrı uyarı yok (sağlayıcı düzeyi, `partial` olarak görünür); uyarı yalnızca panel açıldığında okunur, özet satırında sayı görünür.

## M4 sağlamlaştırma 1. dalga — test temeli ve belgeler (2026-11-27)

**Test temeli (HABA-6):** `backend/tests/conftest.py` `session_factory` bellek içi SQLite'ı `StaticPool` ile kuruyordu; tüm test oturumları tek `sqlite3` bağlantısını paylaşıyor, TestClient bu bağlantıyı ayrı iş parçacığından kullanıyordu. Artık her test `tmp_path` içinde dosya SQLite ve `app.db.make_engine` kullanıyor; regresyon testi `test_core.py::test_test_sessions_get_their_own_dbapi_connection`. Uygulama kodu değişmedi.

**Ölçülen sonuçlar (2026-11-27, düzeltmeden sonra):**
- Backend tam paketi (`pytest.ini` varsayılanları): **778 geçti, 0 başarısız, 7 seçilmedi**, 45,7 sn (777 + 1 yeni regresyon testi). Düzeltmeden önce aynı makinede: 777 geçti / 7 seçilmedi, 14,4 sn.
- Hedefli `test_gnews.py` + `test_runner.py` + `test_analysis_m34.py`: **78 geçti**.
- Frontend: `vitest run` **71 geçti (9 dosya)**; `tsc -b` ve `vite build` başarılı; `oxlint` 0 hata, **1 uyarı** (`src/App.tsx:8`, önceden var).
- Ortam: Python 3.14.2, fastapi 0.143.0, starlette 1.7.0, httpx 0.28.1, anyio 4.15.1, SQLAlchemy 2.1.4, pytest 9.1.1.

**737 / 777 farkı:** iki sayı da kayıtlıdır ve silinmedi; farklı koşulara aittir. 737, M4 kaynak güncelliği göstergesi koşusudur (2026-11-17, aşağıdaki "olay bazında kaynak güncelliği" ve M3.9 bölümleri); 777, GNews adaptörü ve testleri eklendikten sonraki koşudur (aşağıdaki GNews bölümü; o testler o koşuya dahildir). Kayıtlarda iki koşunun saat sırası yok; aradaki 40 testin tamamının GNews/izin testlerinden geldiği doğrulanmadı. Güncel referans: yukarıdaki 778.

**Bilinen sınırlar:** Denetçi ortamındaki GNews test takılması bu makinede düzeltmeden önce de **yeniden üretilemedi**; düzeltilen hata yalnızca testteki kanıtlanmış paylaşım hatasıdır. Bağımlılıklar sabitlenmemiş (`>=`). Tam paket süresi 14 → 46 sn. `test_core.py`'deki `client` fixture'ı hâlâ `StaticPool` kullanıyor (eşzamanlı paylaşım yok).

**Belgeler (HABA-7):** README "yalnızca DEMO" ifadesi gerçek kaynak durumuyla değiştirildi; ROADMAP'te SEC/EIA canlı doğrulama, GNews/NewsAPI/NYT durumu ve test sayıları güncellendi. Kod değişikliği yok.

## M4 2. dalga — bağımlılık kilidi (HABA-10, 2026-11-27)

- Proje kökündeki `.venv`, Python **3.14.2** ile `--clear` yapılarak yeniden oluşturuldu ve `backend/requirements.txt`'ten kuruldu. `backend/requirements.lock` dosyası `pip freeze --exclude pip` çıktısıdır (30 paket; ör. fastapi 0.165.0, starlette 1.10.0, SQLAlchemy 2.1.9, httpx 0.29.0, pytest 9.2.0). `requirements.txt` değişmedi ve yeni bağımlılık eklenmedi.
- Neden 3.14: belgelenen ajan ortamı (yukarıda) 3.14.2 sürümüdür ve `py` başlatıcısının varsayılanı da odur. Kurulun 3.13 + fastapi 0.116 koşusu bir venv'de değil, sistem Python 3.13'ün global paketleriyle yapılmıştı (orada pytest 7.4.3 kurulu; bu, `requirements.txt`'teki `pytest>=8.0` şartını karşılamıyor). Yani o ortam `requirements.txt`'ten kurulmamıştı.
- Bu .venv ile backend tam paketi: **778 geçti, 0 başarısız, 7 seçilmedi**, 40,3 sn (pytest süresi). Yeni uyarı: starlette 1.10 `StarletteDeprecationWarning` (TestClient için `httpx2` öneriyor); bu yalnızca bir uyarı, test başarısızlığı değil. Yeni bağımlılık yasağı nedeniyle eklenmedi.
- Kilit dosyasının yeniden üretilebildiği doğrulandı: geçici bir 3.14 venv'e lock dosyasından kurulum yapıldı, `pip freeze` çıktısı .venv ile birebir aynı çıktı (0 fark).
- Sınırlar: Kilit dosyası yalnızca Windows ve Python 3.14 ile doğrulandı. Hash sabitlemesi yok. `backend/.venv` (eski, 3.14.2, fastapi 0.143) o aşamada bırakıldı; HABA-17'de silindi.

## M4 3. dalga — tek venv (HABA-17, 2026-11-27)

- Tek geliştirme ortamı proje kökündeki `.venv` (Python 3.14.2, `backend/requirements.lock`'tan). README kurulum/test/ingestion komutları buna göre sadeleştirildi (`backend` içinden `..\.venv\Scripts\python`). Kod değişikliği yok.
- Kök `.venv` `pip freeze --exclude pip` ile kilit dosyası arasında **0 fark**.
- `backend/.venv` silindi (`git ls-files backend/.venv` boştu; yeniden oluşturulabilir). Başka klasör silinmedi.
- **Son kontroller (tüm 3. dalga, kök `.venv`):** backend tam paketi **790 geçti, 0 başarısız, 7 seçilmedi**, 51,0 sn (pytest), 1 uyarı. Frontend: `vitest run` **73 geçti (10 dosya)**, 12,2 sn; `tsc -b` başarılı (6,8 sn); `vite build` başarılı (4,6 sn); `oxlint` çıkış 0, tanı çıktısı yok (1. dalgadaki `App.tsx:8` uyarısı artık görünmüyor). Yeni başarısızlık yok.
- **Bilinen sınır (kurul kararıyla kabul):** starlette 1.10 `StarletteDeprecationWarning` (TestClient `httpx2` öneriyor); `httpx2` eklenmedi, önceden var olan uyarıdır.

## M4 3. dalga — mevcut toplayıcı kayıtlarını yeniden sınıflandırma (HABA-16, 2026-11-27)

- `python -m app.ingestion.reclassify --source-types [--db PATH] [--apply]`: `gnews` kayıtlarının `source_type` alanını `aggregated_source_type(url)` ile yeniden hesaplar, değişen kayıtların olaylarında doğrulama durumu/gerekçesini mevcut `verify` ile günceller. Varsayılan kuru çalıştırma (rollback); `--apply` tek transaction. Testler: `tests/ingestion/test_reclassify.py` (+2).
- Gerçek DB (`backend/haber_takip.db`) kuru çalıştırma: **0 kaynak, 0 olay** değişecek (7 `gnews` kaydının hiçbirinde bülten dağıtıcısı URL'si yok); dosya hash'i değişmedi. Yazma modu gerçek DB'de çalıştırılmadı.
- Backend tam paketi (`backend/.venv`): **790 geçti, 7 seçilmedi**, 40,2 sn.
- Sınırlar: Finnhub kayıtları kapsam dışı (URL yönlendirme, `news_aggregated` kalır); `published_at` gibi diğer olay alanları yeniden hesaplanmaz.

## M4 3. dalga — bülten dağıtıcısı etiketi (HABA-15, 2026-11-27)

- `frontend/src/labels.ts`: `press_release_wire` → "Basın bülteni dağıtıcısı (şirket açıklaması)"; `SOURCE_TYPE_HINTS` ile "bağımsız teyit sayılmaz" açıklaması, `EventDetail`/`AnalysisPanel` kaynak türü rozetinde `title` ipucu. Test: `labels.test.ts`.
- Sınır: ipucu yalnızca fareyle görünür (dokunmatikte görünmez); ana mesaj etiket metninde.

## M4-1c — Bağımsız editoryal kaynak araştırması (2026-11-27, yalnızca belge)

- AP, Reuters, NYT, NewsAPI.org, Marketaux, NewsAPI.ai incelendi (ayrıntı: `docs/DATA_SOURCES.md` → "M4-1c"). **Bağımsız editoryal haber açığı kapanmadı:** ajans (AP/Reuters) içeriği yalnızca ücretli lisansla; ücretsiz adayların hepsi toplayıcı (`news_aggregated`). NYT şartları okunamadı.
- GNews kayıtlı verisi (10 ham kayıt): `publishedAt` 12 saat gecikmeyle tutarlı; 2/10 kayıt PR Newswire basın bülteni dağıtımı; ajans kopyası için veri yetersiz.
- Kod değişikliği yok. Kurul kararı bekleyen 4 madde aynı bölümde.

## M4 — GNews isteğe bağlı haber toplayıcısı (2026-11-17)

- `backend/app/ingestion/gnews.py`: mevcut `SourceAdapter` + `HttpClient` + runner deseniyle; **varsayılan KAPALI** (`GNEWS_ENABLED=false`), anahtar `GNEWS_API_KEY` (yalnızca backend ortamı), **yalnızca `X-Api-Key` başlığında**. Otomatik çalıştırma yok.
- **Ücretsiz plan koşulları:** kişisel/ticari olmayan kullanım; 100 istek/gün; saniyede 1 istek; istek başına en çok 10 makale; **12 saat gecikme**; son 30 gün. Uygulama: istek başına 10, çalıştırma başına en çok `GNEWS_MAX_REQUESTS` (varsayılan 3, tavan 10) istek, ≥1,1 sn aralık, yeniden deneme yok, 60 dk çalıştırma aralığı.
- Yalnızca başlık, URL, özgün yayıncı adı ve `publishedAt` kullanılır; `description`/`content`/görsel saklanmaz. Kaynak türü `news_aggregated` (bağımsız teyit sayılmaz); şirket yalnızca başlıkta anılıyorsa bağlanır; yayıncı adı yoksa bağlanmaz.
- **`GNEWS_ENABLED` varsayılanı hâlâ `false`;** GNews kodda veya `.env.example`'da açılmadı.
- **Tek canlı istek (2026-11-17, kullanıcı onayıyla):** HTTP 200, 10 makale, 9 yayıncı, gerekli alanlar 10/10, en yeni makale ~12,1 saat önce. **Yayın zamanının doğruluğu ve tekrarlı ajans kopyaları henüz bağımsız doğrulanmadı.**
- **Bir başarılı canlı ingestion koşusu (NVDA):** 10 ham kayıt alındı; **7'si olaya dönüştü**, **3'ü atlandı** (başlık NVDA'yı anmadığı için şirket eşleşmesi belirsiz). Kaynak türü `news_aggregated`, doğrulama durumu **`single_source`**. GNews toplayıcıdır; **bağımsız editoryal haber kaynağı açığını kapatmaz.**
- **AI izin kaydı:** `gnews` = `external_ai="unverified"`, `local_ok=True`. GNews şartları ücretsiz planı kişisel/ticari olmayan kullanım olarak tanımlar ama yerel AI ile işlemeyi ayrıca ele almaz; `local_ok=True` **hukuki olarak doğrulanmış bir izin değil**, uygulamanın yalnızca kişisel ve yerel kullanım için benimsediği bir **politika yorumudur**. Harici AI durumu `unverified` kalır; GNews kaynakları harici sağlayıcıya gönderilmez.
- **Yerel analiz denemesi:** Event 51 için `qwen3:8b` (yerel Ollama) ile bir analiz üretildi. Bu yalnızca **başlık/üst veriye dayalı tek bir denemedir** (makale gövdesi saklanmaz); etiketlenmedi ve **kalite metriği olarak sayılmaz**.
- **Testler (Codex çalıştırdı):** GNews + runner testleri (`tests/ingestion/test_gnews.py`, `test_runner.py`) **51 geçti**; `tests/test_analysis_m34.py` **27 geçti** (GNews izin testleri dahil); backend tam paketi **777 geçti, 7 seçilmedi (deselected)**; bir Starlette/httpx deprecation uyarısı vardı.

## M4 — olay bazında kaynak güncelliği göstergesi (2026-11-17)

- **Gösterge:** her olay için "Kaynağın son alınma zamanı" (olay listesi ve ayrıntı sayfası). API alanı: `EventSummary.source_last_ingested_at` (haftalık rapor ve ayrıntı da bunu taşır).
- **Hesaplandığı alan:** yalnızca bağlı `SourceArticle.ingested_at` değerlerinin **en yenisi** (`backend/app/presentation.py::event_summary`). Yayın tarihi (`published_at`) ve olay tarihi (`event_date`) bundan hesaplanmaz ve ayrı alanlar olarak kalır; alınma zamanı yayın tarihi yerine kullanılmaz. Olayın kaynağı yoksa alan `null` döner, arayüz boş (—) gösterir; tahmini tarih üretilmez.
- Veritabanına yazma ve göç yok; harici kaynak, ağ veya model çağrısı yok.
- **Testler (Codex çalıştırdı, 2026-11-17):** `backend/tests/test_source_freshness.py` (API) ve `frontend/src/freshness.test.tsx` (arayüz) yazıldı. Backend tam paketi: **737 geçti, 7 seçilmedi (deselected)**, bir Starlette/httpx deprecation uyarısı. Frontend Vitest: **71 geçti (9 test dosyası)**. `npx tsc -b --pretty false`: **başarılı**. **Vite build ve lint çalıştırılmadı; geçtikleri iddia edilmez.**

## M3.9 durumu (2026-11-17) — kapalı kalıplı etki cümlesi (deneysel), Ollama-7 istemi

**Yapılanlar**
- Şema sürümü 3, istem sürümü `ollama-7`: `Interpretation`'a `effect_target`, `effect_direction` (`increase`/`decrease`/`change`/`unclear`/boş) ve `composed` alanları eklendi (varsayılanlı; eski kayıtlar geriye dönük uyumlu, veritabanı göçü yok). Model bu iki alanı da döndürür; ayrıştırıcı tanınmayan yönü boş yapar.
- **Composer** (`backend/app/analysis/compose.py`): hedef doğrulanmış kaynak alıntısının İÇİNDE geçiyorsa ve yön `change` ise "…etkilenebilir; etkinin yönü belirsiz" kalıbını KOD kurar. Yönlü `increase`/`decrease` üretimi kapalıdır (yön fiili–hedef bağı kodla doğrulanamıyor). Yalnızca olay üst verisindeki ad (ülke/sektör/şirket) cümle kurmaya yetmez. Hedef gösteriminde anlamlı ad eki noktası korunur (`Corp.`, `A.Ş.`).
- **Bayrak:** `ANALYSIS_COMPOSE_ENABLED` (`Settings.analysis_compose_enabled`), **varsayılan kapalı**. Kapalıyken `service.py` modelin özgün yorum metnini aynen saklar ve `composed=False` yazar. Cache anahtarı (`input_hash`) YALNIZCA composer açıkken ayrışır; kapalıyken değişmez.
- **Composer deneyseldir ve kapalı kalmalıdır.** Örnek incelemesinde (11 yorum) composed cümlelerin yarısı bilgisiz ya da ilişkisi desteklenmiyordu; **alıntıda hedefin geçmesi, kaynağın o hedefin etkileneceğini desteklediğini tek başına kanıtlamaz.** Doğrulanamayan her durumda model metni aynen kalır ve bazı E6 dil hataları devam edebilir.

**Ollama-7 kayıtları (yerel `qwen3:8b`, 32 model çağrısı, DB kopyası)**
- `docs/eval/v3_ollama7/`: ham çıktılar (yalnızca `outputs.json`, `heldout_outputs.json`, `eval_set.json`). `docs/eval/v3_ollama7_postfix/`: composer düzeltmeleriyle yeniden denetim (composed 11 → 4). **`docs/eval/v3_ollama7_no_compose/`: kayıtlı Ollama-7 taslaklarının, composer KAPALI iken model çağrısı olmadan yeniden denetlenmiş görünümüdür; etiket ve metrik içermez.** Bu görünümde 24 ana ve 8 held-out olay için composer kapalıdır (composed 0); `postfix` sürümüne göre çıkarma kararları ve nihai yorum sayıları DEĞİŞMEMİŞTİR (ana 23 nihai / 54 çıkarılan, held-out 9 / 16). Önceki klasörlerin dosyaları değiştirilmedi.
- **Ollama-6 → Ollama-7, ana set:** nihai yorum **34 → 23**, çıkarılan ifade **41 → 54** (yorum 39 → 50, izleme 2 → 4); taslak yorum sayısı aynı (73). Çıkarma kodlarının net farkı: language +6, evidence +5, intent +2, concept −2, unhedged +1, process +1 (toplam +13). Held-out: çıkarılan 16 → 16, nihai yorum 8 → 9. **Bu fark bire bir eşleşen 13 kayıt değildir:** taslak metinlerinin neredeyse tamamı değişti (ana sette yeni taslaklardan yalnızca 1/72'si eski bir taslakla aynı) ve neden tek koşuyla ayrıştırılamaz; istem/ek alanlar ile model değişkenliği ayrıştırılamadığı için bunu kesin bir prompt kaynaklı regresyon olarak sunmuyoruz.
- **Yeni Ollama-7 çıktıları henüz etiketlenmedi; performans metriği yoktur** (E5/E6 dâhil). Mevcut `v3` etiket/metrikleri ollama-6 içindir.

**Testler (kanıt, dürüst kayıt)**
- `tests/test_m39_compose.py`: **39 geçti**. `tests/test_m38_guards.py`: **134 geçti**. Analiz cache testleri: **3 geçti**.
- `tests/test_analysis.py` API akışı, hedefli koşuda TestClient'ın Windows asyncio self-pipe başlatmasında **takılmıştı; o koşuda tamamlanmış sonuç yoktu**.
- **Tam backend paketi sonradan çalıştırıldı (M4 sonrası, Codex): 737 geçti, 7 seçilmedi; bir Starlette/httpx deprecation uyarısı.** Bu koşu M3.9 bayrak değişikliklerini ve M4 testlerini kapsar.

**Açık işler:** (1) Ollama-7 çıktılarının etiketlenmesi (bağımsız insan incelemesi tercih edilir) ve E5/E6 ölçümü; (2) Ollama-7 istem değişikliğinin çıkarma artışına etkisinin ayrıştırılması (tek koşu yetmez); (3) composer'ın açılma kararı (etiketleme sonrası; daha dar koşul gerekebilir); (4) ~~tam backend paketinin yeniden çalıştırılması~~ **tamamlandı** (737 geçti, bkz. yukarıdaki Testler); (5) M3.8'den kalan açıklar (bağımsız insan incelemesi, Ollama model konumu onayı, ikinci model onayı, haftalık rapora bağlama YOK).

## M3.8 sonuçları (2026-10-17) — koruma iyileştirmeleri, insan incelemesi hazırlığı, Ollama konum teşhisi

Tam rapor: **`docs/eval/v3/M3.8_report.md`** (ölçümler `guard_report.md`, `metrics.md`, ilk geçiş `*_as_run.*`, bağımsız inceleme `human_review_M3.8.md` ve M3.7 için `docs/eval/v2/human_review_M3.7.md`). Betikler: `backend/scripts/m38_*.py`, `eval_guards.py`, `eval_quality_v3.py`.

> **Ek (2026-10-24):** `inference` denetimi «gösteriyor olabilir» biçimini artık engellemiyor (yalnız olay 42 / Ollama değişti: yanlış pozitif 3→2; E5 nihai ifade 11→12). Ayrıntı ve eski sonuçlar: `M3.8_report.md` sonundaki ek ve `docs/eval/v3/arsiv_inference_olabilir_oncesi/`. Bağımsız insan incelemesi hâlâ yapılmadı.

**Yapılanlar:** (1) her yorumun alıntısının geldiği kaynak kodla bulunur/saklanır (`evidence_ref`) ve kavram doğrulaması yalnızca o kaynağa karşı yapılır; (2) anlamsal çıkarım: süreç-etkisi (dava/soruşturma…), kesin çıkarım fiilleri, amaç kalıpları, uydurma «beklentilerin üzerinde», `-dığı için` nedeni; (3) başlıkla sınırlı analiz: içerik iddiası çıkarılır, model yorumları `speculative`, arayüzde «Haber gövdesi yok» ve «Başlıktan çıkarım — spekülatif»; (4) bilinmeyen/karşı argüman kodla ve «incelenen kaynaklarda» kapsamıyla; (5) finans terimleri: bilinmeyen terimde İngilizce korunur, bilinen yanlış çeviriler engellenir; (6) yanlış pozitifler: `sonrası`/`sonucunda` otomatik neden değil, ülke adı çevirisi serbest, finansal *performans*, olayın sektör/ülke/şirket adları.

| Ölçü (aynı 24 olay, aynı tanımlar) | v1 | v2 | v3 ilk geçiş | v3 düzeltilmiş koruma* |
|---|---|---|---|---|
| Ciddi hata (E1–E4, E8) | 26 | 2 (M3.8 incelemesine göre ≥4) | **3** (hepsi DEMO) | 0 |
| E6 bozuk Türkçe | 17 | 19 | 11 | 10 |
| Hatasız olay | 2/24 | 9/24 | 10/24 | 12/24 |
| Model yorumu / yorumsuz olay | 62 / - | 37 / 8 | 32 / 7 | 33 / 8 |

\* Düzeltmeler v3 sonuçları görüldükten SONRA, aynı ham çıktılar model çağrılmadan yeniden denetlenerek ölçüldü → bağımsız doğrulama değildir.

**Koruma ölçümü (yeni model çıktıları, 67 hatalı / 124 doğru ifade):** ilk geçiş TP 52 / FN 15 / FP 9 (yakalama %78, aşırı silme %7,3); düzeltilmiş TP 55 / FN 12 / FP 3 (%82 / %2,4). M3.7'nin kendi çıktılarında (iyimser): M3.7 korumasıyla 57/18/9 → M3.8 ile 74/1/2. Ayrıntı: koruma ailesi bazında `guard_report.md`.

**Kalan hatalar:** 9 bozuk Türkçe ifade (kalıbı yok) ve 3 kaynakta olmayan özgü iddia (G1) geçiyor; SEC 8-K olaylarında içeriksiz şablon cümleler (E5). Çıktı deterministik değil (ham metin 2/6). Gerçek bağımsız haber yok; gerçek olaylar 19 (tek kaynaklı), DEMO 5, kontrol 6/6 reddedildi.

**Ollama konumu (salt okunur teşhis):** tepsi sunucusu `OLLAMA_MODELS=C:\Users\Alf\.ollama\models` ile açılıyor çünkü Ollama uygulamasının kendi ayarı (`db.sqlite` → `settings.models`) kullanıcı ortam değişkeni `D:\OllamaModels`'i geçersiz kılıyor. `D:\OllamaModels` bütün (6 blob boyutları manifestle eşit, ana blob SHA-256 eşleşiyor). En düşük riskli çözüm: uygulama ayarında Model location = `D:\OllamaModels` (onay bekliyor; hiçbir ayar/dosya değiştirilmedi).

**Testler (çalıştırıldı):** backend 644 geçti / 7 seçilmedi, 0 başarısız, 0 xfail; `-m local_model` 1 geçti (geçici sunucu 127.0.0.1:11435, sonra kapatıldı); frontend 65 geçti; tsc/build temiz; lint yalnızca önceden var olan uyarı. Gerçek DB değişmedi (SHA aynı). İkinci model indirilmedi.

**Karar sizde:** (1) bağımsız insan incelemesi (`human_review_M3.7.md` ve `human_review_M3.8.md`); (2) Ollama model konumu için seçenek A; (3) kapalı kalıplı yorum üretimi; (4) ikinci model (indirme için ayrıca onay).

## M3.7 sonuçları (2026-10-16) — düzeltmeler ve yeniden değerlendirme

Tam rapor: **`docs/eval/v2/M3.7_report.md`** (metrikler `v2/metrics.md`, ham/çıkarılan/nihai `v2/outputs.json`, yan yana `v2/review_sheet.md`, etiketler `v2/review_labels.json`, görülmemiş 8 olay `v2/heldout_*.json`). v1 dosyaları (`docs/eval/*`) değişmedi; test kümesi v1 ile aynı SHA.

**Mimari:** model yalnızca `interpretations` (kaynaktan kelimesi kelimesine alıntı zorunlu, kodla doğrulanır) ve `watch_items` yazar; olgu, kaynak iddiası, bilinmeyen ve karşı argüman **kodla** üretilir (`analysis/deterministic.py`). Korumalar: ref → alıntı → dil/çekince yığma → sayı/ad → kavram sözlüğü (`concepts.py`) → niyet/neden işareti → katı çekince → tekrar. Prompt `ollama-5`.

| Ölçü (aynı tanımlar) | v1 | v2 |
|---|---|---|
| Ciddi hata (E1–E4, E8) | 26 | **2** (E4: DEMO #1, #3) |
| E1 / E2 / E3 / E8 | 15 / 0 / 0 / 5 | 0 / 0 / 0 / 0 |
| E6 bozuk Türkçe | 17 | **19** (kötüleşti) |
| Model yorum sayısı | 62 | 37 (8 olayda 0) |
| Hatasız olay | 2/24 | 9/24 |
| Koruma yanlış pozitifi | — | 3/43 (held-out: 5/22) |
| Tekrarlanabilirlik (3 koşu) | 1/6 | 1/6 (ham), 7/12 tekrar aynı |

**Hedef durumu: E4 = 0 hedefi BAŞARISIZ** (diğer hedefler karşılandı: uydurma ad/sayı 0, kaynaksız iddia 0, bilinmeyen=kesin 0, gerçek kişi suçlaması/tutuklama 0, atıflar 175/175, çelişki testi geçti, analiz dışı ret 6/6). Düzeltmeler aynı küme üzerinde geliştirildi (iyimser); küme küçük; inceleyen Claude; gerçek bağımsız haber yok. **Sonuç: model yalnızca taslak yardımcısı; daha geniş değerlendirmeye hazır değil; haftalık rapora bağlanmadı.**

**Testler (gerçekten çalıştırıldı):** backend 547 geçti / 7 seçilmedi (6 network + 1 local_model), 0 başarısız, 0 xfail; `-m local_model` 1 geçti (geçici Ollama 127.0.0.1:11435, sonra kapatıldı); frontend 62 geçti; `vite build` ok; lint yalnızca önceden var olan 1 uyarı. Eski şemaya yazılmış M3.5/M3.6 testleri şema değişimi nedeniyle yeniden yazıldı; M3.6'daki `xfail` çelişki testi gerçek teste çevrildi. Gerçek DB değişmedi.

**Açık / karar sizde:** (1) Ollama tepsi sunucusu `OLLAMA_MODELS=D:\OllamaModels` değişkenini görmüyor (C: yolunu kullanıyor; `ollama list` boş görünür) — ayar değiştirilmedi; (2) korumaları sürdürme (`yönelik`/`sonrası` kalıpları, alıntıdaki kaynağa bağlı kavram denetimi, ülke adı sözlüğü); (3) bağımsız insan incelemesi; (4) ikinci model (indirme onayı gerekir; **Gemma3:12b indirilmedi**).

## M3.6 sonuçları (2026-10-15) — Qwen3-8B kalite değerlendirmesi

Tam rapor: **`docs/eval/M3.6_report.md`** (metrikler `M3.6_metrics.md`, kaynak↔ifade yan yana `review_sheet.md`, etiketler `review_labels.json`, test kümesi `eval_set.json`, ham çıktılar `outputs.json`). Betik: `backend/scripts/eval_quality.py` (gerçek DB'yi reddeder, kopyayı SALT OKUNUR açar, hiçbir şey yazmaz).

**Gerçekten yapılanlar (gerçek yerel model):** 24 mevcut olay (10 şirket açıklaması, 7 resmî kurum, 2 SEC 8-K, 5 kurgusal DEMO) × {Qwen3-8B, mock}; 6 olayda tekrar koşusu; 6 analiz-dışı kayıt (EIA/belge) reddi. **Gerçek bağımsız haber olayı veritabanında yok**; haber/çelişki senaryoları yalnızca kurgusal DEMO ile denendi.
**İncelemeyi yapan Claude'dur, bağımsız insan değildir** (tek incelemeci, öznel; kullanıcı örnek kontrolü gerekir). Mock etiketleri kural tabanlıdır.

| Ölçü | Qwen3-8B | Mock |
|---|---|---|
| Analiz edilen / hatasız olay | 24/24 · 2/24 | 24/24 · 0/24 |
| Hatasız ifade oranı (232 / 269 ifade) | %74 (model katmanlarında %66) | %67 (hepsi şablon/E5) |
| Ciddi içerik hatası (E1–E4, E8) içermeyen olay | **9/24 (%38)** | 24/24 (içeriksiz) |
| Süre | medyan 16,5 sn, ort. 22,4 sn (2 aykırı: 86, 98 sn) | <1 ms |
| Hata türü | E1 15 · E4 6 · E5 7 · E6 17 · E7 14 · E8 5 · E2 0 · E3 0 | E5 85 · E7 3 |

Olgu ve kaynak-iddiası katmanları 0 hata (olgular koddan; atıflar 27/27 doğru; `verified=true` 0). Hata yorum (%40), karşı argüman (%43) ve bilinmeyen (%23) katmanlarında. Korumalar 14 ifade çıkardı (12 yerinde, 1 gerekçesi yanlış, **1 yanlış pozitif**), 3 çekincesiz yargı kaçtı; sayı koruması gerçek modelde hiç tetiklenmedi (yalnızca sentetik testle kanıtlı). **En ciddi bulgu:** #13'te gerçek bir kişi hakkında uydurma "tutuklanma" iddiası korumalardan geçti. Tekrarlanabilirlik: `temperature=0, seed=0` olduğu hâlde ham çıktı 6 olayın yalnızca **1'inde** birebir aynı.

**Karar/öneri:** Qwen3-8B mevcut kullanım (düğmeyle tetiklenen, etiketli taslak yorum yardımcısı; varsayılan mock; rapora bağlı değil) için **koşullu yeterli**; güvenilir analiz/haftalık rapor için **yeterli değil**. Öncelikli düzeltmeler (uygulanmadı): bilinmeyen gerekçelerini kodla yaz, karşı argümanları kaynak sınırlarına bağla, çekincesiz yargıyı tersine çevir (+`gösterir/içerir`), terim sözlüğü, çelişki bilgisini girdiye ekle, uydurma-eylem sınıfı için koruma, ardından aynı betikle yeniden ölç.

**Mock/sahte HTTP testleri (ayrı):** `tests/test_m36_failure_modes.py` — kaynak yok, çelişen kaynaklar, yalnızca başlık/tarihsiz/başlıksız, uydurma isim ve rakam, geçersiz/eksik JSON (12), Ollama kapalı/model yok (eski analiz korunur). Bu turda bulunup düzeltilen boşluk: zorunlu alanları eksik (`{}`) veya boş JSON "geçerli analiz" sayılıyordu; artık reddediliyor. Bilinen boşluk `xfail(strict)` ile kayıtlı: çelişki bilgisi modele girdi değil.
**Test sonuçları:** backend `pytest` **503 geçti, 1 beklenen xfail**, 7 işaretli test varsayılan çalışmaz (6 `network`, 1 `local_model`); frontend `vitest` **58 geçti**; `vite build` ve `oxlint` temiz (önceden var olan 1 uyarı). Gerçek yerel model koşuları ayrıdır (yukarıdaki 24 olay).
**Veritabanı:** gerçek DB'ye YAZILMADI (yedek `before_m36`; sayılar 47/53/42/18/1 öncesi = sonrası); değerlendirme kopya üzerinde, salt okunur bağlantıyla. Sunucu başlatılmadı; Ollama (kullanıcı kurulumu) çalışır durumda, 8000/5173'e dokunulmadı.

**Kararlar sizde:** (1) Yukarıdaki düzeltmelerin sırası/uygulanması ve yeniden ölçüm eşikleri. (2) İkinci model (Gemma3:12b) indirme onayı. (3) Örnek insan kontrolü: `review_sheet.md` ve `review_labels.json`'da katılmadığınız etiketler. (4) Ollama otomatik başlatma doğrulaması (Windows yeniden başlatma) hâlâ bekliyor.

## M3.5 sonuçları (2026-10-15) — yerel model

**Aşama 1 — Ollama başlatma (salt-okunur inceleme).** Ollama 0.40.4; `shell:startup\Ollama.lnk → ollama app.exe` (resmî otomatik başlatma) var; `OLLAMA_MODELS=D:\OllamaModels` kullanıcı değişkeni kalıcı. Tepsi uygulaması kurulumdaki ilk çalışmada sunucuyu **başarıyla** başlattı (GPU tespit edildi, `pull` yapıldı); 19:39'daki ikinci çalışmada sunucu hazır olmadı. Büyük olasılıkla benim hemen öncesinde zorla kapattığım ve "erişim engellendi" ile kapanmayan artık süreçten (PID 32664, sonra kendiliğinden kayboldu) kaynaklandı; **kanıtlanamadı** (kanıtlamak, çalışan sunucuyu kesmeyi gerektirir). Hiçbir süreç/ayar değiştirilmedi. Şu an sunucu elle başlatılmış `ollama serve` ile çalışıyor (PID 28788, yalnızca 127.0.0.1). **Yeniden başlatma sonrası güvenilirlik DOĞRULANMADI**: Windows yeniden başladıktan sonra `ollama list` ve `127.0.0.1:11434` kontrol edilmeli; çalışmazsa önerilen küçük düzeltme: oturum açılışında `ollama serve` çalıştıran kullanıcı düzeyi zamanlanmış görev (onayınızla).

**Aşama 2 — projeye bağlama (kod):**
- `analysis/providers/ollama.py`: `OllamaProvider` (`is_demo=False`, `external=False`). `base_url` yalnızca `http://127.0.0.1:<port>` (https, localhost, IPv6, başka IP/ana makine, kullanıcı bilgisi, yol/sorgu reddedilir → sağlayıcı oluşmaz); yönlendirme izlenmez; ortam vekil ayarları yok sayılır; yeniden deneme yok; `temperature=0`, `seed=0`, `think=false`, `num_ctx=4096`, JSON-şema (`format`) kısıtı (kaynak takma adları `enum` ile sınırlı).
- **Olgular modelden alınmaz:** `metadata_facts()` yayıncı/tarih/başlıktan KODLA üretir (mock ile aynı metin); modelin döndürdüğü olgu yok sayılır. (Gerçek çıktıda model, kurumun suçlamasını "olgu" olarak yazdığı için eklendi.)
- `guards.py` (mock hariç): kaynakta olmayan **sayı** → olgu/iddia/yorum/karşı argüman çıkarılır; kaynakta olmayan **özel isim** → olgu/iddia çıkarılır, yorum/karşı argümanda `ungrounded_terms` ile işaretlenir ve güven düşer; girdideki tam tarih/saat damgasını yinelemek serbest; **çekincesiz kesin yargı** ("…amaçlamaktadır", "…artıracaktır") yorumlardan çıkarılır. Hepsi sezgiseldir, halüsinasyonu azaltır, ortadan kaldırmaz.
- Servis: hata türleri (+`model_not_found`), başarısız çağrı önbelleğe yazılmaz, bağlama sığmayan girdi reddedilir (sessiz kırpma yok), `latest()` sağlayıcıya göre, `duration_seconds`.
- API: `?provider=mock|ollama` (varsayılan `ANALYSIS_PROVIDER=mock`), `GET /api/analysis/providers` (yalnızca model listesine bakar, analiz üretmez). Hata kodları: kota 429, kimlik/model-yok 503, erişilemez/geçersiz çıktı 502, yapılandırma hatası 503.
- İzin denetimi aynı: yerel işlemede Finnhub dahil kaynaklar kullanılabilir (veri makineden çıkmaz), harici sağlayıcıya hiçbir kaynak gidemez.
- Arayüz: sağlayıcı seçici (Mock DEMO ↔ Yerel model), seçili sağlayıcıya göre düğme ("Mock analiz oluştur (DEMO)" / "Yerel model: qwen3:8b ile analiz oluştur"), yüklenme durumu, hata mesajı, model/yerel etiketi, süre, "**Model çıktısı doğrulanmış gerçek değildir**" bandı, `kaynakta geçmeyen terimler` rozeti; sayfa açılışında analiz ÜRETİLMEZ.

**Testler — MOCK/sahte HTTP (ağsız):** backend `pytest` **484 geçti**, 7 seçilmedi (6 `network` + 1 `local_model`); frontend `vitest` **58 geçti**; `vite build` ve `oxlint` temiz (önceden var olan 1 uyarı). Kapsam: adres kilidi (16 geçersiz adres), istek biçimi, bozuk/şemaya uymayan çıktı (17 durum), zaman aşımı/bağlantı reddi/model yok/5xx, yeniden deneme yok, sayı ve özel isim koruması, damga serbestliği, çekincesiz yargı, olguların koddan gelmesi, önbellek/bayat/kaynak değişikliği, hata önbelleğe yazılmaz, bağlama sığmama, API kodları.
**Gerçek yerel model testleri (mock değil):** (a) `pytest -m local_model` — sentetik girdi, 1 geçti (57 sn, ilk yükleme dahil); yalnızca 127.0.0.1'e soket açıldığı doğrulandı. (b) DB KOPYASI üzerinde gerçek olaylarla (#46 Apple, #32 AMD, #18 FOMC, #20 Fed/AmEx) API üzerinden; (c) tarayıcıda (#44) arayüzden uçtan uca: yükleniyor durumu, banner, model adı, 18,7 sn. (d) var olmayan model adıyla gerçek Ollama 404'ü: `model_not_found`/503, sağlayıcı listesinde "kullanılamıyor".
**Ölçülen:** üretim 8–21 sn/analiz; `ollama ps` %100 GPU, 4096 bağlam, model 5,6 GB; GPU ayrılmış bellek model yüklüyken 10,7 GiB (başka uygulamalar dahil; boşta 2,4) → **VRAM payı dar (~1,3 GiB): bağlam artırılmadı, oyun/GPU yoğun uygulama aynı anda açıkken sorun çıkabilir.**

**Gerçek haberlerde gözlenen kalite sınırları (Qwen3-8B, yalnızca başlık+üst veri):**
- Türkçe anlaşılır ama kusurlu ("money laundering" → "para soyulması", "idari işlem", Anglisizmler, "Federal Reserve Board'nun").
- Yorumlar genel/şablona yakın; başlıkta olmayan içerik hakkında derin analiz yok (zaten gövde yok).
- İstem tek başına yetmedi: çekincesiz niyet iddiaları, İngilizce çıktı ve olguya iddia sızması **korumalar/kodla** düzeltildi. Model, kaynakta olmayan varlıkları (iPhone, Mac vb.) yorumlara katabiliyor → işaretleniyor ama doğrulanmış değil.
- `source_claims` çoğu zaman başlığın kendisini tekrar eder ("Başlığa göre" önekine uymayabilir).
- Aynı girdi için `seed=0`, `temperature=0` olsa da çıktı sürümler/donanım arası birebir tekrarlanabilir olmayabilir.
- Gerçek çıktılar yalnızca DB kopyasında üretildi; **gerçek veritabanına analiz yazılmadı.**

**Gerçek veritabanı (yedek: `before_m35`):** events 47 / source_articles 53 / raw_records 42 / ingestion_runs 18 / merge_suggestions 1 — işlem öncesi = sonrası; `event_analyses` tablosu gerçek DB'de henüz yok (sunucu ilk açıldığında `create_all` oluşturur). 8011/8012/5174 süreçlerim kapatıldı, geçici Vite yapılandırması silindi; 8000/5173'te dinleyen süreç yoktu, dokunulmadı. Ollama sunucusu (kullanıcı kurulumu) çalışır durumda bırakıldı, model GPU'dan boşaltıldı.

**Kararlar sizde:** (1) Ollama otomatik başlatma güvenilirliği: yeniden başlatma sonrası denemeniz ve gerekirse zamanlanmış görev onayı. (2) Varsayılan sağlayıcı `mock` kalsın mı, `ANALYSIS_PROVIDER=ollama` yapılsın mı? (3) Bağlam uzunluğu / ikinci model (Gemma3:12b veya Qwen3-14B) denemesi: VRAM payı dar. (4) Yerel model analizlerini haftalık rapora bağlamak (hâlâ yapılmadı; bağımsız haber kaynağı yok). (5) C:\Users\Alf\.ollama\models içinde bana ait olmayan ~16,5 GB eski veri.

## M3.4 sonuçları (2026-10-15)

**Gerçekten yapılanlar vs yalnızca mock:**

| İşlem | Durum |
|---|---|
| Finnhub **canlı istek** (NVDA, tek istek, ≤5 haber kırpıldı, retry yok) | ✅ **GERÇEK** — HTTP 200, 250 öğe döndü, şema doküman ile uyumlu, kota başlığı 60/59, anahtar loga/çıktıya yazılmadı, DB'ye yazılmadı |
| Finnhub ToS yeniden okuma (tarayıcı) | ✅ **GERÇEK** — türev sonuç dahil 3. taraf paylaşımı yazılı onaysız yasak |
| AI sağlayıcı karşılaştırması | 🟡 web arama özetleri (resmî sayfalar tam okunmadı; fiyat okunmadı) |
| Gerçek AI çağrısı / ücretli servis | ❌ **YAPILMADI** (bilinçli) |
| Analiz akışı, hata/kota/anahtar maskeleme, izin kaydı testleri | 🧪 **MOCK/sahte sağlayıcı**, ağ yok (testler dış ağa çıkışı engeller) |

**Finnhub canlı bulguları:** `limit` parametresi yok (250 öğe); `url` hep finnhub.io alan adında (yönlendirme; yayıncı bağlantısı değil, hedefi doğrulanmadı); `related=NVDA` haberlerin 4/5'inde başlık NVIDIA'yı anmıyor → adaptör artık şirketi yalnızca başlıkta adı geçiyorsa bağlar; URL'de token/anahtar varsa kayıt saklanmaz; 5 haberin 5'i Yahoo. `datetime` UNIX saniyesi ve tutarlı ama yayıncı sayfasıyla karşılaştırılmadı. **429 canlıda gözlenmedi** (yalnızca mock).
**Karar durumu:** *doğrulandı:* HTTP/şema/ücretsiz erişim/kota başlığı. *Başarısız/sınırlı:* orijinal bağlantı sağlamıyor, `related` güvenilmez. *Belirsiz:* haber saklama süresi, AI için ayrı madde (metinde yok). *Yasak (doğrulandı):* harici AI'ye gönderim.

**Hazırlık (kod):** `permissions.py` (kaynak başına `verified|unverified|prohibited` + kanıt URL'si + tarih; harici sağlayıcı için ek olarak `ANALYSIS_EXTERNAL_ENABLED` ikinci kilit; **şu an hiçbir kaynak harici AI için verified değil**, Finnhub = prohibited); `errors.py` (kota/kimlik/erişilemez/şema hatası sınıfları + `redact`); servis sağlayıcıyı **bir kez** çağırır, hata önbelleğe yazılmaz, API 429/503/502 döner, mesaj ve loglar maskelenir; `external` bayrağı ve DEMO ↔ "Yapay zekâ: sağlayıcı" etiketi ayrımı (arayüz + önbellek ayrı satır). Eski `*_AI_USE_CONFIRMED` bayrakları **kaldırıldı** (bayrak hukuki izin değildir). Ayrıntı ve karşılaştırma: `docs/AI_PROVIDERS.md`.

**Testler:** backend `pytest` **400 geçti**, 6 `network` seçilmedi (+28: sağlayıcı hataları, kota, geçersiz çıktı, anahtar maskeleme (istisna/log/HTTP/önbellek), izin kaydı tutarlılığı, kanıtsız verified reddi, ikinci kilit tek başına yetmez, Finnhub harici yasak/yerel serbest, kaynak değişikliği/bayat, kaynak çıkarma, DEMO↔gerçek ayrı önbellek, harici kilit 503, canlı bulgulara dayalı Finnhub regresyonları). Frontend `vitest` **47 geçti** (+3); `vite build` ve `oxlint` temiz (önceden var olan 1 uyarı). **Canlı ağ testi:** yalnızca yukarıdaki tek Finnhub isteği (betikle, pytest dışı). Tarayıcı doğrulaması bu turda yeni arayüz davranışı için yapılmadı (yalnızca vitest/DOM testleri).

**Gerçek veritabanı (yedek: `before_m34`):** events 47 / source_articles 53 / raw_records 42 / ingestion_runs 18 / merge_suggestions 1 — işlem öncesi = sonrası; hiçbir kayıt eklenmedi/silinmedi. 8000/5173 süreçlerine dokunulmadı.

**Sizden beklenen kararlar:** (1) Finnhub'ı düzenli çalıştırmak istiyor musunuz? (yalnızca kişisel kullanım; orijinal-bağlantı ve `related` sınırlamaları kabul edilebilir mi?) (2) Hangi AI yolu: yerel model mi, harici ücretli API mi? (3) Harici seçilirse hangi kaynaklar için şartları okuyup `verified` kaydı (kanıtla) yapacağız — şu an hiçbiri onaylı olmadığından harici sağlayıcıya gönderilecek kaynak yok. (4) Gerçek bir bağımsız haber kaynağı hâlâ yok (Finnhub toplayıcı, tek yayıncı kümesi).

## M3.3 sonuçları (2026-10-15)

**A. Finnhub canlı testi — M3.3'te YAPILMADI (anahtar yoktu); M3.4'te yapıldı, bkz. yukarısı.** `FINNHUB_API_KEY` tanımlı değil (yalnızca varlık kontrolü; değer görülmedi/yazdırılmadı) → hiçbir sağlayıcıya istek atılmadı; resmî doküman/ToS yeniden okunmadı. Yani gerçek yanıt şeması, ücretsiz planın haber erişimi ve kota davranışı hâlâ **doğrulanmadı**. **Sizden:** anahtarı yalnızca `backend/.env` içine `FINNHUB_API_KEY=` olarak ekleyin (sohbete yazmayın); haber verdiğinizde tek istekle (`NVDA`, ≤5 haber, yeniden deneme yok) test edilir.

**B. AI analiz altyapısı (gerçek AI, ücretli servis, anahtar YOK):**
- `backend/app/analysis/schema.py`: `facts` (kaynak üst verisinden olgu) · `source_claims` (yayıncıya atfedilen, `verified=false`) · `interpretations` (AI yorumu: neden önemli / etkilenenler / mekanizma / olumlu-olumsuz senaryo; güven yalnızca low|medium, kesin fiyat tahmini şema düzeyinde reddedilir) · `counterarguments` · `unknowns` · `watch_items`. İfadeler `S1…` takma adlarıyla analiz içindeki kaynak kopyasına bağlanır (DB kimliği değil → demo seed kimlikleri yenilese de bağlantılar korunur).
- `provider.py`: değiştirilebilir `AnalysisProvider` arayüzü; `mock.py`: ağ yok, deterministik, yorumlar `[ŞABLON]` önekli; olgu/tutar/tarih/alıntı uydurmaz. `routers/analysis.py`: `GET/POST /api/events/{id}/analysis`; sağlayıcı yalnızca ayardan (`ANALYSIS_PROVIDER`, şimdilik yalnızca `mock`; başkası → 503).
- `service.py` **kaynak denetimi (`ground`)**: geçerli kaynağa dayanmayan olgu/iddia/yorum/karşı argüman çıkarılır ve `unknowns`a "kaynağa dayandırılamadığı için çıkarıldı" olarak taşınır (tahmin sunulmaz); bağımsız teyit yoksa yorum güveni `low`a düşürülür; uygun kaynak yoksa sağlayıcı hiç çağrılmaz (422). Sistem notları (ör. "akış yalnızca güncelleme zamanı veriyor") yayıncıya atfedilmez.
- **Önbellek** (`event_analyses` tablosu): anahtar `(event_id, input_hash)`; hash = olay+kaynak içeriği + şema/sağlayıcı/model/prompt sürümü (DB kimliklerinden bağımsız). Kaydedilen: sağlayıcı, model, prompt/şema sürümü, kullanılan kaynak kimlikleri, destek düzeyi. Aynı girdi → model çağrılmaz; kaynaklar değişirse eski analiz **bayat** işaretlenir, yeniden üretim yeni sürüm olarak eklenir (eskisi korunur). Sayfa açılışında **otomatik üretim yok**.
- **Veri politikası** (`policy.py`, `DATA_SOURCES.md`): Finnhub ve Alpha Vantage kayıtları, şartlar net olmadığı için AI girdisine alınmaz (kullanıcı onay bayrağı olmadan); haber gövdesi hiç geçmez.
- **Arayüz** (`AnalysisPanel.tsx`): olay ayrıntısında "Detaylı analiz": DEMO rozeti + "gerçek yapay zekâ üretmedi" bandı, olgu / kaynak iddiası (doğrulanmadı) / AI yorumu / karşı argüman / bilinmeyenler / izlenecekler bölümleri, her ifadede `[S1]` kaynak bağlantısı, kaynak listesi, sağlayıcı-sürüm-destek düzeyi-çıkarılan ifade sayısı, politika nedeniyle hariç kaynaklar, bayat uyarısı. Belge/gösterge kayıtlarında bölüm yok.

**Testler (hepsi MOCK/ağsız; bu turda gerçek ağ testi yok):** backend `pytest` **372 geçti** (+14 analiz: şema katmanları, kaynaksız ifade çıkarma, önbellek/sürüm/bayat, kimlik yenilenmesine dayanıklılık, politika, API, 503, belge reddi, ağ erişimi koruması, demo kayıtlar); 6 `network` testi seçilmedi. Frontend `vitest` **44 geçti** (+7); `vite build` ve `oxlint` temiz (önceden var olan 1 uyarı). **Tarayıcı** (yerleşik, kopya DB `verify_copy` + 8011/5174): analiz üretimi, DEMO bandı, `[S1]` bağlantıları, bayat uyarısı ve yeniden üretim DOM düzeyinde doğrulandı; ekran görüntüsü alınmadı. Doğrulamada bir hata bulundu ve düzeltildi: sistem tarih notu yayıncıya iddia olarak atfediliyordu.

**Gerçek veritabanı (yedek: `before_m33`):** events 47 / source_articles 53 / raw_records 42 / ingestion_runs 18 / merge_suggestions 1 — işlem öncesi = sonrası. Mock analiz yalnızca kopya DB'ye yazıldı; gerçek DB'ye analiz yazılmadı. Yeni `event_analyses` tablosu sunucu ilk açıldığında `create_all` ile oluşur (mevcut tablolara dokunmaz). 8011/5174 süreçlerim kapatıldı, geçici Vite yapılandırması silindi; bu turda 8000/5173'te dinleyen süreç görünmüyordu (ben dokunmadım).

**Belirsiz kalan kullanım şartları:** Finnhub (haber saklama süresi, türev veri, AI kullanımı) · Alpha Vantage (AI/türev) · şirket RSS akışları (otomasyon izni; AMD/Google ToS okunamadı) · GDELT (canlı veri alınamadı) · ilerideki gerçek AI sağlayıcısının girdi saklama/eğitim politikası (henüz seçilmedi).

## M3.2 sonuçları (2026-10-13)

**Kaynak kararı:** *Guardian* ❌ (otomatik araç/veri toplama-madenciliği/AI yasağı, 24 saat saklama sınırı, logo zorunluluğu — ayrıntı `DATA_SOURCES.md`). *Finnhub* 🟡 (ücretsiz, kişisel kullanım, toplayıcı) — adaptör hazır, **anahtar yok → canlı HİÇ denenmedi**. NewsAPI/GNews/NYT değerlendirilmedi (o tarihte; sonra GNews M4'te varsayılan kapalı toplayıcı olarak eklendi, NewsAPI.org/NYT M4-1c'de yalnızca belge olarak incelendi). **Bağımsız editoryal haber kaynağı hâlâ çalışmıyor → AI analizi ve otomatik haftalık rapor başlatılmadı.**

**Kod/mock testleri (ağsız):** backend `pytest` **358 geçti**, 6 `network` testi seçilmedi; frontend `vitest` **37 geçti**; `vite build` başarılı; `oxlint`: önceden var olan 1 uyarı (App.tsx), yeni yok.
- Yeni: sınıflandırma (yanlış pozitifler, rutin kurallar, puan≠kategori), Finnhub adaptörü (22: header'da anahtar, alan eksikliği, `related` eşleşmesi, 429/401, idempotentlik, loglarda anahtar yok), yeniden sınıflandırma aracı, bağımsızlık/öneri kuralları, arayüz (konu rozeti, gerekçe, öneri bölümü).
- Kasıtlı davranış değişikliği: farklı aileden filing↔haber artık **otomatik birleşmez, öneri üretir** (M2.6 testleri buna göre güncellendi).

**Canlı ağ testleri:** bu turda **hiç sağlayıcı isteği atılmadı** (Finnhub: anahtar yok; SEC/EIA/AV/GDELT/RSS: yeni istek yok). Yalnızca resmî doküman/şart sayfaları tarayıcıyla okundu (Guardian, Finnhub).

**Gerçek veritabanı (yedekler: `before_m32`, `before_stale_cleanup`):**

| Tablo | Önce | Sonra |
|---|---|---|
| events | 47 | 47 |
| source_articles | 53 | 53 |
| raw_records | 42 | 42 |
| ingestion_runs | 18 | 18 |
| merge_suggestions | 1 | 1 (yeni öneri çıkmadı: canlıda bağımsız haber yok) |
| indicator_observations / revisions | 3 / 3 | 3 / 3 |
| events `kind` (event / document / indicator) | 42 / 2 / 3 | 41 / 3 / 3 |

36 `official_rss` olayı yeniden sınıflandırıldı (yalnızca `event_type`, `kind`, `classification_note`, puan alanları); 1 rutin seminer duyurusu belgeye geçti; 6 kayıttan eski sınıflandırıcının eklediği "Başlık kuralıyla sınıflandırıldı: …" cümlesi temizlendi (kaynağın kendi metnine dokunulmadı). Hiçbir kayıt silinmedi; SEC/EIA/revizyon/demo kayıtları değişmedi. Araç: `python -m app.ingestion.reclassify` (varsayılan kuru çalıştırma, `--apply`).
- Puan değişimi örneği: AMD→World Labs satın alması 62.5 → 33.5 (başlıkta tutar yok; önceki puan kategori ön değerinden geliyordu). Bu, "puan ≠ kategori" kuralının sonucudur.

**Arayüz (yerleşik tarayıcı; yeni kod 8011/5174, GERÇEK veritabanı):** konu rozetleri (6 farklı konu), ayrıntıda sınıflandırma gerekçesi, "Olası ilişkili kayıtlar — Öneri · birleştirilmedi" bölümü ve eski cümlenin kalktığı DOM düzeyinde doğrulandı. **Ekran görüntüsü alınmadı** (yalnızca DOM/metin doğrulaması). Benim 8011/5174 süreçlerim kapatıldı, geçici Vite yapılandırması silindi; **8000 (PID 26292) ve 5173 (PID 26620) süreçlerine dokunulmadı** (yeni arayüzü görmek için yeniden başlatmanız gerekir).
- Not: listede önceden var olan DEMO kayıtlar "DEMO" etiketiyle görünür; olay türleri sınıflandırıcıdan geçmediği için konusu "Sınıflandırılmamış" gösterilir.

## Doğrulananlar (gerçekten çalıştırıldı — M3.1 sonu)

**Gerçek (canlı) sonuçlar:**
- **GDELT, tek sınırlı istek** (`nvidia sourcelang:english`, `timespan=6h`, `maxrecords=5`, yeniden deneme yok): **HTTP 429**, 13,2 sn, düz metin "Please limit requests to one every 5 seconds…". **Gerçek makale yok**; JSON şeması/URL/başlık/tarih doğrulanamadı; aynı turda tekrar denenmedi. (Bu, oturumun ilk isteğiydi: limit istek aralığından çok IP/trafik düzeyinde görünüyor.)
- **Şirket akışları (5), akış başına ≤5 kayıt, yeniden deneme yok:** hepsi **HTTP 200**; **23 gerçek duyuru** → 23 ham kayıt, 23 olay/kayıt (`company_pr`). Yayın tarihi: NVIDIA/AMD/Microsoft/Google `pubDate`'ten; **Apple yalnızca `updated` verdi → 5 kayıtta "yayın tarihi mevcut değil"** (uydurulmadı). AMD'nin iki haneli yıllı tarihi (`12 Oct 26`) doğru ayrıştırıldı. Duyuru metni saklanmadı.
- **Makale URL doğrulaması:** NVIDIA, AMD, Google, Apple örnekleri HTTP 200 ve başlık kelimeleri sayfada ✅. Microsoft örneği (`commandline.microsoft.com`) botlara **403** verdi ❌; farklı bir Microsoft makalesi (`blogs.microsoft.com`) başka yolla doğrulandı (gerçek, başlık ve 12 Ekim 2026 tarihi doğru).
- **Yinelenme testi:** aynı işlem tekrar (5 istek): 23 kayıt "tekrar", yeni ham/kaynak/olay **0**.
- **Bulunan ve düzeltilen hata:** ilk canlı çalışmada iki farklı Apple duyurusu otomatik birleşmişti (makine üretimi `claim` içindeki ISO zaman damgası rakamları sahte "ortak sayı" sinyali üretti). Düzeltildi (+regresyon testi); hatalı kayıtlar (yalnızca bu turdaki `company_pr`: 23 kaynak/22 olay/23 ham) sayı doğrulamalı tek işlemle kaldırılıp yeniden alındı; düzeltilmiş çalışmada **hiç yanlış birleştirme yok**.
- **Canlı ağ testleri:** `pytest -m network -k company` (AMD) **geçti**; bu turda başka ağ testi çalıştırılmadı. EIA/SEC bildirim API'lerine ve Alpha Vantage'a yeni istek atılmadı.
- Toplam gerçek istek (M3.1): GDELT 1; şirket akışları 15 (3 çalışma × 5) + makale sayfaları ~10 + 1 ağ testi.

**Mock/birim testleri (ağsız):**
- Backend `pytest`: **265 test geçti**, 6 `network` testi seçilmedi (önceki tur 229; +36: kayıt defteri tutarlılığı, belirsiz marka kelimeleri, 16 sınıflandırma örneği, Atom `updated`-only, iki haneli yıl, standart dışı öğeler, akış sahibinden şirket, `company_pr` etiketi/`single_source`, eksik tarih/URL, kısmi akış hatası, 429, Crawl-delay, koşucu+API+rutin ilan ayrımı, ikinci çalıştırma, benzer başlık, GDELT gerçek 429 metni/bozuk JSON/eksik alan/yinelenen makale, zaman damgası regresyonu).
- Frontend `vitest`: **34 test geçti**; `tsc -b && vite build` başarılı; `oxlint`: M1'den kalan 1 uyarı, yeni uyarı yok.

**Gerçek veritabanı (yedek: `before_m31`):**

| Tablo | Önce | Sonra |
|---|---|---|
| events | 24 | 47 (+23 şirket duyurusu) |
| source_articles | 30 | 53 |
| raw_records | 19 | 42 |
| ingestion_runs | 14 | 18 |
| merge_suggestions | 0 | 1 (belirsiz eşleşme; birleştirilmedi) |
| indicator_observations / revisions | 3 / 3 | 3 / 3 |

Yedekteki olayların ve ham kayıtların hepsi duruyor; SEC bildirimleri, EIA göstergeleri/revizyonları, Fed/SEC duyuruları değişmedi. **Not:** demo kaynak satırlarının kimlikleri değişti (273–283 → 373–383, içerik aynı): çalışan geliştirme sunucunuzun (otomatik yeniden yükleme) demo seed'ini yenilemesinden kaynaklanıyor, benim işlemim değil; veri kaybı yok.

**Arayüz (yerleşik tarayıcı; yeni kod 8011/5174'te, GERÇEK veritabanı, `SEED_DEMO_DATA=false`):** varsayılan canlı liste 37 olay (rutin AMD sonuç-tarihi ilanı listede **yok**, `kind=document` altında); şirket kartları "ABD Teknoloji / **Tek kaynak**" rozetli ve "Resmî belge" rozeti taşımıyor; Apple kartları "Yayın tarihi mevcut değil"; detayda kaynak "AMD Investor Relations (şirket basın bültenleri) — Şirket açıklaması", gerekçe "Şirketin KENDİ açıklaması … bağımsız editoryal teyit yok", kaynak bağlantısı gerçek AMD sayfası, `claim`'de sınıflandırma kuralı (`event.m_and_a`); kaynak panelinde şirket akışı atfı. **Ekran görüntüsü alınamadı** (panel gizli; zaman aşımı) — arayüz yalnızca API/DOM düzeyinde doğrulandı.
- 8000 (PID 26292) ve 5173 (PID 26620) süreçlerine dokunulmadı; benim 8011/5174 süreçlerim kapatıldı, geçici Vite yapılandırması silindi.

## Mimari kararlar

- Frontend: React + TypeScript + Vite. Yönlendirme için kütüphane yok (hash route) — gereksiz bağımlılıktan kaçınmak için.
- Backend: FastAPI + SQLAlchemy 2.0.
- **Veritabanı: prototipte SQLite.** Neden: kurulum gerektirmez, tek kullanıcı. Geçiş: SQLAlchemy kullanıldığı için `DATABASE_URL`'i PostgreSQL'e çevirip `psycopg` kurmak yeterli; tablolar şu an `create_all` ile oluşuyor, PostgreSQL'e geçmeden önce Alembic migration'ı eklenmeli. JSON kolonları PostgreSQL'de de çalışır.
- `Event` ve `SourceArticle` ayrı modeller. Doğrulama durumu ve önem puanı saf fonksiyonlarla hesaplanır, sonuç gerekçesiyle birlikte saklanır.
- Doğrulama: aynı `wire_origin`'e sahip kaynaklar tek bağımsız kaynak sayılır; çelişen kaynak `disputed` yapar; resmî/birincil kaynak `confirmed_by_primary_source` verir.
- Önem puanı: finansal büyüklük (30), etkilenen şirket önemi (25), düzenleyici etki (20), piyasa yayılımı (15), yenilik (10). Girdiler şimdilik demo verisinde elle girilmiştir.

## M2 kararları

### Filtreler (API)
`GET /api/events` ve `GET /api/report/weekly` aynı parametreleri alır; hepsi opsiyoneldir ve birlikte (AND) uygulanır:

| Parametre | Anlamı |
|---|---|
| `date_from`, `date_to` | **Olay tarihi** (yayın tarihi değil) aralığı, `YYYY-MM-DD`, iki uç da dahil. Tek taraflı kullanılabilir. |
| `company` | Şirket adında büyük/küçük harf duyarsız metin araması (`demo çip` → "Demo Çip A.Ş."). Python tarafında yapılır (SQLite/PostgreSQL ortak). |
| `level` | M10.5: yuvarlanmış puana göre `high` (≥55), `medium` (40–54), `low` (<40); ham puan sınırları 54.5 ve 39.5 (arayüz renk ölçeğiyle aynı) |
| `min_score`, `category`, `q` | M1'deki gibi |

- `date_from > date_to`, geçersiz tarih, bilinmeyen `level`/`category` → **422** ve Türkçe `detail`. Uyan olay yoksa hata değil **boş liste** döner.
- Sözleşme uyumluluğu: M1 yanıt alanları değişmedi. Yalnızca **eklendi**: `WeeklyReport.available_companies` (filtreden bağımsız seçenek listesi), `WeeklyReport.filters_applied`, `SourceOut.title` (nullable), yeni `GET /api/grouping/suggestions`. `is_demo` ve DEMO ön eki filtreden bağımsız, tüm veriye göre belirlenir (boş sonuçta DEMO uyarısı kaybolmaz).
- Frontend: filtreler sunucu tarafında uygulanır; ters aralık istemcide de yakalanır ve istek atılmaz.

### Olay gruplama (`backend/app/grouping.py`, `grouping_service.py`)
- Saf karar fonksiyonu (`match`, `decide`) + DB'ye uygulayan ince servis (`apply_grouping`). Her karar `reasons` listesiyle açıklanır.
- **Zorunlu koşullar:** ortak şirket, aynı `event_type`, olay tarihleri ≤ 2 gün. Biri yoksa `separate`.
- **Destek sinyalleri:** ortak sayısal bilgi (tutar, kişi sayısı…) veya başlık benzerliği ≥ 0.5. Çelişen sayılar → `separate`. Başlık benzerliği zorunlu koşulların yerine **geçmez**.
- Zorunlu koşullar var ama destek yoksa **`uncertain`**: birleştirilmez, makale ayrı olay olarak saklanır ve `merge_suggestions` tablosuna (çift başına tek kayıt) yazılır. Birden fazla olası eşleşme varsa da birleştirilmez.
- Makaleler her zaman ayrı `SourceArticle` kayıtlarıdır (URL, yayıncı, yayın tarihi, başlık, kaynak türü korunur). Bir olaya makale eklenince doğrulama durumu yeniden hesaplanır ve `Event.published_at` en erken yayına çekilir; `event_date` değişmez.
- **İdempotentlik:** kanonik URL (www, sorgu, fragment, sondaki `/` yok sayılır) zaten kayıtlıysa `duplicate`; tekrar çalıştırma hiçbir kayıt üretmez. Yeni olayların `slug`'ı URL özetinden türetilir. Aynı partideki makaleler birbirini görür.
- Seed artık yalnızca `is_demo` kaynakları yeniler; gruplamayla eklenen makaleler korunur.
- Gruplamayla açılan yeni olayların önem puanı 0'dır ve `why_it_matters`/`market_impact` boştur (puanlama girdisi ve analiz katmanı henüz yok).

### Şema değişikliği
`source_articles.title` (nullable) ve `merge_suggestions` tablosu eklendi. Alembic yok; `create_all` yeni tabloyu oluşturur, `ensure_columns()` eski SQLite dosyasına `title` kolonunu ekler (testli). PostgreSQL'e geçmeden önce Alembic şart.

## M2.5 kararları (canlı veri)

### Mimari
- `backend/app/ingestion/`: `base.py` (adaptör sözleşmesi: `is_configured`, `fetch` → ham, `normalize` → `ArticleCandidate`), `http.py` (ortak güvenli istemci), `runner.py` (sıralı koşucu), sağlayıcı başına bir modül, `watchlist.py` (5 şirket + geçici puan girdileri), CLI `python -m app.ingestion`.
- **Ham ve normalize ayrı:** `raw_records` (provider+provider_id tekil, ham JSON) ↔ `source_articles` (`provider`, `external_id` ile bağlı) ↔ `events`. Normalize edilemeyen ham kayıt `normalized=false` + not ile saklanır.
- **Adaptörler olay oluşturmaz.** Her aday `apply_grouping` üzerinden geçer (tekrar kontrolü, birleştirme/belirsizlik kuralları, doğrulama durumu). Testle doğrulandı: aynı URL başka sağlayıcıdan gelirse `duplicate` sayılır.
- **Tekrar kimliği:** `provider:external_id` (SEC: accession no; EIA: seri+dönem; AV/GDELT: URL). EIA veri noktaları aynı bilgi sayfasına bağlandığı için `url_is_identity=false`; aksi hâlde hepsi tekrar sayılırdı.
- **Tarihler:** `event_date` (olay) ile `published_at` (yayın) ayrı. SEC 8-K: `reportDate` / `acceptanceDateTime`. EIA: `period` / alınma zamanı. GDELT: `seendate` yayın değil, ilk görülme. Gerçek yayın zamanı bilinmiyorsa `published_at_estimated=true` ve arayüzde belirtilir.
- **Haber olay türü bilinmez** (`""`): gruplama artık bilinmeyen türü "aynı tür" saymaz → haber kayıtları otomatik birleştirilmez. Sonuç: haberlerde çok sayıda tekil olay oluşur; bilinçli tercih (yanlış birleştirmeyi ve sahte bağımsız teyidi önler).
- **Doğrulama:** `official_data` ve `primary_filing` → `confirmed_by_primary_source` (belgenin varlığı; iddiaların doğruluğu değil, gerekçe metnine eklendi). Haber `single_source` kalır. İndirilen hiçbir şey otomatik "doğrulanmış haber" sayılmaz.
- **Önem puanı:** canlı olaylar için girdiler `watchlist.py`'deki **kural tabanlı geçici** tablodan gelir (finansal büyüklük bilinmediği için düşük/orta varsayım). Yatırım değerlendirmesi değildir; M3'te değişecek.
- **Hata modeli:** `ProviderError` alt sınıfları → durum: `rate_limited`, `quota_exceeded`, `auth_error`, `unavailable`, `error`. Her çalışma `ingestion_runs`'a yazılır. Sağlayıcı hatası o sağlayıcının işlemini geri alır (kısmi ham kayıt kalmaz); diğer sağlayıcılar çalışır. Tek şirket/seri hatası aynı sağlayıcının diğerlerini durdurmaz (uyarı olarak raporlanır).
- **Kota nezaketi:** istekler sıralı; sağlayıcıya göre en az aralık (SEC 15 dk, EIA 60, AV 240, GDELT 15), `--force` ile aşılır. Toplama bilerek HTTP endpoint'i değil CLI: tarayıcıdan yanlışlıkla kota yakılmasın.
- **Gizlilik:** anahtarlar yalnızca `backend/.env`/ortamdan okunur. Hata mesajları yalnızca `şema://host/yol` içerir (sorgu dizesi yok); `httpx` loglayıcısı WARNING'e çekildi (EIA anahtarı URL'de gittiği için); ham kayıtlara istek parametreleri girmez; `/api/sources/status` yalnızca boolean + ipucu döndürür.
- **Şema:** `source_articles` +`provider`, `external_id`, `published_at_estimated`, `url_is_identity`; yeni `raw_records`, `ingestion_runs`. Eski SQLite dosyası için `ensure_columns()` genelleştirildi (idempotent). PostgreSQL'e geçmeden önce Alembic şart.
- **API (yalnızca ekleme):** `?demo=true|false` filtresi, `GET /api/sources/status`, `SourceOut.provider/published_at_estimated`. Filtreli görünümde `is_demo`/DEMO uyarısı artık **görünen olaylara** göre (sonuç boşsa tüm veriye göre). Arayüz bannerı karışık (canlı+demo) listeyi doğru anlatır.

### Doğrulanmamış / riskli noktalar (açık)
- SEC `company_tickers.json` ve submissions alan adları, EIA rota/seri kimlikleri ve kolon adları, AV yanıt alanları, GDELT `ArtList` alanları **canlı yanıtla doğrulanmadı**; testlerdeki örnek yanıtlar elle yazıldı. İlk gerçek çalıştırmada uyumsuzluk çıkabilir (adaptörler eksik alanda kaydı atlar, çökmez).
- Alpha Vantage NEWS_SENTIMENT dokümanda premium işaretli; ücretsiz anahtarla çalışmayabilir (entegrasyon zorunlu değil).
- GDELT hız sınırı beklenenden sıkı gözlendi; varsayılan kapalı.
- 8000 portunda (PID 20548) eski kodla çalışan bir sunucu var; yeni endpoint'ler için yeniden başlatılmalı.

## M2.5 kod incelemesi ve ilk canlı doğrulama (2026-10-12)

### Gizli bilgi bulgusu (düzeltildi)
`.env.example` (Git'te izlenen dosya) içine gerçek SEC kimliği ve iki API anahtarı yazılmıştı. Commit geçmişinde yoktu, push edilmemişti, `backend/.env` ise hiç yoktu (uygulama anahtarları okumuyordu). Değerler yazdırılmadan `backend/.env`'e (gitignore'lu) taşındı, `.env.example` yer tutuculara döndürüldü. **Öneri:** değerler başka bir yere (sohbet, ekran görüntüsü, yedek, bulut senkronu) kopyalandıysa anahtarları yenileyin.

### Resmî dokümanla karşılaştırma
| Öğe | Durum |
|---|---|
| SEC `company_tickers.json`, `Archives/edgar/data/{cik}/{accession_nodash}/` yapısı | ✅ resmî sayfada + canlı |
| SEC submissions alan adları (`accessionNumber`, `filingDate`, `reportDate`, `acceptanceDateTime`, `primaryDocument`, `items`) | resmî sayfada geçmiyor; ✅ **canlı yanıtla doğrulandı** |
| EIA temel URL, `api_key`, `facets[..][]`, `data[]`, `sort[..]`, `length`, 5000 satır sınırı | ✅ resmî |
| EIA rota `petroleum/stoc/wstk` + seri kimlikleri (`WCESTUS1`, `WGTSTUS1`, `WDISTUS1`, `NW2_EPG0_SWO_R48_BCF`), `period/value/units` kolonları | ❌ doğrulanmadı (WCESTUS1 üçüncü tarafta `petroleum/sum/sndw` altında) |
| Alpha Vantage `tickers/time_from/sort/limit` parametreleri | ✅ resmî; "premium" notu ✅ |
| Alpha Vantage yanıt alanları (`feed[].title/url/time_published/source/ticker_sentiment`), `time_published` saat dilimi | ❌ doğrulanmadı (dokümanda örnek JSON yok) |
| GDELT uç nokta/parametreler | ✅ resmî; `articles[]` alanları (`url/title/seendate/domain`) ❌ doğrulanmadı; hız sınırı gözlemle 🟡 |

### Kodda bulunan sorunlar (M2.6'da düzeltildi; ayrıntı aşağıdaki "M2.6 düzeltmeleri" bölümünde)
Kanıtlananlar deneyle doğrulandı, diğerleri kod okumasıdır.
1. **[kanıtlandı] `canonical_url` sorgu dizesini siliyor:** `…/read?id=1` ve `…/read?id=2` aynı sayılıyor → farklı haberler "tekrar" diye düşer (AV/GDELT).
2. **[kanıtlandı] Durum yanlış "ok":** SEC'te tüm şirket istekleri 500 verse bile sağlayıcı durumu `ok`, alınan 0; kota koruması 15 dk yeniden denemeyi de engeller.
3. **[arayüzde görüldü] Sahte saat:** yalnızca tarih olan `reportDate`/`period` arayüzde "03:00" ile gösteriliyor (UTC gece yarısı → yerel saat).
4. **Olay düzeyinde tahmini yayın bayrağı yok:** `published_at_estimated` kaynak düzeyinde; liste kartları ve `Event.published_at` EIA (alınma zamanı) ve GDELT (ilk görülme) için "Yayın" diye gerçek gibi gösteriyor.
5. **EIA değişim hesabı sıralamaya güveniyor:** `prev = bir sonraki satır`; API artan sırada dönerse ara dönemlerde ters işaretli değişim üretir (deneyde yalnızca en yeni satırın değişimsiz kaldığı görüldü, ara dönem kod okumasıdır).
6. **Aşırı güçlü doğrulama etiketi:** bildirim/veri noktası için "Birincil kaynakla doğrulandı" görünüyor; bu yalnızca belgenin varlığıdır (gerekçe metni bunu söylüyor ama rozet söylemiyor). Ayrıca bir haber, aynı şirket+tür+tarihle bir bildirime bağlanırsa haberin *ayrıntı* iddiaları da "doğrulanmış" görünebilir (doğrulama olay düzeyinde).
7. **Kavramsal:** SEC bildirimi ≠ haber olayı; EIA haftalık sayısı ≠ olay. İkisi şu an `Event` olarak listeleniyor, 10-Q/10-K ve EIA verisi liste gürültüsü yaratır; ayrı "belge"/"gösterge" modeli ya da eşik tabanlı terfi düşünülmeli.
8. **8-K kalem sınıflaması:** yalnızca `9.01` (ekler) olan bildirim "kalem belirtilmemiş" etiketi alıyor; çoklu kalemde yalnızca en yüksek öncelikli gösteriliyor.
9. **Düşük risk:** `httpx` dışı beklenmeyen istisnalar `log.exception` ile loglanıyor; istisna metni URL içerirse (EIA anahtarı sorguda) loga sızabilir. HttpClient yalnızca zaman aşımı/ulaşım hatalarını dönüştürüyor.
10. **Düşük risk:** GDELT/AV şirket eşleşmesi yalnızca başlıktaki takma ada bakar; konu dışı anma da şirket olayı gibi etiketlenebilir.

### SEC canlı test sonucu (NVDA, tek deneme, yeniden deneme kapalı)
- İstekler: `company_tickers.json` HTTP 200 (≈799 KB, 0,7 sn); `submissions/CIK0001045810.json` HTTP 200 (≈160 KB, 0,1 sn); bildirim belgesi HTTP 200 `text/html`. Toplam 5 istek (tekrar çalıştırma dahil), 429/403 yok.
- Alınan: 3 bildirim (60 günlük pencere, kasıtlı olarak en yeni 3'e sınırlandı): 8-K (kalem 2.02,9.01), 10-Q, 8-K (kalem 8.01).
- Ham → normalize → olay: `raw_records` +3 (`normalized=true`), `source_articles` +3 (`provider=sec_edgar`, `external_id`=accession no), `events` +3 (`is_demo=false`), hepsi `apply_grouping` üzerinden; durum `confirmed_by_primary_source`, puanlar 48/36/32,5 (geçici kural tabanlı). Tarihler ayrı: örn. 8-K 2.02 olay 2026-08-26, kabul zamanı 2026-08-27T00:21Z.
- **Tekrar çalıştırma:** yeni ham 0, yeni olay 0, tekrar 3; tablo sayıları değişmedi (raw 3, source 3, canlı olay 3, demo 5).
- Mevcut SQLite verisi korundu (5 demo olay yerinde); işlem öncesi yedek alındı.
- Kaynak URL'si gerçek belgeye gidiyor (HTTP 200, HTML, ilk 60 KB'ta şirket adı geçiyor).

### Arayüz doğrulaması
- 8000 (PID 20548) ve 5173 (PID 18632) portlarında benim başlatmadığımdan emin olmadığım süreçler vardı; **sonlandırılmadı**. 8000'deki sunucu M2 dönemi kod (`/api/sources/status` yok).
- Yeni kod, benim başlattığım ayrı süreçlerle (backend 8011, geçici Vite yapılandırmasıyla 5174; sonra kapatıldı ve geçici dosya silindi) doğrulandı.
- `/api/sources/status`: dört sağlayıcı listelendi, anahtar/kimlik içermiyor; `sec_edgar` yapılandırılmış, son çalışma `ok`. `/api/events?demo=false`: 3 canlı SEC olayı.
- Yerleşik tarayıcıda (DOM/metin düzeyinde): liste 8 olay gösterdi; "Veri → Canlı kaynaklar" ile 3 olay kaldı ve DEMO bannerı kayboldu; detay sayfası kaynak, tarih, puan tablosu ve doğrulama gerekçesini gösterdi; kaynak bağlantısı gerçek SEC belgesine (`target=_blank`, `rel=noreferrer noopener`). **Ekran görüntüsü alınamadı** (tarayıcı paneli gizliydi, iki deneme zaman aşımı); görsel yerleşim doğrulanmadı.

## M2.6 düzeltmeleri (2026-10-12)

| # | Sorun | Durum | Nasıl | Başlıca testler |
|---|---|---|---|---|
| 1 | `canonical_url` sorgu dizesini siliyordu | Düzeltildi | Yalnızca `utm_*`, `fbclid`, `gclid`, `dclid`, `gbraid`, `wbraid`, `msclkid`, `yclid`, `twclid`, `ttclid`, `igshid`, `mc_cid`, `mc_eid`, `_ga`, `_gl`, `mkt_tok`, `li_fat_id`, `ocid`, `vero_id` silinir; bilinmeyen parametreler korunur, parametre sırası normalize edilir; yol büyük/küçük harfi artık korunur. | `test_m26_urls.py` |
| 2 | Tüm istekler başarısızken durum `ok` | Düzeltildi | Adaptörler birim (şirket/seri) sayar: hepsi başarısız → `error`; bir kısmı → `partial`; yalnızca `ok` 15 dk önbelleği tetikler. | `test_m26_status.py` (SEC, EIA, kota/429, önbellek) |
| 3 | Belge varlığı haber iddiasını "doğrulamış" gibi görünüyordu | Düzeltildi | `source_articles.attached_by_rule`; belge + kural eşleşmeli haber → durum yalnızca haber kaynaklarından; API `verification_scope` (`document`/`claim`) ve `has_primary_document`; etiket "Resmî belge mevcut", gerekçe/kapsam notu belge ≠ iddia der. Curated (demo) veride davranış aynı. | `test_m26_verification.py` |
| 4 | Sahte saat / alınma zamanı yayın gibi | Düzeltildi | `event_date_precision` (`date`/`datetime`; UTC gece yarısı = yalnızca tarih); `published_at` yalnızca gerçek yayın zamanıysa dolu, yoksa `null` ("Yayın tarihi mevcut değil"); GDELT ilk görülme `first_seen_at`; alınma zamanı `ingested_at`. Arayüz tarih-only değeri saat dilimi dönüşümsüz gün olarak gösterir. | `test_m26_kinds_dates.py`, `m26.test.tsx` |
| 5 | 10-Q/10-K ve EIA verisi olay gibi listeleniyordu | Düzeltildi | `events.kind`: `event`/`document`/`indicator`; varsayılan `kind=event`; belgeler/göstergeler önem puanı almaz ve gruplamaya girmez; 8-K içerikli kalem → olay (kalemler claim'de), yalnızca 9.01 → belge; arayüzde "Kayıt türü" filtresi. | `test_m26_kinds_dates.py` |
| 6 | EIA değişimi satır sırasına bağlıydı | Düzeltildi | `period`'a göre sıralama; önceki dönem = sayısal değerli bir sonraki eski satır; hangi dönemle kıyaslandığı claim'de. | `test_m26_adapters.py` (asc/desc/karışık/boşluklu) |
| 7 | 8-K `9.01` vb. kalem etiketleri | Düzeltildi | 23 kalem etiketi, bilinmeyen kodlar "etiket tanımlı değil", kalem yoksa "kalem bilgisi alınamadı". | `test_m26_kinds_dates.py` |
| 8 | Ham HTTP hata metni loga/kayda sızabilir | Düzeltildi | `HttpClient` beklenmeyen tüm istisnaları tür adıyla `ProviderError`'a çevirir (özgün istisna zincirlenmez); runner traceback/ham metin loglamaz; `ingestion`/`httpx`/`httpcore` logger'larına anahtar maskeleme filtresi; mesajlar kayda yazılmadan önce temizlenir. | `test_m26_logging.py` |
| 9 | AV/GDELT yanlış şirkete bağlanabilirdi | Düzeltildi | AV: `ticker_sentiment` `relevance_score >= 0.5` şart, "istenen ticker" yetmez. GDELT: tam kelime + başlıkta tek izlenen şirket. Belirsizse kayıt olaya bağlanmaz, `raw_records.note`'a neden yazılır. | `test_m26_adapters.py`, `test_m26_kinds_dates.py` |

**Bu turda bulunan ek hata (düzeltildi):** log maskeleme düzenli ifadesine betik hatasıyla bir kontrol karakteri (`\x08`) girmişti ve hiçbir şeyi maskelemiyordu; yeni testler yakaladı, düzeltildi ve `app/` altında başka kontrol karakteri olmadığı doğrulandı.

**Migration:** `ensure_columns()` `events.kind` ve `source_articles.attached_by_rule` ekler; `kind` ilk kez eklenirken mevcut CANLI kayıtlar bir kez sınıflandırılır (`periodic_report`/`foreign_issuer_report` → document, `energy_data` → indicator; puan 0), demo dokunulmaz. Idempotent; sonradan elle değişen `kind` yeniden ezilmez (`test_migration_m26.py`). Gerçek DB'de ek olarak 3 canlı olayın türetilmiş doğrulama gerekçesi kaynaklardan yeniden hesaplandı (durumlar aynı kaldı). Eski satırların başlık/claim metni eski biçiminde duruyor.

**API değişiklikleri:** `GET /api/events` ve `/api/report/weekly` varsayılan olarak yalnızca `kind=event` döndürür (daha önce her şeyi döndürürdü; demo verisi etkilenmez); `published_at` artık `null` olabilir (olay ve kaynak düzeyinde); yeni alanlar `kind`, `event_date_precision`, `first_seen_at`, `verification_scope`, `has_primary_document`; yeni sağlayıcı durumu `partial`.

## M2.7 kararları (EIA revizyonları)

- **Şema (en küçük güvenli değişiklik):** iki yeni tablo; mevcut tablolar ve alanlar değişmedi. Neden yeni tablo: `raw_records` seri+dönem başına tek kayıttır ve "güncel değer / son kontrol / revizyon geçmişi" kavramlarını taşıyamaz; `source_articles.claim` metindir. `indicator_observations` (provider+series_id+period tekil; güncel `value_text`/`units`, `first_seen_at`, `last_checked_at`, `last_changed_at`, `data_quality`, `last_check_issue`, `source_ref`, `event_id`) ve `indicator_revisions` (observation_id+seq tekil; `seq=0` ilk değer; değer, birim, önceki değer/birim, `detected_at`, `change_kind`, türetilmiş `difference_text`). Migration: `create_all` yeni tabloları ekler; `backfill_from_raw()` ağsız ve idempotent doldurur (uygulama açılışında ve CLI'da çalışır).
- **Eski değer asla ezilmez:** güncel özet gözlemde, tüm geçmiş revizyon tablosundadır. Olay/kaynak kaydındaki ilk alınan özet (claim) değişmez; API, revizyon varsa özete açıkça "[Revize edildi …]" ekler.
- **Tespit:** `backend/app/indicators.py` (ayrıntı `docs/DATA_SOURCES.md`). Koşucu, EIA'dan gelen **tüm** geçerli dönemleri gruplamadan sonra `record_observations` ile işler; hata/boş yanıtta çağrılmaz. Çalışma mesajı yalnızca revizyon/veri kalitesi uyarısı varsa "Gözlem: revize N (değer/birim/değer+birim), …" ekler.
- **API (yalnızca ekleme):** `EventSummary.revision_count`; `EventDetail.observation` (`current_value`, `first_value`, `first_seen_at`, `last_checked_at`, `last_changed_at`, `data_quality`, `last_check_issue`, `revision_count`, `source_ref`, `revisions[]`, `derived_weekly_change`). `published_at` yine `null`; `detected_at` yayın tarihi gibi sunulmaz.
- **Türetilmiş değişim** ayrı alan; iki dönemin güncel değerleriyle, birimler uyuşmuyorsa veya biri `unit_changed` ise hesaplanmaz.
- **Gizlilik:** `source_ref` anahtarsızdır; EIA yanıtındaki `request.params.api_key` hiçbir tabloya girmez (testli).

## M3.0 kararları (haber kaynağı)

- **Ücretsiz editoryal haber bulunamadı; resmî duyuru akışı kuruldu.** Gerekçe ve karşılaştırma `docs/DATA_SOURCES.md`. Bunlar haber değil, kurumların kendi duyurularıdır; arayüz bunları "Resmî belge/veri mevcut" olarak etiketler (editoryal doğrulanmış haber değil).
- **`official_rss` adaptörü** (`backend/app/ingestion/official_rss.py`): RSS 2.0 ve Atom; akış başına istemci seçimi (SEC için tanımlayıcı User-Agent, diğerleri için e-postasız); en yeni önce + `max_items` + olay penceresi; DOCTYPE/ENTITY reddi, ≤2 MB; başlık/URL/tarih saklanır, metin saklanmaz; yayın tarihi yoksa tahmini işaretlenir; olay türü bilinmez (otomatik birleştirme yok); kimliksiz kayıt atlanır; kısmi/başarısızlık durumları M2.6 kurallarıyla.
- **Hata bulundu ve düzeltildi:** ElementTree'de çocuğu olmayan öğe `False` sayıldığından `a or b` zinciri `pubDate`'i yok sayıyordu (testler yakaladı); `_first()` ile `is not None` kontrolü kullanılıyor.
- **Alpha Vantage açık onay bayrağının arkasında** (`ALPHA_VANTAGE_ENABLED=false`): premium olduğu kanıtlandığı için varsayılan çalıştırmalar boşuna istek/kota harcamaz.
- **Yapılandırma (hepsi `backend/.env`):** `OFFICIAL_RSS_ENABLED` (varsayılan false; **bu turda kullanıcının `.env`'ine dokunulmadı**), `OFFICIAL_RSS_MAX_ITEMS`, `ALPHA_VANTAGE_ENABLED`. Anahtar/kimlik hiçbir ham kayıtta, tabloda veya yanıtta yok.

## Varsayımlar

- Zaman damgaları UTC, saat dilimsiz saklanır; arayüz tarayıcı saatine çevirir.
- Yönetici özeti şu an şablon metindir (AI üretimi değil).
- Demo URL'leri `example.com` altındadır; gerçek habere işaret etmez.

## Bilinen eksikler

- **Bağımsız editoryal haber kaynağı yok** (M3.2: Guardian şartlara uymuyor; Finnhub anahtar bekliyor, toplayıcı olduğu için en fazla "tek kaynak" üretir). GDELT: 429 (üç deneme), resmî limit yok, JSON şeması doğrulanmadı. Alpha Vantage: premium. Şirket akışları yalnızca şirketin kendi açıklaması (`single_source`); ayrıca düzenleyici duyuruları. Adaylar: yayıncı API'si (kullanıcının alacağı ücretsiz anahtarla; ör. The Guardian Open Platform, şartlar önce okunur), premium Alpha Vantage.
- **Şirket akışı şartları:** hiçbir şirket RSS için açık otomasyon izni/limit yayımlamıyor; AMD ve Google ToS'u okunamadı; NVIDIA/Apple ToS'unda genel bot yasağı var (RSS'ten söz yok). Kişisel, yerel kullanım varsayımıyla ve korumacı (çalıştırma başına 1 istek/akış) çalışılıyor; ürünleştirmeden önce izin gerekir.
- **Kapsam dışı:** Alphabet IR ve Amazon IR (RSS yok, HTML kazıma uygulanmadı); Amazon için başka resmî kanal araştırılmadı. Microsoft akışı yatırımcı ilişkileri değil kurumsal haber sitesi; Google akışı ürün blogu (Alphabet IR değil).
- **Sınıflandırma sınırları:** kural tabanlı, yalnızca İngilizce başlık kalıpları; canlıda 23 kaydın 17'si sınıflandırılmadı (bilinçli: emin değilse açık). Önem puanı geçici; Fed/SEC duyurularında tür ayrımı yok.
- Microsoft makale sayfaları botlara 403 verebiliyor (akış çalışıyor); Apple akışında yayın tarihi yok (yalnızca `updated`).
- Gruplamada belirsiz eşleşmeler (`merge_suggestions`) için onay arayüzü yok (1 kayıt var).
- Doğrulama hâlâ olay düzeyinde. Haber olaylarında `event_date` yayın/ilk görülme tarihine düşüyor, API'de ayrıca işaretlenmiyor.
- EIA: yayın zamanı/revizyon uyarısı yok, gerçek revizyon gözlenmedi, yalnızca `WCESTUS1`. SEC: 6-K belge sayılır.
- AI analizi, otomatik haftalık rapor, Kongre modülü, zamanlayıcı yok (bilinçli). Alembic, kimlik doğrulama, Docker yok.
- Eski sunucular (8000/PID 26292, 5173/PID 26620) çalışıyor; yeni özellikler için kullanıcı tarafından yeniden başlatılmalı.

## Sonraki adım

_Güncelleme: 2026-12-15 (M10.47). Ayrıntılı açık madde listesi `docs/ROADMAP.md` başındadır; burası kısa, karar sahipli özettir._

1. **Senato PTR** — eFD hâlâ HTTP 403; entegrasyon Office of Public Records yanıtına kadar ertelendi (M6.0, M6.1 buna bağlı). **Karar/eylem: kurul** (yanıt gelince ya da kaydedilmiş HTML dosyalarıyla).
2. **Bekleyen birleştirme önerileri** — M10.46 sonrası 0 `pending` (belge taraflı 22 öneri kurul kararıyla reddedildi; `docs/review/merge_decisions_2026-12-15.md`). **Eylem: yok**; yeni öneri gelirse CEO karar verir (kurul yetkisi 2026-12-03).
3. **#828 / #883 / #1120 (M10.45)** — aynı iddianameyi anlatıyor olabilirler, aralarında öneri yok. **Karar: kurul** (yeni gruplama işi ya da elle birleştirme gerçek DB'ye yazar; kurul onayı olmadan yok). → **Çözüldü (M10.45, 2026-12-15):** dördü (#826 dahil) #826'da birleşti.
4. **AI değerlendirmesi etiketleri** — `#/review` hazır (M10.26), 142 öğe, `human_labels` tablosunda 0 etiket. Ön inceleme (agent önerileri): `docs/review/m1048_review_prelabels.md` (M10.48). **Eylem: kurul** (etiketleme insan işidir; model kendini değerlendiremez). Ayrıca `aklama` alt dize hatasının düzeltilmesi için **karar: kurul** (yeni dilim).
5. **Tahmin takibi** — günlük zamanlanmış görevle çalışıyor (M10.47 kontrolü). 5 sonuçlanmış tahmin var, örneklem çok küçük. 2 bekleyen tahminin vadesi 2027-01-03 (NVDA) ve 2027-01-06 (MSFT). **Eylem: yok** (izleme). Yöntem sorusu (aynı olayın iki analizinin ayrı sayılması) **kurulda**.
6. **Push edilmemiş commit'ler** — `master`, `origin/master`'ın 66 commit önünde (2026-12-15). Ayrıca `docs/review/` altındaki ekran görüntüleri ve `.claude/launch.json` izlenmiyor. **Karar: kurul** (push/commit yalnız kurul isteğiyle).
7. **Git geçmişi** — `5f0562e` ölçüm dosyaları #327'nin Alpaca başlığını içeriyor; silmek geçmişi yeniden yazar. **Karar: kurul.**
8. **Kapalı bayraklar** — Alpaca zamanlanmış toplama (`ALPACA_NEWS_ENABLED`), composer (`ANALYSIS_COMPOSE_ENABLED`). **Karar: kurul.**

**Geçmiş (artık geçersiz, M3 dönemi):** "gerçek AI sağlayıcısı bağlanmadı" (M3.5'ten beri yerel Ollama bağlı, M10.7'den beri varsayılan), "Finnhub anahtarı alın" (toplayıcıdır; bağımsız kaynak sorununu çözmez — ROADMAP "Veri kaynakları"), "`OFFICIAL_RSS_ENABLED` ve zamanlayıcı" (M4.3 zamanlanmış toplama çalışıyor) ve "bağımsız sağlayıcı olmadan AI analizi yok" (analiz kullanıcı isteğiyle yerel modelle üretiliyor). Yukarıdaki "Bilinen eksikler" bölümünün bir kısmı da aynı dönemden kalmadır; bu görevde değiştirilmedi.
