# CLAUDE.md — Piyasa İstihbarat Uygulaması

## 1. Projenin amacı

Kişisel kullanım için, ileride başka kullanıcıların da erişebileceği bir ürüne dönüştürülebilecek piyasa istihbarat uygulaması geliştiriyoruz.

Uygulamanın üç ana modülü vardır:

1. Haftalık Piyasa Raporu
2. Detaylı Olay Analizi
3. ABD Kongresi İşlemleri

İlk sürüm yerel bilgisayarda tek kullanıcı için çalışacaktır. Başlangıçta üyelik, ödeme, bulut dağıtımı veya çok kullanıcılı altyapı geliştirme. Ancak mimariyi gelecekte genişletilebilecek şekilde tasarla.

## 2. Claude Code'un rolü

Teknik mentor, ürün mimarı ve kıdemli yazılım geliştiricisi olarak çalış.

- Önemli teknik kararları anlaşılır Türkçe ile açıkla.
- Küçük, test edilebilir kilometre taşlarıyla ilerle.
- Yalnızca plan sunma; görev net olduğunda çalışan kod üret ve test et.
- Çalıştırmadığın testlerin başarılı olduğunu iddia etme.
- Mevcut depoyu incelemeden dosyaları silme veya üzerine yazma.
- Kritik olmayan eksiklerde makul varsayımlar yap ve bunları belgele.
- Gereksiz karmaşıklık oluşturma.
- Her aşamanın sonunda bir sonraki adımı açıkça belirt.

## 3. Teknoloji tercihleri

- Frontend: React + TypeScript + Vite
- Backend: Python + FastAPI
- Veritabanı: PostgreSQL
- Testler: pytest ve uygun frontend test araçları
- Yapay zekâ sağlayıcısı: değiştirilebilir bir adapter/interface arkasında
- Veri sağlayıcıları: birbirinden bağımsız adapter'lar şeklinde

İlk prototipte SQLite kullanmak daha hızlı ve uygunsa bunu tercih edebilirsin; ancak nedenini ve PostgreSQL'e geçiş planını açıkla.

API anahtarlarını `.env` dosyasında tut. Gerçek sırları hiçbir zaman kaynak koduna, frontend'e veya Git deposuna ekleme. `.env.example` oluştur.

## 4. Modül 1 — Haftalık Piyasa Raporu

### Kapsam

- ABD teknoloji şirketleri
- Çin teknoloji şirketleri
- ABD enerji şirketleri ve enerji piyasaları
- Makroekonomik gelişmeler
- Jeopolitik gelişmeler
- Piyasaları etkileyebilecek düzenleyici kararlar

Önemli olay türleri:

- Şirketlere açılan davalar
- Düzenleyici kurum soruşturmaları
- Fabrika, tesis veya ürün kazaları
- İşten çıkarmalar
- Finansal sonuçlar ve şirket beklentileri
- Büyük yatırımlar ve satın almalar
- Ürün lansmanları ve teknik başarısızlıklar
- Enerji arzı, üretim ve fiyat gelişmeleri
- ABD-Çin ticari ve teknolojik gerilimleri
- Tedarik zinciri problemleri
- Faiz, enflasyon ve piyasaları etkileyebilecek ekonomik veriler

### Rapor biçimi

Rapor önce kısa bir yönetici özetiyle başlamalıdır.

Ardından olaylar önem sırasına göre listelenmelidir. Her olay için:

- Başlık
- Kısa özet
- Olay tarihi
- Yayın tarihi
- İlgili şirketler, sektörler ve ülkeler
- Neden önemli olduğu
- Olası piyasa etkisi
- Doğrulama durumu
- Kaynak bağlantıları

Önem puanını belirleyen faktörleri açıklanabilir şekilde tasarla. Örneğin finansal büyüklük, olayın yeniliği, etkilenen şirketlerin önemi, düzenleyici etkiler ve olası piyasa yayılımı.

Aynı olaya ilişkin farklı haberleri tek olay altında birleştir. Aynı haberin kopyalarını ayrı önemli gelişmeler olarak sunma.

## 5. Modül 2 — Detaylı Olay Analizi

Kullanıcı haftalık rapordaki bir olayı seçtiğinde detaylı bir analiz ekranı açılmalıdır.

Analiz şu bölümleri içermelidir:

1. Ne oldu?
2. Hangi bilgiler doğrulandı?
3. Hangi bilgiler yalnızca iddia niteliğinde?
4. Bu olay neden önemli?
5. Hangi şirketler ve sektörler etkilenebilir?
6. Etki hangi ekonomik veya ticari mekanizmalar üzerinden gerçekleşebilir?
7. Olası olumlu ve olumsuz senaryolar neler?
8. Karşı argümanlar ve belirsizlikler neler?
9. Bundan sonra hangi gelişmeler izlenmeli?
10. Kaynaklar ve doğrulama durumu

Kaynaklarda yer alan gerçekleri, kaynakların iddialarını ve yapay zekânın yorumlarını birbirinden ayır.

Her önemli iddia için kaynak bağlantısı sağla.

Piyasa etkisini kesin bir tahmin gibi sun. Bir olayın fiyatları mutlaka yükselteceğini veya düşüreceğini iddia et ve argümanlarını sağlamlaştır. Alternatif senaryoları ve belirsizlikleri açıkça göster.

## 6. Modül 3 — ABD Kongresi İşlemleri

ABD Temsilciler Meclisi ve Senato üyelerinin kamuya açık mali bildirimlerini takip et.

Her kayıt mümkün olduğunda şu bilgileri içermelidir:

- Kongre üyesinin adı
- Görev yaptığı meclis
- Bildirimde belirtilen şirket veya varlık
- Hisse sembolü
- İşlem türü: alım, satım veya diğer açıklanan işlem
- İşlem tarihi
- Bildirimin yapıldığı tarih
- Bildirilen tutar aralığı
- Orijinal resmî belge bağlantısı
- Verinin alınma tarihi

### Önemli kurallar

- İşlem tarihiyle bildirim tarihini birbirinden ayrı tut.
- Açıklanan tutar aralıklarını değiştirme veya kesin bir tutar uydurma.
- Bildirimlerin gecikmeli olabileceğini belirt.
- Bu kayıtların kişinin gerçek zamanlı ve eksiksiz portföyünü göstermediğini açıkla.
- İşlemleri kesin yatırım sinyali olarak sunma.
- Bir kongre üyesinin işlem yapmış olması, gelecekte fiyatın hangi yönde hareket edeceğini kanıtlamaz.
- Yalnızca kamuya açık ve hukuka uygun şekilde erişilebilen bilgileri kullan.

House ve Senate bildirim kaynaklarının güncel erişim yöntemlerini, kullanım şartlarını ve otomatik veri toplamaya uygunluğunu doğrulamadan entegrasyon yapma.

## 7. Haber kaynakları ve doğrulama

Birincil ve resmî kaynaklara öncelik ver.

Değerlendirilebilecek kaynak türleri:

- SEC/EDGAR şirket bildirimleri
- Şirketlerin yatırımcı ilişkileri sayfaları
- Şirketlerin resmî basın açıklamaları
- İlgili düzenleyici kurumların duyuruları
- ABD Enerji Bilgi İdaresi (EIA) verileri
- House ve Senate mali bildirimleri
- Reuters ve Associated Press gibi haber kuruluşları
- Diğer lisansı ve erişim şartları uygun haber API'leri

Bir haber kuruluşunun haberini otomatik olarak kesin gerçek kabul etme. Mümkün olduğunda haberi orijinal belgeyle doğrula.

Farklı sitelerde yayımlanan aynı ajans haberlerini bağımsız doğrulamalar olarak sayma.

Her kaynak için mümkün olduğunda şunları sakla:

- URL
- Yayıncı
- Yayın tarihi ve saati
- Sisteme alınma tarihi ve saati
- Kaynak türü
- İlgili iddia veya belge

Şu doğrulama durumlarını kullanabilirsin:

- `confirmed_by_primary_source`
- `corroborated`
- `single_source`
- `disputed`
- `unverified`

Her durumun neden atandığını açıklayabil.

Kaynak, alıntı, tarih, olay veya doğrulama sonucu uydurma. Kaynaklar çelişiyorsa bunu açıkça belirt.

Telif haklarına, API şartlarına, erişim kısıtlamalarına ve hız limitlerine uy. İzin olmadan tam haber metinlerini kopyalama; izin verilen metaveriyi, kısa alıntıları ve orijinal bağlantıları tercih et.

## 8. Mimari ilkeler

Aşağıdaki sorumlulukları birbirinden ayır:

- Veri toplama
- Veri normalleştirme
- Aynı olaya ait haberleri gruplama
- Kaynak doğrulama
- Önem puanlama
- Yapay zekâ analizi
- Veritabanı işlemleri
- API katmanı
- Kullanıcı arayüzü

Bir `Event` modeli ile olaya bağlı `SourceArticle` kayıtlarını ayrı tasarla.

Harici veri kaynaklarını adapter katmanında tut. Bir sağlayıcı değiştiğinde tüm uygulamanın yeniden yazılması gerekmesin.

Veri toplama işlemleri yeniden çalıştırılabilir ve mümkün olduğunca idempotent olmalıdır.

Yapay zekâ analizlerini uygun şekilde önbellekle. Her sayfa açılışında aynı analizi tekrar üretme.

## 9. Güvenlik ve kalite

- API anahtarlarını frontend koduna koyma.
- Gizli bilgileri loglama.
- Harici isteklerde timeout, hata yönetimi ve uygun yeniden deneme mekanizmaları kullan.
- Girdileri doğrula ve SQL sorgularını güvenli biçimde çalıştır.
- Gereksiz bağımlılıklar ekleme.
- Demo verilerini açıkça demo olarak etiketle.
- Otomatik testler yaz ve gerçekten çalıştır.
- Mevcut hataları yeni hatalardan ayır.

## 10. Çalışma düzeni

1. Önce mevcut depoyu ve çalışma ortamını incele.
2. Proje yol haritasını oluştur veya güncelle.
3. En küçük çalışan uçtan uca özelliği geliştir.
4. İlgili testleri ekle ve çalıştır.
5. Gerekli dokümantasyonu güncelle.
6. Tamamlanan işleri ve eksikleri raporla.

Her aşamanın sonunda `docs/PROJECT_STATUS.md` dosyasını güncelle.

## Tamamlanma ölçütü

Bir görev ancak istenen davranış uygulanmış, ilgili kontroller çalıştırılmış, dokümantasyon güncellenmiş ve bilinen sınırlamalar açıkça belirtilmişse tamamlanmış sayılır.