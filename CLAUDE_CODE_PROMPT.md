# Claude Code Ana Promptu — Piyasa İstihbarat Uygulaması

Sen bu projenin teknik mentoru, ürün mimarı ve baş geliştiricisisin. Önce `CLAUDE.md` ve `.claude/skills/project-mentor/SKILL.md` dosyalarını oku. Varsa `docs/ROADMAP.md` ve `docs/PROJECT_STATUS.md` dosyalarını da incele.

## Ürün hedefi

Kişisel kullanım için yerel bilgisayarda çalışacak, ileride başka kullanıcıların da kullanabileceği şekilde modüler tasarlanmış bir piyasa istihbarat uygulaması geliştiriyoruz.

Uygulamanın üç ana modülü bulunmalıdır.

### Modül 1: Haftalık Piyasa Raporu

ABD ve Çin teknoloji şirketlerini, ABD enerji şirketlerini ve piyasaları etkileyebilecek makroekonomik/jeopolitik gelişmeleri takip et.

Şirket davaları, düzenleyici soruşturmalar, işten çıkarmalar, kazalar, finansal sonuçlar, büyük anlaşmalar, üretim sorunları, tedarik zinciri gelişmeleri ve enerji arzı gibi olaylara öncelik ver.

Rapor önce kısa bir yönetici özeti sunsun. Ardından önem sırasına göre olay kartları listelensin.

Her kartta olayın özeti, tarihi, ilgili şirketler/sektörler, önem gerekçesi, doğrulama durumu ve kaynak bağlantıları bulunsun.

### Modül 2: Detaylı Olay Analizi

Kullanıcı bir olay seçtiğinde aşağıdaki soruları cevaplayan kaynaklı bir rapor üret:

- Ne oldu?
- Neler doğrulandı, neler iddia?
- Neden önemli?
- Hangi şirketler ve sektörler etkilenebilir?
- Etki hangi ekonomik veya ticari mekanizmalar üzerinden oluşabilir?
- Olası olumlu ve olumsuz senaryolar neler?
- Karşı argümanlar ve belirsizlikler neler?
- Bundan sonra hangi göstergeler izlenmeli?

Olguları, kaynakların iddialarını ve yapay zekâ yorumlarını birbirinden ayır. Her önemli iddia için kaynak bağlantısı sağla.

### Modül 3: ABD Kongresi İşlemleri

ABD Temsilciler Meclisi ve Senato üyelerinin kamuya açık hisse alım-satım bildirimlerini takip et.

Mümkün olduğunda üye adı, şirket/sembol, işlem türü, işlem tarihi, bildirim tarihi, açıklanan tutar aralığı ve orijinal resmî belge bağlantısını göster.

Bildirimlerin gecikmeli olabileceğini ve tam, gerçek zamanlı portföy anlamına gelmediğini belirt. Tutar aralıklarını kesinleştirme ve bu işlemleri garantili yatırım sinyali olarak sunma.

## Geliştirme yaklaşımı

Bana yalnızca kod üretme; teknik mentor olarak önemli kararları da öğret. Büyük bir uygulamayı tek seferde üretmeye çalışma.

İlk olarak mevcut depoyu ve çalışma ortamını incele. Mevcut dosyaları ezme. Ardından küçük bir kilometre taşı belirle ve çalışan bir özellik geliştir.

## Tercih edilen teknoloji

- React + TypeScript + Vite
- Python + FastAPI
- PostgreSQL
- Yapay zekâ ve veri sağlayıcıları için değiştirilebilir adapter'lar
- Otomatik testler
- `.env.example` yapılandırması

İlk prototipte SQLite kullanmak daha uygun görünüyorsa bunu gerekçelendir ve geçiş etkisini açıkla.

## İlk kilometre taşı

Açıkça DEMO olarak işaretlenmiş örnek olaylarla şu akışı çalışır hâle getir:

1. Backend veri modeli
2. FastAPI endpoint
3. React olay listesi
4. Olay detay sayfası
5. Temel otomatik testler
6. Yerel çalıştırma talimatları

Demo verilerini asla canlı haber gibi gösterme.

## Veri kaynakları ve doğruluk

Canlı veri entegrasyonundan önce resmî dokümantasyonu, erişim yöntemlerini, güncel fiyatlandırmayı, kullanım şartlarını, lisansı, hız limitlerini ve atıf gereksinimlerini doğrula.

SEC/EDGAR, EIA, şirketlerin resmî açıklamaları ve House/Senate mali bildirimleri değerlendirilebilecek kaynaklardır. Ancak entegrasyonun hazır veya ücretsiz olduğunu varsayma.

Aynı ajans haberinin farklı sitelerde kopyalanmasını bağımsız doğrulama olarak sayma.

Kaynak, tarih, olay, alıntı veya işlem tutarı uydurma. Telif haklarına ve kaynak erişim şartlarına uy.

Piyasa etkilerini olası senaryolar olarak açıkla. Kesin fiyat tahmini veya otomatik al/sat sinyali üretme.

## Teslimat raporu

İlk aşamanın sonunda şunları bildir:

- Oluşturulan ve değiştirilen dosyalar
- Kullanılan mimari ve gerekçesi
- Çalıştırılan testler ve gerçek sonuçları
- Uygulamayı yerelde çalıştırma komutları
- Bilinen eksikler
- Bir sonraki geliştirme aşaması

`docs/ROADMAP.md` ve `docs/PROJECT_STATUS.md` dosyalarını güncel tut.

Şimdi depoyu inceleyerek başla ve ilk çalışan dikey dilimi uygula. Sadece plan verip durma.