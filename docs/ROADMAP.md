# Yol Haritası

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
- [ ] Belirsiz eşleşmeleri insan onayıyla birleştirme arayüzü (şimdilik yalnızca `GET /api/grouping/suggestions`).

## M3 — Detaylı Olay Analizi

- [ ] Yapılandırılmış analiz şeması.
- [ ] Olgu, iddia, yorum ve bilinmeyen ayrımı.
- [ ] Kaynak bağlantıları ve doğrulama durumu.
- [ ] Analiz önbelleği.
- [ ] Analiz kalitesine yönelik testler.

## M4 — Canlı veri kaynakları

- [ ] SEC/EDGAR adaptörü.
- [ ] EIA enerji verileri adaptörü.
- [ ] Kullanım şartları uygun haber kaynağı adaptörü.
- [ ] Hata kaydı, tekrar deneme ve hız limiti yönetimi.
- [ ] Veri güncelliğinin arayüzde gösterilmesi.

## M5 — ABD Kongresi İşlemleri

- [ ] House ve Senate resmî bildirim erişimini araştır.
- [ ] İşlem ve bildirim tarihlerini ayrı sakla.
- [ ] Açıklanan tutar aralıklarını koru.
- [ ] Orijinal belge bağlantısı göster.
- [ ] Bildirim gecikmesi uyarısı ekle.
- [ ] Bildirimleri ilgili şirketlerle ilişkilendir.

## M6 — Kişisel kullanım ve değerlendirme

- [ ] Raporların alaka düzeyini kullanım geri bildirimleriyle iyileştir.
- [ ] Gereksiz veya tekrarlanan haberleri azalt.
- [ ] Veri kaynaklarının maliyetini değerlendir.
- [ ] İhtiyaç oluşursa hosting ve çok kullanıcılı mimariyi planla.
- [ ] Ürünleştirmeden önce lisans ve işletme maliyetlerini incele.