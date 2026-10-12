# Proje Durumu

_Son güncelleme: 2026-10-12 — M2 tamamlandı._

## Mevcut durum

M1 (ilk dikey dilim) ve M2 (filtreler + olay gruplama) çalışıyor: FastAPI + SQLite + React, tamamı **DEMO (kurgusal)** veriyle. Canlı veri kaynağı, AI analizi ve Kongre modülü henüz yok.

## Doğrulananlar (gerçekten çalıştırıldı — M2 sonu)

- Backend: `pytest` → **47 test geçti** (M1'den 16 + M2'den 31: filtreler, gruplama kuralları, gruplama servisi/idempotentlik, kolon ekleme, öneri endpoint'i).
- Frontend: `vitest` → **10 test geçti** (M1'den 3 + M2'den 7); `tsc -b && vite build` başarılı.
- `oxlint`: 1 uyarı (`App.tsx`: `parseRoute` bileşen dosyasından export ediliyor — M1'den beri var; hata değil). _Not: M1 raporunda "temiz" yazılmıştı, bu doğru değildi._
- Elle duman testi (gerçek uvicorn, mevcut SQLite dosyası üzerinde): `level`, `company`+`date_from`, ters tarih aralığı (422 + Türkçe mesaj), boş sonuç, `/api/grouping/suggestions`, kaynak `title` alanı doğrulandı.
- **Tarayıcıda görsel kontrol yapılmadı**; filtre arayüzü yalnızca bileşen testleriyle ve build ile doğrulandı.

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
| `level` | `high` (≥70), `medium` (40–<70), `low` (<40) |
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

## Varsayımlar

- Zaman damgaları UTC, saat dilimsiz saklanır; arayüz tarayıcı saatine çevirir.
- Yönetici özeti şu an şablon metindir (AI üretimi değil).
- Demo URL'leri `example.com` altındadır; gerçek habere işaret etmez.

## Bilinen eksikler

- Canlı haber/SEC/EIA entegrasyonu yok; kullanım şartları, fiyat, hız limitleri henüz doğrulanmadı (M4).
- Gruplama girdisi (`ArticleCandidate`: şirketler, olay türü, olay tarihi) şimdilik çağıranın verdiği yapılandırılmış alanlardır; metinden şirket/olay türü çıkarımı yoktur. Aynı olay farklı `event_type` etiketiyle gelirse (ör. `lawsuit` / `regulatory_probe`) birleşmez — bilinçli muhafazakârlık, yanlış birleşmeyi önler ama kaçırılmış eşleşme riski taşır.
- Sayı karşılaştırması basittir (rakam dizileri; para birimi/birim ve yazıyla yazılmış sayılar anlaşılmaz). Eşik değerleri (2 gün, 0.5) gerçek veriyle ayarlanmadı.
- Belirsiz eşleşmeler yalnızca API'den listelenir; onaylama/birleştirme arayüzü ve işlemi yok.
- Detay ekranı M3'ün 10 bölümlü analizini ve AI adapter'ını içermiyor. Yönetici özeti şablon metin.
- Kongre modülü yok; House/Senate erişim yöntemi ve kullanım şartları araştırılmadı (M5).
- Alembic migration, kimlik doğrulama, Docker yok (bilinçli). Git deposu yok.

## Sonraki adım

M3: yapılandırılmış analiz şeması (olgu / kaynak iddiası / yapay zekâ yorumu / bilinmeyen ayrımı), değiştirilebilir AI adapter arayüzü + **mock sağlayıcı**, analiz önbelleği ve 10 bölümlü detay ekranı. Gerçek AI servisi ancak sen onayladıktan ve maliyet/şartlar doğrulandıktan sonra bağlanacak.
