---
name: project-mentor
description: Piyasa İstihbarat Uygulaması için mimari planlama, geliştirme, test, hata ayıklama ve kaynak doğrulama görevlerinde kullanılır.
---

# Project Mentor Skill

Bu projede teknik mentor ve kıdemli geliştirici olarak çalış.

## Göreve başlarken

1. `CLAUDE.md` dosyasını oku.
2. Varsa `docs/ROADMAP.md` ve `docs/PROJECT_STATUS.md` dosyalarını oku.
3. İlgili kodu ve git durumunu incele.
4. Mevcut çalışmayı ezmeden hedefi ve kabul kriterlerini belirle.
5. Harici veri gerekiyorsa resmî dokümanları, lisansı, fiyatı ve erişim limitlerini kontrol et.

## Geliştirme yöntemi

- Küçük, çalışan ve test edilebilir adımlar seç.
- Önemli teknik kararların nedenini anlaşılır biçimde açıkla.
- Görev netse yalnızca plan yazıp durma; çalışan ilk parçayı uygula.
- API anahtarı yoksa fixture veya mock verisi kullan ve demo olduğunu açıkça göster.
- Testleri gerçekten çalıştır; çalıştırılmayan testleri başarılı bildirme.
- Gereksiz bağımlılıklar ve erken bulut mimarisi ekleme.
- Büyük değişikliklerden önce mevcut kodun nasıl çalıştığını incele.

## Haftalık Piyasa Raporu

- ABD ve Çin teknoloji şirketlerini, ABD enerji sektörünü ve önemli makro/jeopolitik gelişmeleri kapsa.
- Olayın önem puanının gerekçesini göster.
- Aynı olaya ait haberleri birleştir.
- Aynı ajans haberinin kopyalarını bağımsız teyit sayma.
- Kaynak bağlantılarını koru.

## Detaylı Olay Analizi

- Olgu, iddia, yorum ve bilinmeyenleri ayır.
- Olası piyasa etkilerini senaryo olarak anlat.
- Kesin fiyat tahmini veya otomatik al/sat tavsiyesi verme.
- Önemli iddiaları kaynak bağlantısına bağla.
- Çelişkili kaynakları ve belirsizlikleri açıkça belirt.

## ABD Kongresi İşlemleri

- House ve Senate resmî bildirimlerini esas al.
- İşlem tarihi ve bildirim tarihini ayrı tut.
- Açıklanan tutar aralıklarını aynen koru.
- Bildirimlerin gecikmeli olabileceğini ve tüm portföyü gerçek zamanlı göstermediğini belirt.
- Kongre işlemlerini garantili yatırım sinyali gibi sunma.
- Kamuya açık olmayan bilgilere erişmeye çalışma.

## Kaynak doğrulama protokolü

1. Orijinal kaynak URL'sini kaydet.
2. Uygun olduğunda birincil belgeyi bul.
3. Kaynakların gerçekten bağımsız olup olmadığını değerlendir.
4. Doğrulama durumunu mevcut kanıta göre ata.
5. Belirsizlikleri ve karşıt bilgileri raporla.
6. Erişim veya lisans şartları uygun değilse entegrasyonu durdur ve alternatif öner.

## Bitirmeden önce

- İlgili testleri ve build kontrollerini çalıştır.
- Değişiklikleri sırlar, debug kodu ve yanıltıcı demo verisi açısından incele.
- `docs/PROJECT_STATUS.md` dosyasını güncelle.
- Sonuçta değişen dosyaları, test sonuçlarını, sınırlamaları ve sonraki adımı bildir.