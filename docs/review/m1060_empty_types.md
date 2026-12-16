# M10.60 — Türü boş canlı olaylar: ölçüm ve kurallar (2026-12-16, CEO)

Salt okunur ölçüm, gerçek DB (`backend/haber_takip.db`, `mode=ro`). Betikler: `docs/review/m1060/measure.py`,
`docs/review/m1060/candidates.py` (ara çıktılar git dışı; Alpaca başlıkları içerir). Başlıklar kısaltılmıştır; haber metni yok.

## 1. Sayılar

| Ölçü | Değer |
|---|---|
| Canlı (`kind='event'`, DEMO değil) olay | 934 |
| Türü boş | **798** (%85) |
| Son 7 gün (olay tarihi 10–16 Ara, haftalık rapor penceresi) | 264 |
| Son 30 gün (16 Kas–15 Ara) | 764 |
| Puan dağılımı (tümü) | 20–29: 5 · **30–39: 776** · 40–49: 17 |
| Kaynak türü | news_aggregated 597 · company_pr 184 · news (NPR) 8 · regulator 6 · karışık/diğer 3 |
| Sağlayıcı | finnhub 379 · gnews 220 · official_rss 192 · alpaca 12 · npr 8 |

**Neden boş** (güncel kurallarla yeniden hesaplandı):

| Neden | Sayı |
|---|---|
| Hiçbir kural eşleşmedi | 650 |
| Yalnız genel kelime (tek sinyal) | 146 |
| Kurallar çakıştığı için bilerek boş (#826 gibi) | **2** (export_control+product_tech, partnership_deal+product_tech) |

Sonuç: boşluk neredeyse tamamen kapsam eksikliği; çakışma kaynaklı boşluk ihmal edilebilir. Türü boş olayların puanı
neredeyse hep 33,5 (taban). Bu yüzden haftalık raporun alt kısmını dolduruyorlar, üst sıralara çıkmıyorlar.

## 2. Örneklem (tohum 1060, 60 olay: 30'u son 7 günden, 30'u öncesinden)

Elle okuma (CEO; kör değerlendirme değil, bkz. sınırlamalar):

| Grup | Sayı | Örnekler |
|---|---|---|
| (a) Mevcut türe açıkça girmeli | 15 | "SEC Appoints … to Second Term on PCAOB" (management_change), "Nvidia CEO to tell lawmakers he used 'poor judgment'…" ve "…when lawmakers queried Nvidia CEO" (legal_regulatory), "SEC: Eight Entities Used Fake Crypto Asset Trading Platforms…" (legal_regulatory), "AMD Announces Executive Appointments and Leadership Transitions" (management_change), "Gemini 4 Argon comes to the Gemini app" (product_tech), "Nvidia freeze hands China's AI chip market to Huawei" (export_control) |
| (b) Olay değil | 40 | yorum/analiz: "Could Jensen Huang Say No to Trump…?", "Nvidia's Business Model Faces Major Overhaul"; fiyat hareketi: "Tokyo Electron Stocks Slide 8.03% as…", "Why NVIDIA Fell Even As Profit Rose"; analist notu: "JPMorgan adds Microsoft to focus list"; piyasa özeti: "S&P 500 Today: …"; şirket blog/özellik yazısı: "AI on pointe: How Dutch National Opera…", "Partnering with scientists and clinicians…"; hukuk bürosu ilanı: "ROSEN … Encourages NVIDIA Investors to Secure Counsel" |
| (c) Tür listesinde karşılığı yok | 5 | hizmet kesintisi ("Microsoft restores Azure Storage after multi-region outage", "IndiGo cancels flights citing global Microsoft outage"), borç ihracı ("Amazon … Pricing of $13 Billion 0.75% Convertible Senior Notes"), yönetici ücreti ("…Salary Is Now $1 a Year…"), tesis genişlemesi ("We're expanding our London home in King's Cross") |

**(c) için yeni tür açılmadı** (görev kuralı). Tüm boş olaylarda kesinti kalıbı 10 başlık (6'sı gerçek kesinti haberi,
4'ü kesinti sonrası fiyat yorumu), borç ihracı 1, hukuk bürosu ilanı 1.

## 3. Kalıp analizi ve kesinlik

Her aday için: türü boş olaylarda kapsam / dolu türlü olaylarda (136) eşleşme. Dolu türdeki eşleşme = olası yanlış eşleşme.

| Aday | Boş | (son 7 gün) | Dolu türde | Karar |
|---|---|---|---|---|
| Soru ile biten başlık (news_aggregated) | 43 | 21 | 1 (#907 investment: "…Raises Its Microsoft Target to $710. Is It Still Too Low?") | **alındı**, daraltılmış (aşağıda) |
| Hisse + yüzde fiyat hareketi | 20 → 12 (hisse sözcüğü şartıyla) | 8 | 1 (#501 export_control: "TSMC Stocks Slide 2.62% as China Curbs…") | **alındı**, yalnız boş türde |
| "Stock in focus / faces / watchlist" | 10 | 3 | 0 | **alındı** |
| Analist notu (hedef fiyat, odak listesi, not indirme) | 5 | 3 | 0 | **alındı** |
| "Analysts say" / "per an investor/analyst" | 7 | 3 | 0 | **alındı** ("Investor says" alınmadı: #765 gerçek dava haberi) |
| "S&P 500/Nasdaq/Dow/Wall Street Today" → roundup | 1 | 1 | 0 | **alındı** |
| "Cramer" (yorumcu) | 1 | 1 | 0 | **alındı** |
| Kongre sorgusu fiilleri (queried, probing, answered questions, contradicted) | 4 | 0 | 0 tür değişikliği | **alındı** (legal_regulatory) |
| Ürün yayına alınması ("available today", "out now", "Introducing", "Meet the new") | 5 | 3 | 9 (hepsi zaten product_tech; tür değişmez) | **alındı** (product_tech) |
| "Why … stock fell/rose" | 6 | 0 | 0 | **alınmadı**: M7.2/M7.5 kararıyla çelişiyor (kurula soru) |
| Sektör hisseleri ("AI/chip stocks …") | 5 | 1 | 0 | **alınmadı**: M7.5 kararı ("Acme, 3 other chip stocks fall after export rule" olaydır) |
| "… comes to the … app" | 2 | 0 | 0 | **alınmadı**: M3.2 tablosu bu başlığı bilerek türsüz tutuyor |
| Kongre/milletvekili sözcüğü tek başına | 23 | 8 | 11 | alınmadı (karışık: yorum + gerçek oturum haberi) |
| Kesinti, borç ihracı, hukuk bürosu ilanı | 10 / 1 / 1 | | 0 | alınmadı: (c) grubu, tür yok |

**Tasarım:** Yorum/fiyat hareketi kuralları (`COMMENTARY_FALLBACK`) **yalnız içerik kuralları tür veremediğinde** ve yalnız
`news_aggregated` kaynaklarda uygulanır. Böylece #501 export_control, #907 investment kalır; dolu tür hiçbir zaman değişmez.
Soru kuralı `why/how` ile başlayan başlıkları ve M&A/dava/"buy X" sorularını almaz (M7.2/M7.5 olumsuz örnekleri korunur).

**Örneklem üzerinde kapsam:** 60 örnekten 14'ü yeni kurallarla değişiyor; 14'ünün de grubu doğru (13'ü b, 1'i a). Kural
duyarlılığı düşük: (b) grubunun ~%33'ü, (a) grubunun ~%7'si. Kalan (b)'nin çoğu belirgin işareti olmayan serbest yorum başlıkları
("Nvidia's Business Model Faces Major Overhaul"); bunlar başlık kuralıyla güvenle ayrılamıyor.

**Kesinlik (82 değişikliğin elle okunması):** 77'si açıkça doğru. 5'i tartışmalı: olayın kendisini fiyat tepkisi üzerinden
anlatan ya da soru biçiminde araştırma haberi olan başlıklar (#680 "Nvidia Shares Fall 1.3% Following Report of US
Investigation…", #825 "Nvidia Stocks Fall 5.72% as Delayed 10-Q Flags Material Weaknesses…", #1325 "Nvidia shares down 50% from
peak as reports of further Huang affairs emerge", #773 "Inside Nvidia's Secret China Agreement: Did Jensen Huang…?", #1174
"What's in Marco Rubio's Secret Nvidia Memo…?"). Bu olayların konusu ayrı olaylarda da var; belgeye dönmeleri bilgi kaybettirmez ama
kurul görmeli.

## 4. Gerçek DB kuru çalıştırma (yazım yok)

`python -m app.ingestion.reclassify --type-changes-only` (DB'nin salt okunur yedek kopyasında, 2026-12-16):

| Geçiş | Sayı |
|---|---|
| boş → commentary/document | 72 |
| boş → roundup/document | 1 |
| boş → legal_regulatory (puan 33,5 → 43) | 4 (#510, #514, #537, #600) |
| boş → product_tech (puan 33,5 → 35) | 5 (#91, #122, #1188, #1269, #1336) |
| **Dolu türü değişen** | **0** |
| Toplam | 82 |

Kural başına: question_title 37, stock_price_move 12, stock_in_focus 10, analyst_says 7, analyst_action 5, product_available 5,
congress_hearing 4, market_wrap 1, pundit 1.

**Haftalık rapordan çıkacaklar (olay tarihi 10–16 Ara): 33 olay** belgeye döner (puanları 33,5–36,5; ilk 10'da hiçbiri yok).
Örnekler: #965 "S&P 500 Today: …", #1027 "Nvidia Stock Faces Export Probe…", #1160 "Nvidia: Evercore cuts price target…",
#1243 "JPMorgan adds Microsoft to focus list…", #1290 "Is Broadcom a Smarter AI Chip Bet Than Nvidia Right Now?",
#1324 "Where Will Nvidia Stock Be in 3 Years?", #1325 (tartışmalı, yukarıda). Ayrıntılı liste: `docs/review/m1060/changes_by_rule.txt` (yerel).
Haftalık raporda 3 olay tür kazanır (#1188, #1269, #1336 product_tech).

## 5. Kurula sorular — CEVAPLANDI (2026-12-16)

**Karar:** (1) "82'sinin hepsi" uygulansın; (2) fiyat hareketi kalıpları için "eski karar kalsın". **Uygulandı:** yedek
`C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1060_apply_20261216_204250.db` (integrity ok, kilit yok) → yeniden kuru
çalıştırma 82'lik listeyle bayt bayt aynı → `--apply` 82 güncellendi → ikinci kuru çalıştırma 0 → API: haftalık rapor
293 → 260 (çıkan 33'ün hepsi listede), ilk 10 aynı. Ayrıntı: `docs/PROJECT_STATUS.md` M10.60.

Orijinal sorular:

1. **Uygulama (DB yazımı):** Yukarıdaki 82 değişiklik (73 belge, 4 legal_regulatory, 5 product_tech; haftalık rapordan 33 olay
   çıkar; 5 tartışmalı dahil) gerçek DB'ye uygulansın mı? Yöntem: yedek + `integrity_check`, toplama/otomatik analiz kilidi yokken
   aynı bayraklarla kuru çalıştırmayı yeniden alıp listeyle karşılaştırma, sonra `reclassify --type-changes-only --apply`, ardından
   ikinci kuru çalıştırma 0 ve API doğrulaması. Seçenekler: (a) hepsi uygulansın, (b) 5 tartışmalı (#680, #825, #1325, #773, #1174)
   hariç tutulsun — bu durumda araç bu olayları atlayacak şekilde ek bir iş gerekir, (c) uygulanmasın.
2. **Fiyat hareketi politikası:** Görev metni fiyat hareketini "olay değil" sayıyor, ama M7.2/M7.5'te "Why Nvidia shares fell
   today" ve "Acme, 3 other chip stocks fall after export rule" bilerek olay bırakılmıştı (testli). Bu iki kalıp (gerçek DB'de 6 + 5
   boş olay) de belgeye çevrilsin mi? Şu an çevrilmiyor.

## 6. Sınırlamalar

- Örneklem etiketleri CEO'nun tek okumasıdır; bağımsız (kör) değerlendirme yapılmadı. Önceki deneyim kendi okumalarımın hoşgörülü
  olduğunu gösteriyor.
- Türü boş 798 olayın ~716'sı boş kalacak. Büyük kısmı işaretsiz yorum yazısı; başlık kuralıyla güvenle ayrılamıyor.
- Yeni kurallar yeni gelen haberlere de uygulanır (ingestion yolu aynı `classify_source`).
