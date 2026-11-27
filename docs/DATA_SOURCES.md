# Veri Kaynakları

_Son güncelleme: 2026-11-27 (M4.1: kaynak ritmi ve bayatlık eşikleri; M4-1c: bağımsız editoryal kaynak araştırması + GNews kayıtlı veri analizi)._ Bilgiler resmî sayfalardan o tarihte okunmuştur; koşullar değişebilir, canlıya almadan önce yeniden kontrol edin. Hukuki görüş değildir._

**Etiketler:** ✅ resmî dokümandan doğrulandı · 🟡 bilgi tabanından / dolaylı kaynaktan, resmî sayfada teyit edilemedi · ❌ doğrulanamadı.
**Canlı doğrulama durumu (2026-10-13):** **SEC EDGAR**, **EIA (yalnızca `WCESTUS1`)**, **resmî duyuru akışları (SEC basın bültenleri, Federal Reserve)** ve **5 şirket haber odası/IR akışı (NVIDIA, AMD, Microsoft, Google, Apple)** gerçek istekle doğrulandı. **Alpha Vantage `NEWS_SENTIMENT` ücretsiz anahtarla ÇALIŞMIYOR** (canlı kanıtlandı: premium). **GDELT üç denemede de HTTP 429 verdi; hiç makale alınamadı.** Haber kaynağı araştırması: "M3.0" ve "M3.2" bölümleri. **M3.2 sonucu: bağımsız editoryal haber kaynağı HÂLÂ ÇALIŞMIYOR** (Guardian şartları otomasyona izin vermiyor). **M3.4: Finnhub canlı doğrulandı (HTTP 200, şema doküman ile uyumlu) ama yayıncı sayısı/`related` kalitesi ve URL'nin Finnhub yönlendirmesi olması nedeniyle sınırlı; harici AI için YASAK**.

## Özet tablo

| Kaynak | Anahtar | Ücretsiz kota | Varsayılan durum | Ne getirir | Doğrulama değeri |
|---|---|---|---|---|---|
| SEC EDGAR | Yok; **tanımlayıcı User-Agent zorunlu** | Anahtarsız; en fazla 10 istek/sn ✅ | `SEC_USER_AGENT` yoksa kapalı | Şirket bildirimleri (8-K, 10-K, 10-Q, 6-K, 20-F) | Birincil belge |
| EIA Open Data v2 | Ücretsiz anahtar | Sayısal limit dokümante edilmemiş ❌ | `EIA_API_KEY` yoksa kapalı | Haftalık ABD ham petrol stokları (`WCESTUS1`, doğrulanmış tek seri) | Resmî veri (gösterge, olay değil) |
| Alpha Vantage | Ücretsiz anahtar | 25 istek/gün ✅ | **`NEWS_SENTIMENT` ücretsiz anahtarda premium kapılı ✅ (canlı)**; `ALPHA_VANTAGE_ENABLED=true` gerekir | (premium planda) haber başlıkları | Doğrulanmış sayılmaz |
| Finnhub `company-news` | Ücretsiz anahtar (**kullanıcı alır**) | 60 istek/dk + 30/sn tavan ✅ (canlıda başlıkla görüldü) | **`FINNHUB_API_KEY` yoksa kapalı**; **canlı doğrulandı 2026-10-15** | Şirket haberi başlığı/URL/yayıncı (toplayıcı) | `news_aggregated`: bağımsız sayılmaz |
| GDELT DOC 2.0 | Yok | 5 sn'de 1 istek (429 mesajından) 🟡 | **Varsayılan kapalı** (`GDELT_ENABLED`) | Haber keşfi (başlık, URL, alan adı) | Doğrulanmış sayılmaz |
| GNews `search` | Ücretsiz anahtar (**kullanıcı alır**) | 100 istek/gün, saniyede 1 istek, istek başına 10 makale, **12 saat gecikme** ✅ (resmî) | **Varsayılan kapalı** (`GNEWS_ENABLED`); tek canlı istek 2026-11-17 HTTP 200 | Haber başlığı, URL, yayıncı, yayın zamanı (toplayıcı) | `news_aggregated`: bağımsız teyit sayılmaz |

## 1) SEC EDGAR

- **Erişim:** `https://www.sec.gov/files/company_tickers.json` (ticker→CIK) 🟡 ve `https://data.sec.gov/submissions/CIK##########.json` ✅ (son bildirimler, sütunlu dizi; "en az 1 yıl veya 1000 bildirim"). Bildirim bağlantısı: `https://www.sec.gov/Archives/edgar/data/{cik}/{accession_nodash}/{belge}`.
- **Anahtar:** gerekmez ✅ ("authentication or API keys" yok). CORS desteklenmez ✅ (zaten yalnızca backend çağırır).
- **Kota / adil erişim:** en fazla **10 istek/sn**, SEC bunu düşürebilir ✅. Otomatik isteklerde **ad + e-posta içeren User-Agent** gerekir ✅. Botnet/otomatik tarama araçları yasak ✅. Biz sıralı, 0,2 sn aralıklı ≈ 5 istek/sn ile çalışırız.
- **Kapsam:** her bildirimin form türü, `filingDate`, `reportDate`, `acceptanceDateTime`, `items` (8-K kalem kodları), `primaryDocument` (🟡 alan adları SEC'in bilinen biçiminden; sütunlu yapı ✅). Haber değil, **şirketin kendi bildirimi**.
- **Güncelleme gecikmesi:** tipik < 1 sn, yoğun saatlerde daha uzun ✅.
- **Sınırlar:** bildirim *içeriği* çekilmez (yalnızca üst veri ve kalem kodu); olayın anlamı M3 analizine kalır. `reportDate` boş olabilir. Yabancı ihraççılar (BABA) için 6-K/20-F'de kalem kodu yoktur → genel etiket.
- **Kullanım:** kamu verisi; SEC "Privacy and Security Policy" ve Developer FAQ'ya uyulmalı ✅ (ayrıntısı okunmadı).
- **Canlı doğrulama:** ✅ **2026-10-12, NVDA, tek deneme (yeniden deneme kapalı):**
  - `company_tickers.json` → HTTP 200 (≈799 KB); alanlar `cik_str`, `ticker`, `title` beklendiği gibi. Bu dosya SEC'in "Accessing EDGAR Data" sayfasında da listeli ✅.
  - `data.sec.gov/submissions/CIK0001045810.json` → HTTP 200 (≈160 KB). `filings.recent` sütunlarında `accessionNumber`, `filingDate`, `reportDate`, `acceptanceDateTime` (`…T…000Z`), `form`, `primaryDocument`, `items` **mevcut ve dolu** (8-K için `reportDate` dolu, 10-Q için dönem sonu; `items` 8-K'de `"2.02,9.01"` gibi, 10-Q'da boş). Bu alan adları SEC'in resmî sayfasında **geçmiyor**; yalnızca canlı yanıtla doğrulandı.
  - Oluşturulan bildirim URL'si (`/Archives/edgar/data/{cik}/{accession_nodash}/{primaryDocument}`) HTTP 200, `text/html`, içerikte şirket adı geçiyor ✅.
  - Toplam 5 istek (2 + belge kontrolü 1 + tekrar çalıştırma 2), ≥0,2 sn aralıkla; 429/403 yok.
- **Bu uygulamada doğrulama durumu:** bildirim `primary_filing` olarak işlenir → `confirmed_by_primary_source`. Bu, **belgenin EDGAR'da bulunduğunu** gösterir; şirketin iddialarının doğru olduğunu garanti etmez (gerekçe metnine eklendi).

## 2) EIA Open Data (API v2)

- **Erişim:** `https://api.eia.gov/v2/{rota}/data/` ✅. Parametreler: `api_key`, `frequency`, `data[]`, `facets[...][]`, `sort[0][column|direction]`, `length`, `offset`, `start`, `end` ✅. JSON yanıtı en fazla **5000 satır** ✅. Rota meta verisi: `/v2/{rota}/`, facet değerleri: `/v2/{rota}/facet/{facet}/` ✅.
- **Anahtar:** ücretsiz kayıt, anahtar e-postayla gelir, **URL sorgusunda** gönderilir ✅.
- ⚠️ **Yanıt anahtarı geri yansıtır:** resmî doküman ve canlı yanıt, `request.params.api_key` içinde anahtarı yanıta koyar ✅✅. Bu yüzden yanıt gövdesi asla loglanmaz/saklanmaz; ham kayda yalnızca seçilmiş satır alanları girer (testle doğrulandı).
- **Hata biçimi:** JSON `error` + `code` ✅; Ekim 2025 (v2.1.10) sonrası HTTP durum kodu gövdedeki hatayla uyumlu ✅ (eski sürümlerde 200 + hata gövdesi olabilirdi; adaptör ikisini de ele alır).
- **Kota:** istek/sn ve istek/saat sınırı vardır, aşılırsa anahtar geçici askıya alınır; **sayısal değerler yayımlanmamış** ❌. Biz seri başına 1 istek, ≥1 sn aralık, en az 60 dk arayla çalışırız. (Üçüncü taraf kaynaklar ≈ saniyede 5 patlama / saatte 9000 diyor; resmî değil.)
- **Lisans:** EIA içeriği kamu malı; **atıf istenir** ("Source: U.S. Energy Information Administration"); logo/marka izinsiz kullanılamaz ✅.

### Canlı doğrulama (2026-10-12) — kontrollü, yeniden deneme yok

| Kontrol | Sonuç |
|---|---|
| Rota meta verisi `GET /v2/petroleum/stoc/wstk/` | **HTTP 200**, rota geçerli. Frekans: yalnızca `weekly` (`YYYY-MM-DD`); facet'ler: `duoarea`, `product`, `process`, `series`; veri kolonu: `value`; `startPeriod` 1982-08-20, `endPeriod` 2026-10-02 |
| Seri listesi `GET /v2/petroleum/stoc/wstk/facet/series/` | **HTTP 200**, 205 seri. **`WCESTUS1` mevcut:** "U.S. Ending Stocks excluding SPR of Crude Oil (Thousand Barrels)" |
| Veri `GET /v2/petroleum/stoc/wstk/data/` (`frequency=weekly`, `data[0]=value`, `facets[series][]=WCESTUS1`, `sort` period desc, `length=3`) | **HTTP 200**, `total` 2297 (tüm tarihçe), 3 satır döndü |
| Satır alanları | `period`, `duoarea` (NUS), `area-name` (U.S.), `product` (EPC0), `product-name`, `process` (SAX), `process-name`, `series`, `series-description`, `value` (**metin**, örn. `"424134"`), `units` (`"MBBL"`) |
| Üst düzey yanıt | `apiVersion`, `ExcelAddInVersion`, `request` (**anahtar içerir**), `response` (`total`, `dateFormat`=`YYYY-MM-DD`, `frequency`=`weekly`, `data`) ve dokümanda geçmeyen **`warnings`** |
| `warnings` içeriği | Her yanıtta "incomplete return — API en fazla 5000 satır döndürebilir" uyarısı; `length=3` ve `total=2297` iken bile geliyor → bu durumda **geçersiz** (adaptör satır sayısı sınıra yaklaşmadıkça yok sayar, diğer notları kaydeder) |
| Gecikme | 0,2–3,1 sn |

Gözlenen değerler (MBBL = bin varil): 2026-10-02 → 424 134; 2026-09-25 → 427 320; 2026-09-18 → 426 398.

- **Seri seçimi:** `WCESTUS1` (SPR hariç ABD ticari ham petrol stoku) piyasa yorumlarında en çok izlenen haftalık stok serisidir. `WCRSTUS1` (SPR dahil) ve `WTTSTUS1` (ham + ürünler toplamı) da listede var; SPR politika kaynaklı oynadığı için `WCESTUS1` tercih edildi. Gerekçe ürün kararıdır, API'den çıkarım değildir.
- **Doğrulanmayanlar:** `WGTSTUS1`, `WDISTUS1` (rota listesinde bu turda kontrol edilmedi) ve `natural-gas/stor/wkly` / `NW2_EPG0_SWO_R48_BCF` **doğrulanmadı**; kodda `verified=False` işaretli, **varsayılan olarak çekilmez**.
- **Toplam gerçek EIA isteği:** 6 (3 keşif + 2 işleme + 1 ağ testi), hepsi 200.

### Veri modeli (uygulamada)
- **Kayıt türü `indicator`** (olay değil): varsayılan olay listesine ve yönetici özetine girmez; `kind=indicator` ile görünür; önem puanı yok.
- **Tarihler:** `period` = veri dönemi (**yalnızca tarih**, saat gösterilmez). EIA API'si **yayın zamanı vermez** → `published_at` API'de `null` ("Yayın tarihi mevcut değil"); sisteme alınma zamanı `ingested_at` ayrıdır.
- **Birim:** kaynak birimi (`MBBL`) aynen korunur; **birim dönüşümü yapılmaz**. Kaynak yanıtında birim yoksa birim uydurulmaz ve değişim hesaplanmaz.
- **Değişim:** uygulama hesaplar, kaynak alanı değildir: `Değişim = <dönem> değeri − <önceki dönem> değeri` (kaynak metinleri `Decimal` ile, float artefaktı yok); iki dönemin birimi aynı değilse hesaplanmaz. Formül ve iki değer claim metninde yazılır.
- **Doğrulama anlamı:** `confirmed_by_primary_source` = "Resmî belge/veri mevcut"; verinin kaynakta bulunduğunu gösterir, yorumunu değil.
- **Kaynak bağlantısı:** `https://www.eia.gov/petroleum/supply/weekly/` (Weekly Petroleum Status Report; sayfa varlığı ve ham petrol stoklarını kapsadığı doğrulandı). Veri noktası başına özel bir bağlantı yoktur; tüm noktalar aynı sayfaya bağlanır (`url_is_identity=false`, tekrar kimliği `WCESTUS1:<dönem>`).
- **Sınırlar:** `EIA_FETCH_ROWS` (varsayılan 6, 2–50) seri başına son N dönemi ister. EIA verisi sonradan revize edilebilir; bunun için aşağıdaki **revizyon takibi** vardır. Olay/gösterge kaydı (ilk alınan anlık görüntü) yeniden çalıştırmada değiştirilmez.

### Revizyon takibi (M2.7)

EIA aynı seri ve dönem için sonradan farklı değer (veya birim) döndürebilir. Uygulama bunu **sessizce ezmez**:

| Kavram | Nerede | Not |
|---|---|---|
| Seri, veri dönemi | `indicator_observations.series_id`, `.period` | dönem yalnızca tarihtir; (sağlayıcı, seri, dönem) tekildir |
| Değer ve birim (güncel) | `.value_text`, `.units` | kaynak metni aynen (ör. `"424134"`, `MBBL`); sayıya çevrilip kaydedilmez |
| İlk alınma zamanı | `.first_seen_at` | değer uygulamaya ilk ulaştığında; revizyonlarla değişmez |
| Son kontrol zamanı | `.last_checked_at` | seri+dönem en son **başarıyla** ne zaman kontrol edildi (başarısız istek güncellemez) |
| Son değişim | `.last_changed_at` | son revizyonun tespit zamanı |
| Revizyon geçmişi | `indicator_revisions` | `seq=0` ilk değer; sonrakiler revizyon: değer, birim, önceki değer/birim, tespit zamanı, tür, türetilmiş fark |
| Kaynak | `.source_ref` | resmî API referansı (**anahtarsız**; çağırmak için `api_key` gerekir) + `.description` (EIA seri adı) |

**Tespit kuralları** (`backend/app/indicators.py`; karşılaştırma `Decimal` ile, kaynak metni üzerinden):
- Aynı değer + aynı birim → revizyon **yok**, yalnızca `last_checked_at` güncellenir. `"424134"` ile `"424134.0"` aynı değerdir (sahte revizyon yok; saklanan metin değişmez).
- Farklı değer, aynı birim → yeni revizyon (`change_kind=value`) + türetilmiş fark (`yeni − eski`, işaretli, kaynak biçimiyle).
- Birim farklı → revizyon (`unit` veya `value_and_unit`) ve `data_quality=unit_changed`; **fark hesaplanmaz**, bu bir değer değişimi gibi gösterilmez. Bayrak kalıcıdır (sonraki değer revizyonları silmez).
- Kaynak değer vermiyor/sayısal değil → hiçbir şey ezilmez; yalnızca `last_check_issue=invalid_value`. Kaynak birim vermiyor → birim uydurulmaz, mevcut kayıt korunur; `last_check_issue=unit_missing`. Sonraki iyi kontrol bu geçici işareti temizler.
- API hatası, 429, boş yanıt, `error` gövdesi → gözlem adımına hiçbir satır gitmez; **hiçbir kayıt değişmez/silinmez**, `last_checked_at` bile güncellenmez.
- Aynı yanıtın yeniden işlenmesi → `unchanged`; yinelenen revizyon oluşmaz (`(observation_id, seq)` tekil).
- Olay penceresinden bağımsız: çekilen **tüm** geçerli dönemler gözlenir (revizyonlar genellikle son haftalarda olur); pencere dışı dönemler için olay oluşturulmaz.

**Türetilmiş haftalık değişim** kaynak alanı değildir: API yanıtında `observation.derived_weekly_change` olarak, iki dönemin **güncel** değerleriyle ve formülüyle ayrı verilir; birimler uyuşmuyorsa veya herhangi biri `unit_changed` ise hesaplanmaz. İlk alınan olay özetindeki değişim metni (claim) o anki değerlerin **anlık görüntüsüdür** ve değiştirilmez; revizyon varsa API özeti ona açık bir "[Revize edildi: …]" notu ekler.

**Raporlar ve revizyonlar:** bir dönem sonradan revize edilirse daha önce üretilmiş/okunmuş raporlar (ve ilk alınan değeri gösteren anlık görüntüler) bugünkü güncel değerden farklı olabilir. Geçmiş değerler silinmediği için her iki değer de her zaman izlenebilir.

**Tarih anlamları:** `detected_at` (tespit zamanı) revizyonun **yayın tarihi değildir** (EIA bunu vermez); arayüz ve API bunu yayın tarihi diye sunmaz. Olayın `published_at` değeri hâlâ `null`'dır.

## 3) Alpha Vantage — NEWS_SENTIMENT

- **Erişim:** `https://www.alphavantage.co/query?function=NEWS_SENTIMENT&tickers=...&apikey=...` ✅. Parametreler: `tickers` (birden çok ticker verilirse hepsi aynı makalede geçmeli), `topics`, `time_from`/`time_to` (`YYYYMMDDTHHMM`), `sort` (`LATEST` varsayılan), `limit` (varsayılan 50, en çok 1000) ✅.
- **Ücretsiz plan:** günde **25 istek** ✅; dakika limiti belirtilmemiş. Premium: dakikada 75–1200 istek ✅.
- **Kritik bulgu:** resmî dokümanda bu bölüm "**premium API function**" notu taşıyor ✅. Ücretsiz anahtarla çalışıp çalışmadığı **doğrulanamadı** ❌ (premium sayfası haber API'sinden söz etmiyor; ücretsiz anahtarı olmadan deneme yapılamadı). Bu yüzden entegrasyon **zorunlu değildir**: adaptör "premium/kota" yanıtlarını `unavailable` / `quota_exceeded` olarak raporlar ve sistem çalışmaya devam eder.
- **Yanıt alanları:** `feed[]` → `title`, `url`, `time_published`, `source`, `source_domain`, `ticker_sentiment[]` 🟡 (dokümanın okunan bölümünde örnek JSON yoktu).
- **Kullanım koşulları:** anahtar alınca Terms of Service kabul edilir; sayfa serbest yeniden dağıtım veya ticari kullanım hakkında açık bir cümle içermiyor ❌. Bu yüzden yalnızca **başlık, URL, yayıncı, zaman** saklanır; **özet metni ve duyarlılık skorları saklanmaz/gösterilmez**. Ürünleştirme öncesi ToS okunmalı.
- **Sınırlar:** ajans kopyaları ayırt edilemez (`wire_origin` bilinmez) → birden çok yayın aynı habere dayansa da bağımsız teyit sayılmaz; olaylar otomatik birleştirilmez. `time_published` UTC varsayıldı 🟡. Haberin *olay* tarihi yoktur; olay tarihi yayın tarihine düşer.
- **Kota koruması:** en az 240 dk arayla, çalıştırma başına `AV_MAX_REQUESTS` (varsayılan 2) istek ⇒ günde ≤ 12 istek.
- **Canlı doğrulama:** ❌ yapılmadı. Test: `pytest -m network -k alpha` (premium ise atlanır).

## 4) GDELT Project — DOC 2.0 API

- **Erişim:** `https://api.gdeltproject.org/api/v2/doc/doc` ✅. `mode=ArtList`, `format=JSON`, `maxrecords` (varsayılan 75, **en çok 250**), `timespan` veya `startdatetime`/`enddatetime` (`YYYYMMDDHHMMSS`; **son 3 ay**), `sort`, `query` (`sourcelang:`, `domain:` vb. işleçler, OR grupları) ✅.
- **Anahtar:** gerekmez ✅. CORS `*` ✅.
- **Lisans:** GDELT verisi "unlimited and unrestricted use" (ticari dahil) olarak sunulur; yeniden dağıtımda **GDELT Project'e atıf ve bağlantı zorunlu** ✅ (arayüzde atıf var).
- **Hız limiti:** dokümanda **yok** ❌. **Gözlem (bu oturumda gerçek istek):** HTTP **429** ve düz metin `Please limit requests to one every 5 seconds or contact …` döndü; 5 sn'den çok daha seyrek (≈70 sn) yapılan sonraki isteklerde de 429 alındı, bir istekte `200` ile boş `{}` geldi. Yani limit/IP bazlı davranış beklenenden sıkı olabilir. Bu nedenle GDELT **varsayılan kapalı**, tek sorgu, 6 sn aralıkla, en az 15 dk arayla çalışır; 429'da yeniden denenmez.
- **Canlı doğrulama:** 🟡 kısmi (2026-10-12) — uç nokta ve 429 davranışı gözlendi; **başarılı bir `ArtList` JSON gövdesi alınamadı**, bu yüzden `articles[].url/title/seendate/domain` alan adları (🟡) hâlâ doğrulanmadı.
- **Sınırlar:** keşif aracıdır, doğrulama kaynağı değildir. `seendate` GDELT'in sayfayı *ilk gördüğü* andır, yayın zamanı değil → `published_at_estimated=true`. Başlığı izleme listesindeki bir şirketi içermeyen kayıtlar kategorilenemediği için atlanır. Başlıklar İngilizce sorguyla sınırlıdır.

## M3.0 — Ücretsiz haber kaynağı araştırması (2026-10-13)

**Soru:** ücretsiz ve kullanım şartları uygun bir kaynaktan *gerçek haber* alınabiliyor mu?

### Karşılaştırma

| Seçenek | Ücretsiz erişim / anahtar | İstek limiti | Otomatik toplama ve koşullar | Bağlantı + yayın tarihi | Lisans / saklama | Sonuç |
|---|---|---|---|---|---|---|
| **Alpha Vantage `NEWS_SENTIMENT`** | Ücretsiz anahtar var ✅ | 25 istek/gün ✅ (dakika limiti belirtilmemiş) | Anahtar alırken ToS kabul edilir ✅ | (premium planda) `url`, `time_published` 🟡 | ToS (resmî PDF okundu ✅): ücretsiz anahtar **yalnızca kişisel, ticari olmayan** kullanım; "ticari" = bilgiyi başkalarının erişimine sunan her faaliyet dahil. Önbellek/saklama/yeniden dağıtım hakkında açık madde **yok** ❌ | ❌ **Çalışmıyor:** canlı istek (NVDA, `limit=5`) HTTP 200 + `{"Information": "…This is a premium endpoint…"}`, `feed` yok, 0 haber. 1 istekle durduruldu, tekrar yok |
| **GDELT DOC 2.0** | Anahtarsız ✅ | Resmî belgede **limit yok** ❌. Üçüncü taraf kaynaklar "5 sn'de 1 istek" diyor (resmî değil 🟡). Bizim gözlemimiz: M2.5'te peş peşe isteklerde ve 70 sn arayla da **HTTP 429** | Veri "unlimited and unrestricted use", **GDELT'e atıf zorunlu** ✅ | Blog: ArtList çıktısı "publication date" gösterir ✅; JSON'daki `seendate` alanı **ilk görülme** zamanıdır 🟡 (yayın tarihi olduğu doğrulanmadı) | Başlık + URL meta verisi; tam metin yok. Atıf şart | ⚠️ **Bu turda tekrar denenmedi** (önceki 429'lar; resmî limit yok; yayın tarihi belirsiz). Adaptör hazır, varsayılan kapalı |
| **Resmî duyuru akışları — SEC basın bültenleri** | Anahtarsız RSS 2.0 ✅ | Site genelinde **10 istek/sn**, "sınıflandırılmamış bot" yasağı ✅ → tanımlayıcı User-Agent ile | "sec.gov bilgisi **kamu bilgisidir**, kopyalanabilir/dağıtılabilir; kaynak SEC olarak belirtilmelidir" ✅; logo/marka kısıtlı ✅ | **Var ✅:** `link`, `pubDate` (RFC 822, saat dilimli), `guid` | Başlık+URL+tarih saklanır; duyuru metni (`description`) saklanmaz | ✅ **Çalışıyor** (canlı) |
| **Resmî duyuru akışları — Federal Reserve** | Anahtarsız RSS ✅ (resmî akış listesi: `press_monetary.xml`, `press_enforcement.xml`, `press_all.xml`, …) | Sayfada **belirtilmemiş** ❌ (1–3 istek/çalışma ile korumacı) | Bülten içeriği "public domain, izinsiz kopyalanıp dağıtılabilir, **Board kaynak gösterilmeli**" ✅; otomasyon politikası **belirtilmemiş** ❌ | **Var ✅** (`pubDate` GMT, `link`, `guid`) | Aynı | ✅ **Çalışıyor** (canlı) |
| Şirket IR/basın RSS'leri | Şirkete göre değişir | Şirkete göre | Her sitenin kullanım şartı ayrı; dağıtıcı (Business Wire, GlobeNewswire, PR Newswire) akışlarında yeniden kullanım kısıtları olabilir | Genelde var | Şirkete göre | ⏸️ **Değerlendirilmedi** (şirket başına şart okunmalı) |
| Yayıncı RSS/API (Reuters, AP, The Guardian vb.) | Reuters/AP genel RSS sunmuyor 🟡; Guardian Open Platform ücretsiz anahtar ister | — | Yayıncı lisansları genelde kısıtlayıcı; hesap/anahtar kaydı kullanıcı eylemi (ben hesap açmam) | — | — | ⏸️ **Değerlendirilmedi** |

**Karar:** ilk gerçek akış olarak **SEC basın bültenleri + Federal Reserve duyuruları** (`official_rss` adaptörü) kuruldu: ücretsiz, anahtarsız, tarihli, bağlantılı ve kamu bilgisi niteliğinde.

**Önemli sınır — bunlar editoryal haber değildir:** kurumların *kendi duyurularıdır* (primary source). Modül 1'in "düzenleyici kararlar, soruşturmalar, makro gelişmeler" kapsamına girer; şirket haberleri (ürün, dava iddiaları, işten çıkarma haberleri vb.) ücretsiz olarak **henüz kapsanmıyor**. Ücretsiz bir editoryal haber kaynağı bulunamadı (AV premium; GDELT güvenilmez/limit belirsiz; yayıncı akışları değerlendirilmedi).

### GDELT — 3. canlı deneme (M3.1, 2026-10-13)
- **Resmî doküman (yeniden okundu):** sorgu sözdizimi (`"tam ifade"`, `(a OR b)`, `sourcelang:`), `timespan=6h` geçerli (en az 15 dk) ✅. **JSON alan adları ve boş sonuç biçimi dokümanda YOK** ❌; hız limiti yok ❌.
- **Tek istek** (`query=nvidia sourcelang:english`, `mode=ArtList`, `format=JSON`, `maxrecords=5`, `timespan=6h`, yeniden deneme yok): **HTTP 429**, 13,2 sn sürdü, `Retry-After` yok, gövde düz metin: *"Please limit requests to one every 5 seconds or contact … for larger queries. All high-traffic users should switch to our ngrams dataset"*. Bu, **oturumdaki ilk isteğiydi** (önceki istek ≥ 1 gün öncesi) → limit, istek aralığından değil **IP/trafik düzeyinden** kaynaklanıyor görünüyor 🟡. Aynı turda tekrar denenmedi.
- **Sonuç:** gerçek makale **alınamadı**; JSON şeması, makale URL'si, başlık ve tarih alanları **doğrulanamadı**. Test fixture'ları canlı veri olarak sunulmadı. GDELT bu ortamdan şu an **kullanılamaz** kabul edilir; adaptör (429'u `rate_limited` raporlar, düz metin/bozuk JSON'u başarı saymaz, tekrar denemez) hazır ve varsayılan **kapalı** kalır. Toplu/yüksek hacimli kullanım için GDELT'in kendi önerisi (ngrams / BigQuery) başka bir mimaridir; kapsam dışı.

## M3.1 — Şirket IR / basın akışları (2026-10-13)

**Kaynak türü:** hepsi `company_pr` = **şirketin KENDİ açıklaması**. Bağımsız editoryal haber **değildir**; aynı açıklamanın başka yerde kopyalanması bağımsız teyit sayılmaz; doğrulama durumu `single_source`, gerekçe "Şirketin KENDİ açıklaması … bağımsız editoryal teyit yok". Şirket, başlıktaki kelimeden değil **akışın sahibinden** gelir (başlıkta "Apple" geçmesi şirketi değiştirmez; izleme listesi takma adları kasıtlı ayırt edicidir: "apple inc", "amazon.com", "advanced micro devices", "alphabet inc").

| Şirket | Kaynak / URL | Tür | Yayın zamanı + orijinal bağlantı | Robots / otomasyon şartları ve limit | İçerik saklama kısıtı | Durum |
|---|---|---|---|---|---|---|
| **NVIDIA** | NVIDIA Newsroom — News Releases · `https://nvidianews.nvidia.com/releases.xml` | RSS 2.0 (20 öğe; basın bültenleri + blog yazıları karışık, standart dışı öğeler var) | `pubDate` (GMT) ✅, `link` ✅ (çoğu `blogs.nvidia.com`) | `robots.txt` ✅: yalnızca `/file` kapalı, crawl-delay yok. ToS ✅ (okundu): robot/spider/scraper/crawler ile Siteye erişim yasak ("purposely made available" olmayan yollarla); **RSS'ten söz etmiyor, newsroom alt alanı adlandırılmıyor** ❌ → akış kullanımı açıkça izinli/yasak değil. İstek limiti **belirtilmemiş** ❌ | ToS: kişisel, ticari olmayan lisans; izinsiz yeniden yayın yok → yalnızca başlık+bağlantı+tarih saklanır | ✅ doğrulandı, işlendi (5) |
| **AMD** | AMD Investor Relations — Press Releases · `https://ir.amd.com/news-events/press-releases/rss` | RSS 2.0 (10 öğe) | `pubDate` ✅ (**iki haneli yıl**: `Mon, 12 Oct 26 09:00:00 -0400` → doğru ayrıştırılıyor), `link` ✅ | `robots.txt` ✅: yalnızca `/form-submit` kapalı, crawl-delay yok. **ToS okunamadı** (sayfa iki kez zaman aşımı) ❌. Limit belirtilmemiş ❌ | Bilinmiyor ❌ → aynı korumacı saklama | ✅ doğrulandı, işlendi (3) |
| **Microsoft** | Microsoft Source (kurumsal haber sitesi; yatırımcı ilişkileri değil) · `https://news.microsoft.com/source/feed/` | RSS 2.0, WordPress (10 öğe; Microsoft'un farklı alt sitelerine bağlanır) | `pubDate` (+0000) ✅, `link` ✅ | `robots.txt` ✅: `Crawl-delay: 10`, Disallow yok → **adaptör aynı sunucuya art arda isteklerde 10 sn bekler** (testli). ToS ✅ (okundu): kazıma yasağı yalnızca "AI hizmetleri" için; sunucuları aşırı yüklememe; **RSS'ten söz yok** ❌; limit belirtilmemiş ❌ | ToS: kişisel/ticari olmayan; kopyalama/yayın kısıtlı | ✅ doğrulandı, işlendi (5). Not: akıştaki bir makale sayfası botlara **403** verdi (akış çalışıyor); başka bir Microsoft makalesi gerçek ve tarihi doğru (başka yolla doğrulandı) |
| **Alphabet / Google** | `blog.google` RSS · `https://blog.google/rss/` — **Google ürün blogu, Alphabet yatırımcı duyurusu DEĞİL** | RSS 2.0 (20 öğe; `author` biçimi standart dışı) | `pubDate` (+0000) ✅, `link` ✅ | `robots.txt` ✅: yalnızca arama yolları kapalı, crawl-delay yok. Google ToS **okunmadı** ❌; limit belirtilmemiş ❌ | Bilinmiyor ❌ | ✅ doğrulandı, işlendi (5). **Alphabet IR (`abc.xyz/investor`): RSS bulunamadı** (sayfada akış bağlantısı yok; resmî yöntem e-posta uyarısı), HTML-only; `robots.txt` Disallow yok + `Crawl-delay: 10` → **otomatik HTML kazıma uygulanmadı**, yalnızca bağlantı olarak belgelendi |
| **Amazon** | `ir.aboutamazon.com/news-release/` (Q4 platformu) | **RSS bulunamadı** (tahmin edilen `…/rss/news-releases.xml` → HTTP 404; sayfada akış/tarih listesi yok) | — | `robots.txt` ✅: Disallow yok, `Crawl-delay: 10` | — | ⏸️ **Kapsam dışı:** HTML kazıma uygulanmadı; yalnızca bağlantı olarak belgelendi |
| **Apple** | Apple Newsroom · `https://www.apple.com/newsroom/rss-feed.rss` | **Atom 1.0** (20 öğe) | Yalnızca **`updated`** var (yayın tarihi YOK) → `published_at` mevcut değil işaretlenir, `updated` değeri `claim`'de açıklanır; `link` ✅ | `robots.txt` ✅: `/newsroom/` ve akış için Disallow yok (yalnızca bazı mağaza yolları ve Çinli arama botları kapalı). ToS ✅ (okundu): robot/spider/"page-scrape"/"deep-link" ile erişim, yansıtma (mirroring) yasak; **RSS'ten söz yok** ❌; limit belirtilmemiş ❌ | ToS: izinsiz yeniden yayın/yansıtma yok → yalnızca başlık+bağlantı | ✅ doğrulandı, işlendi (5) |

- **Kullanım şartları/limit doğrulanamayanlar:** hiçbir şirket sitesi RSS akışı için açık bir otomasyon izni veya istek limiti yayımlamıyor ❌. NVIDIA ve Apple ToS'u genel bir bot/scrape yasağı içeriyor; akışlar şirketlerin **kendi yayımladığı, amaçlı sunulan** makine okunur kanallardır ve `robots.txt` bunları engellemiyor, ancak bu hukuki görüş değildir. AMD ve Google şartları okunamadı. Bu yüzden: **kişisel, yerel kullanım**, akış başına **çalıştırma başına 1 istek**, çalıştırmalar arası ≥30 dk, yalnızca başlık+bağlantı+tarih saklama, tam metin/görsel saklamama. **Ürünleştirmeden önce her şirketin şartları/izni ayrıca alınmalı.**
- **Kapsam dışı bırakılan (HTML-only):** Alphabet IR, Amazon IR — RSS yok; otomatik HTML kazıma için önce şartlar/`robots.txt`/sayfa yapısı incelendi: `robots.txt` engellemiyor ama RSS dışı kazıma açıkça izinli değil ve sayfalar JS/şablon bağımlı → uygulanmadı.
- **Canlı sonuç (aynı gün):** 5 akışın hepsi **HTTP 200**, **23 duyuru**; tarih kaynakları: `pubDate` (NVIDIA/AMD/Microsoft/Google), `updated` (Apple, 5 kayıt → yayın tarihi "mevcut değil"). Makale URL'si kontrolü: NVIDIA, AMD, Google, Apple örnekleri HTTP 200 + başlık kelimeleri sayfada ✅; Microsoft örneği botlara 403 (başka bir Microsoft makalesi başka yolla doğrulandı). Duyuru metni saklanmadı.
- **Başlık sınıflandırması** (`backend/app/ingestion/classify.py`; kural tabanlı, yalnızca başlık, kural kimliği `claim`'e yazılır, **emin değilse açık bırakılır**): *rutin* `scheduled_event` (sonuç/kazanç çağrısı ilanı, webcast, konferansa katılım, yatırımcı günü → `kind=document`, olay listesine **girmez**); *olay*: `earnings` (sonuç açıklaması), `m_and_a`, `management_change`, `restructuring`, `dividend`, `product_or_partnership`; kalan **sınıflandırılmaz** (`event_type=""`, olay). Canlıda: 17 sınıflandırılmamış, 4 ürün/ortaklık, 1 satın alma (AMD → World Labs), 1 rutin ilan (AMD sonuç tarihi duyurusu → belge). Sınırlar: yalnızca İngilizce başlık kalıpları; yanlış sınıflandırma olabilir; önem puanı geçici.
- **Bulunan ve düzeltilen hata:** ilk canlı çalışmada iki *farklı* Apple duyurusu otomatik birleşti: gruplamanın "ortak sayısal bilgi" sinyali, makine üretimi `claim` metnindeki ISO zaman damgalarından (`2026-10-13T12:5…`) rakam çıkarıyordu. Düzeltme: zaman damgaları sayısal sinyalden ayıklanıyor ve `claim` bu sinyalden çıkarıldı (regresyon testi var). Hatalı birleşmiş canlı kayıtlar (yalnızca bu turdaki `company_pr`, 23 kaynak/22 olay/23 ham kayıt) güvenli işlemle kaldırılıp düzeltilmiş kodla yeniden alındı; mevcut SEC/EIA/Fed/demo kayıtlarına dokunulmadı.

### `official_rss` adaptörü (canlı doğrulama, 2026-10-13)
- Akışlar: SEC `https://www.sec.gov/news/pressreleases.rss`; Fed `…/feeds/press_monetary.xml`, `…/feeds/press_enforcement.xml`. Akış başına en çok `OFFICIAL_RSS_MAX_ITEMS` (varsayılan 10) kayıt, en yeni önce (akış sırasına güvenilmez), olay penceresi uygulanır.
- İstekler: SEC → `SEC_USER_AGENT` (tanımlayıcı, ad+e-posta; yalnızca sec.gov'a gider); Fed → e-postasız genel User-Agent. Yeniden deneme canlı denemede kapalıydı; ürün varsayılanı sınırlı (en çok 2) ve 429'da yeniden denemez.
- **Canlı sonuç:** 3 istek, hepsi HTTP 200 (SEC 18,5 KB; Fed 9,6 KB ve 11,8 KB; 0,1–1,1 sn); **13 gerçek duyuru** alındı (SEC 5, Fed izleme 3 + uygulama 5 → akış başına ≤5), 13 ham kayıt, 13 olay, hepsi `confirmed_by_primary_source` (= *resmî belge mevcut*; editoryal doğrulama değil). `pubDate` biçimleri: SEC `-0400` ofsetli, Fed `GMT` ve tek haneli gün (`Thu, 8 Oct 2026`) — ikisi de doğru UTC'ye çevrildi. Yeniden çalıştırma: 3 istek, 13 kayıt "tekrar", **yeni kayıt 0**.
- **Bağlantı doğrulaması:** her yayıncıdan bir kaynak URL'si açıldı: `sec.gov` ve `federalreserve.gov` HTTP 200, `text/html`, başlıktaki kelimeler sayfada mevcut.
- Saklanan: başlık, bağlantı, yayın zamanı (`pubDate`), `guid`; **duyuru metni (`description`) saklanmaz** (testle doğrulandı). Yayın zamanı yoksa uydurulmaz: `published_at_estimated=true`, API'de `published_at=null`. Bağlantısı/başlığı olmayan veya şeması `http(s)` olmayan kayıt atlanır (ham kayıtta neden yazılır). Olay türü bilinmez (`""`), bu yüzden kayıtlar otomatik birleştirilmez; benzer başlık tek başına birleştirme gerekçesi değildir. Şirket yalnızca başlıkta tek izlenen şirket tam kelime geçerse bağlanır.
- Güvenlik: XML `DOCTYPE`/`ENTITY` içeren akışlar reddedilir, yanıt ≤ 2 MB. Gerçek akışlarda şirket eşleşmesi 0 (düzenleyici duyuruları izleme listesindeki şirketleri nadiren adıyla anar).
- **Sınırlar:** önem puanı geçici kural tabanlıdır (duyuru türü sınıflandırılmaz): rutin duyurular (ör. seminer) de 31–46 puan alır ve olay listesinde görünür. Fed `press_all.xml` ve diğer akışlar eklenmedi. Fed otomasyon politikası/limiti belgelenmemiş; korumacı çalışılıyor.
- Atıf: arayüzdeki kaynak panelinde SEC ve Federal Reserve belirtilir (her iki kurum da kaynak gösterilmesini ister).

### Alpha Vantage için ek bulgular
- **Resmî ToS** (PDF, 4 sayfa): ücretsiz anahtar = kişisel, ticari olmayan kullanım; "ticari": işlevi bilginin başkalarınca erişilebildiği her faaliyet, bir şirket/kurum adına kullanım, finans sektörü bağlantısı; ticari kullanım için `premium@alphavantage.co`. **Bu proje ileride başka kullanıcılara açılırsa Alpha Vantage ücretsiz anahtarı uygun olmaz** (ve zaten premium gerekir).
- Uygulama: `ALPHA_VANTAGE_ENABLED=false` varsayılan (kota/istek harcamaz); `config_hint` premium durumunu açıkça söyler. Gerçek yanıt metni testlerde kullanılır; engel sonrası ikinci istek atılmaz.

## M3.2 — Bağımsız editoryal kaynak araştırması (2026-10-13)

**Kural:** hiçbir hesap açılmadı, şart kabul edilmedi, anahtar alınmadı. Resmî sayfalar tarayıcıyla okundu.

### The Guardian Open Platform — ❌ bu proje için UYGUN DEĞİL
- **Anahtar (✅ resmî sayfa):** *Developer* anahtarı ücretsiz, yalnızca **ticari olmayan** kullanım; **1 çağrı/sn, 500 çağrı/gün**, makale metnine erişim. *Commercial* anahtar ayrı başvuru gerektirir (ücretsiz değil/koşullu).
- **Kullanım şartları (✅ Open Platform T&C okundu):** (1) **robot, bot, spider, crawler, scraper veya başka herhangi bir otomatik araç/yöntem** (veri toplama, madencilik, okuma, çıkarma dahil) ile Content API/OP içeriğinin kullanımı **yasak**; (2) **metin/veri toplama (aggregation), analiz veya madencilik** (örüntü/eğilim/ilişki üretmek dahil) amaçlı kullanım **yasak**; (3) makine öğrenmesi/yapay zekâ amaçlı kullanım ve YZ ile içerik türetme **yasak**; (4) OP içeriği **24 saatten uzun tutulamaz** (yeniden isteyerek yenilenmeli ya da silinmeli); (5) her yayımlanan içerikte orijinal Guardian makalesine bağlantı, içerikteki dış bağlantıların korunması ve **"Powered by The Guardian" logosu** zorunlu; (6) son kullanıcıya yalnızca kişisel ve ticari olmayan kullanım için sunulabilir.
- **Karar:** bu proje (otomatik toplama + toplama/analiz + ileride AI analizi + haftalık raporda saklama) bu şartlarla **çelişir**; kod YAZILMADI. Başlık/URL/yayın zamanı alanlarının varlığı bu kararı değiştirmez.

### Finnhub `company-news` — 🟡 teknik olarak uygun, kullanıcı anahtarı gerekir, şartlar sınırlı
- **Resmî doküman + ToS (✅ tarayıcıyla okundu):** `GET /api/v1/company-news?symbol=&from=&to=` (yalnızca Kuzey Amerika şirketleri; ücretsiz planda 1 yıllık geçmiş + yeni haberler); alanlar `datetime` (UNIX saniye), `headline`, `url`, `source`, `related`, `id`, `summary`, `image`; anahtar `X-Finnhub-Token` header'ı ile (URL'ye girmez); ücretsiz plan 60 çağrı/dk, ek olarak 30 çağrı/sn tavan; limitte HTTP 429.
- **Şartlar:** tüm planlar **kişisel** kullanım içindir (ticari/iş kullanımı yok); verinin ve **türev sonuçların üçüncü kişilerle paylaşımı/yeniden dağıtımı yasak**; abonelik bitince veri silinmeli; üçüncü taraf haber telifi kullanıcının sorumluluğunda. Haber **saklama süresi için ayrı kısıt belirtilmemiş** ❌ (doğrulanamadı → yalnızca başlık+URL+yayıncı+zaman saklanır; `summary` ve `image` saklanmaz).
- **Bağımsızlık:** haberler Yahoo, CNBC vb. üçüncü taraflardan gelen bir **toplayıcıdan** gelir; basın bülteni kopyaları içerebilir → kaynak türü `news_aggregated`; doğrulamada **toplamda tek** bağımsız kaynak sayılır (iki farklı yayıncı da bağımsız teyit sayılmaz).
- **Durum:** adaptör yazıldı; M3.4'te **canlı doğrulandı** (aşağıdaki "M3.4" bölümü). Bu proje başka kullanıcılara açılırsa Finnhub ücretsiz planı **uygun olmaz** (kişisel kullanım + paylaşım yasağı).

### Diğer adaylar
| Aday | Durum |
|---|---|
| NewsAPI, GNews | ⏸️ Bu turda resmî şartları okunmadı → **güncel:** GNews "M4", NewsAPI "M4-1c" bölümünde |
| The New York Times API | ⏸️ Siteye erişilemedi (tarayıcı engellendi) → **değerlendirilmedi** (M4-1c'de de doğrulanamadı) |
| Alpha Vantage / GDELT | Önceki bulgular geçerli (premium kapılı / 429) |

### Kaynak aileleri ve bağımsızlık kuralları (uygulamada)
| Aile | Kaynak türleri | Kural |
|---|---|---|
| `company` | `company_pr` | Şirketin kendi açıklaması; **asla bağımsız teyit sayılmaz** |
| `news` | `news`, `wire`, `news_aggregated` | `news_aggregated` = tek "aggregator" kökeni; ajans kopyaları tek köken |
| `official` | `primary_filing`, `regulator`, `official_data` | Belgenin varlığını gösterir; beyanların doğruluğunu değil |

- Farklı ailelerden iki kayıt (ör. şirket duyurusu ↔ haber) **asla otomatik birleşmez**; tarih penceresi (≤ `DATE_WINDOW_DAYS`) içinde ve başlık benzerliği eşiği aşılırsa **ilişkilendirme ÖNERİSİ** (`merge_suggestions`) yazılır. Başlık benzerliği tek başına birleştirme gerekçesi değildir. Öneriler arayüzde "Olası ilişkili kayıtlar — birleştirilmedi" olarak gösterilir; kayıtlar ayrı kalır.
- Bağımsızlığı bilinmeyen kaynak **bağımsız sayılmaz**; birincil kaynağın varlığı tüm iddiaları doğrulamaz.

### Duyuru sınıflandırması (kural tabanlı; `backend/app/ingestion/classify.py`)
- **Konular:** finansal sonuçlar · ürün ve teknoloji · satın alma ve yatırım · ortaklık ve anlaşma · dava ve düzenleyici gelişme · işten çıkarma ve operasyon · makroekonomi ve para politikası · rutin etkinlik ve takvim duyurusu · sınıflandırılmamış.
- **İlkeler:** rutin kurallar önce çalışır (sonuç tarihi ilanı, webcast, konferans/seminer, açık toplantı → `kind=document`, olay listesinde ve önem sıralamasında **yok**); önemli bir kategori **tek genel kelimeyle atanmaz** (≥2 sinyal ya da tek belirgin ifade; "announces" gibi genel fiil için belirli ürün adı gerekir); birden çok kategori eşleşir veya belirsizse → **sınıflandırılmamış** ve gerekçe `events.classification_note` alanına yazılır; "Layoff-proof careers guide" ve FOMC "Open Market" gibi yanlış pozitifler testlidir.
- **Önem puanı ≠ kategori:** finansal büyüklük başlıktaki **açık dolar tutarından** (yoksa düşük/orta varsayım), varlık önemi izleme listesinden gelir; kategori yalnızca düzenleyici etki/yayılım için küçük ön değer verir. Aynı kategorideki iki kayıt farklı puan alır (testli).
- **Sınırlar:** yalnızca İngilizce başlık; yanlış sınıflandırma olabilir; canlıda 16/36 olay hâlâ "sınıflandırılmamış" (bilinçli).

## M3.4 — Finnhub canlı doğrulama (2026-10-15) ve AI kullanım izni

### Canlı test (GERÇEKTEN yapıldı; mock değil)
Tek istek: `GET /api/v1/company-news?symbol=NVDA&from=<3 gün önce>&to=<bugün>`, anahtar `X-Finnhub-Token` header'ında, yeniden deneme **kapalı**, veritabanına **yazılmadı**; anahtar/gövde çıktıya yazılmadı.

| Doğrulanan | Sonuç | Durum |
|---|---|---|
| HTTP durumu | **200**, `application/json`, 1 istek, anahtar URL'de yok | ✅ doğrulandı |
| Ücretsiz plan erişimi | Haber endpoint'i ücretsiz anahtarla çalıştı; yanıt başlığı `x-ratelimit-limit: 60`, `remaining: 59` (dakikada 60 çağrı ile uyumlu) | ✅ doğrulandı |
| Yanıt şeması | 250 öğeli liste; her öğede tam 9 alan: `category, datetime(int), headline, id(int), image, related, source, summary, url` (hepsi `str` gibi tipler dokümanla uyumlu) | ✅ doküman ile birebir |
| `limit` parametresi | **Yok**: tek sembol için 250 haber döndü; 5'e **istemci tarafında** kırpıldı (kotada tek çağrı, ama yanıt büyük) | ✅ gözlendi |
| Tarihlerin anlamı | `datetime` tamsayı UNIX saniyesi (UTC); dokümanda "Published time"; gözlenen 5 değer bugünün saatleri içinde (son birkaç saat) ve sıralı. Yayıncı sayfasıyla **karşılaştırılmadı** | 🟡 tutarlı, bağımsız doğrulama yok |
| Kota hatası (429) | **Gözlenmedi** (kota doluya yaklaşmadı); davranış yalnızca mock testle doğrulandı | ⏸️ canlıda doğrulanmadı |
| `url` alanı | 5 haberin hepsinde alan adı **finnhub.io** → yayıncının orijinal bağlantısı **değil**, Finnhub yönlendirmesi. Yönlendirmenin anahtar gerektirip gerektirmediği/hedefi **doğrulanmadı** (ikinci istek atılmadı) | ⚠️ sınırlama |
| `related` güvenilirliği | `related=NVDA` olan 5 haberin **yalnızca 1'inde** başlık NVIDIA'yı anıyor; diğerleri Apple, AMD ve genel piyasa haberi | ⚠️ `related` tek başına şirket kanıtı değil |
| Yayıncı | 5/5 "Yahoo" (tek yayıncı kümesi) | gözlem |

**Kod sonuçları (bu bulgulara göre):** (1) şirket yalnızca `related` içinde sorgulanan sembol **ve** başlıkta şirket adı geçiyorsa bağlanır; (2) URL'de anahtar/`token`/`api_key` varsa kayıt saklanmaz; (3) Finnhub URL'leri `finnhub.io` yönlendirmesi olabilir — arayüzde kaynak bağlantısı bunu ima eder, orijinal makaleye gittiği **varsayılmamalı**. Test: `tests/ingestion/test_finnhub.py` (28, mock).

**Veritabanına alma:** canlı doğrulama kayıtları DB'ye **yazılmadı**. Önce `related`/URL bulguları kodlandı; Finnhub'ı düzenli çalıştırma kararı sizdedir (`python -m app.ingestion --providers finnhub --days 3`; yalnızca kişisel kullanım).

### Kullanım şartları (finnhub.io/terms-of-service, 2026-10-15 tarayıcıyla yeniden okundu)
- **Net:** "verinin **veya türev sonuçların** Finnhub'ın yazılı onayı olmadan herhangi bir 3. tarafla yeniden dağıtılması/paylaşılması yasak"; tüm planlar kişisel kullanım; kişisel plan iş tarafından (şirket içi dahil) yazılı onay olmadan kullanılamaz; abonelik bitince veri silinmeli; sorgular günlüklenir. → **Harici bir AI sağlayıcısına göndermek 3. tarafla paylaşımdır: YASAK** (yazılı onay yoksa).
- **Belirsiz (metinde yok):** AI/makine öğrenmesi kullanımı için ayrı madde, haber içeriği saklama süresi, önbellek. Metinde "AI", "machine learning", "cache", "derivative" geçmiyor.
- **Sonuç:** Finnhub haber gövdesi hiç saklanmıyor ve AI'ye gönderilmiyor (zaten saklanmıyor; başlık/URL/yayıncı/tarih de **harici AI'ye gönderilmez**). Yerel işleme ve kişisel gösterim serbest. Durum etiketi: **harici AI için yasak (doğrulandı); yerel kullanım için belirsizlik yok; saklama süresi belirsiz.**

### AI girdisi izin tablosu (uygulamada: `backend/app/analysis/permissions.py`; ayrıntı `docs/AI_PROVIDERS.md`)
AI sağlayıcısına yalnızca zaten saklanan **başlık / URL / yayıncı / tür / tarih** (+ sistem notu) gider; haber gövdesi/özet **hiç geçmez**. **Bir `.env` bayrağı hukuki izin değildir**; eski `*_AI_USE_CONFIRMED` bayrakları kaldırıldı.

| Sağlayıcı | Harici AI | Yerel işleme | Gerekçe |
|---|---|---|---|
| `finnhub` | **prohibited** | evet | ToS: türev sonuç dahil 3. taraf paylaşımı yazılı onaysız yasak (kanıt: terms-of-service, 2026-10-15) |
| `sec_edgar`, `eia` | unverified | evet | Kamu bilgisi olarak belgelendi ama kayıtta kanıt URL'si/tarihi yok → doğrulanana kadar harici AI'ye gönderilmez |
| `official_rss` | unverified | evet | SEC/Fed kamu bilgisi; şirket akışlarında otomasyon/AI izni yok (NVIDIA/Apple bot yasağı; AMD/Google okunamadı) |
| `gdelt` | unverified | evet | Atıfla serbest kullanım belgelendi; canlı veri alınamadı |
| `alpha_vantage` | unverified | evet | Kişisel/ticari olmayan; AI/türev için madde yok |
| bilinmeyen | hayır | hayır | İzin kaydı yok |
| demo/seed | evet | evet | Kurgusal |

**Şu an hiçbir kaynak harici AI için `verified` değildir.**

## M4 — GNews (isteğe bağlı haber toplayıcı, 2026-11-17)

**Durum:** adaptör `backend/app/ingestion/gnews.py`; **varsayılan KAPALI** (`GNEWS_ENABLED=false`). Anahtar yalnızca backend ortamından (`GNEWS_API_KEY`) okunur ve **yalnızca `X-Api-Key` başlığında** gönderilir (URL, log ve hata mesajına girmez). Otomatik çalıştırma yok; yalnızca elle `python -m app.ingestion --providers gnews`.

**Resmî koşullar (tarayıcıyla okundu, 2026-11-17):**
- Şartlar: <https://gnews.io/legal/terms-of-service> (*Last Updated: 18 Ekim 2026*). Ücretsiz plan yalnızca **kişisel, akademik, değerlendirme ve diğer ticari olmayan** kullanım; ticari kullanım aktif ücretli abonelik ister. "Reasonable caching" serbest; rakip hizmet, yeniden dağıtım veya limit aşma amaçlı sistematik veritabanı yasak. Üçüncü taraf içerik telifi sahiplerinde. Atıf "appreciated but not required". **Proje başka kullanıcılara açılırsa ücretsiz plan uygun olmaz.**
- Plan: <https://gnews.io/pricing> — ücretsiz: **100 istek/gün**, istek başına **en çok 10 makale**, **12 saat gecikme**, son 30 gün, içerik 250 karaktere kesik.
- Belgeler: <https://docs.gnews.io> (*Last updated 11 Kasım 2026*) — ücretsiz planda **saniyede 1 istek** (aşımda 429); 403 = e-posta doğrulanmamış **veya** günlük kota dolmuş; `publishedAt` UTC ISO 8601.

**Uygulanan sınırlar:** istek başına `max=10` (koddaki tavan); istekler arası ≥1,1 sn; çalıştırma başına en çok `GNEWS_MAX_REQUESTS` (varsayılan 3, kodda en çok 10) istek; aynı sağlayıcı 60 dk dolmadan yeniden çalışmaz (`--force` hariç); **yeniden deneme yok** (`max_retries=0`: kota harcanmaz). 401/403 ve 429 çalıştırmayı durdurur ve `auth_error` / `rate_limited` olarak kaydedilir. Sorgular yalnızca izlenen şirketlerin (watchlist) ayırt edici takma adıyla yapılır (`"nvidia"`, `"microsoft"` …); izlenmeyen semboller sorgulanmaz.

**Saklanan / saklanmayan:** yalnızca başlık, makale URL'si, özgün yayıncı adı (`source.name`), `publishedAt`, kimlik ve sorgulanan sembol. `description`, `content` ve görsel **ham kayda bile yazılmaz**. Saat dilimi olmayan veya bozuk `publishedAt` kabul edilmez (uydurulmaz).

**Sınıflandırma ve şirket eşleşmesi:** `source_type = news_aggregated` (toplayıcı). Doğrulamada toplamda **tek** bağımsız kaynak sayılır; iki farklı yayıncı da **bağımsız teyit sayılmaz**. Kayıt şirkete yalnızca **başlık sorgulanan şirketi anıyorsa** ve en çok 3 izlenen şirket anılıyorsa bağlanır; özgün yayıncı adı yoksa/belirsizse ham saklanır ama olaya bağlanmaz. AI izin kaydında (`analysis/permissions.py`) GNews: `external_ai="unverified"`, `local_ok=True`. Şartlar ücretsiz planı kişisel/ticari olmayan kullanım olarak tanımlar ama yerel AI ile işlemeyi ayrıca ele almaz; `local_ok=True` **hukuki olarak doğrulanmış bir izin değil**, uygulamanın yalnızca kişisel ve yerel kullanım için benimsediği bir **politika yorumudur**. GNews kaynakları yerel analize girdi olabilir; harici AI'ye gönderilmez.

**Canlı doğrulama (tek istek, 2026-11-17):** `GET /api/v4/search?q=NVIDIA&lang=en&max=10`, anahtar yalnızca başlıkta → **HTTP 200**, 10 makale, 9 farklı yayıncı; `title`, `publishedAt`, `source.name`, `source.url` 10/10 makalede vardı; en yeni makale istekten ~12,1 saat önce (ücretsiz plan gecikmesiyle uyumlu). **Bağımsız doğrulanmadı:** `publishedAt`'ın gerçek yayın zamanı olduğu (kaynak sitelerle karşılaştırılmadı) ve tekrarlı ajans kopyalarının ayrıştığı. 429/403 davranışı canlıda gözlenmedi (yalnızca mock testlerde).

**Canlı ingestion koşusu (bir başarılı koşu, NVDA):** 10 ham kayıt → **7 olay**; **3 kayıt atlandı** (başlık NVDA'yı anmıyordu → şirket eşleşmesi belirsiz). Kaynak türü `news_aggregated`, doğrulama `single_source`. GNews varsayılan kapalı kalır ve **bağımsız editoryal haber kaynağı açığını kapatmaz**.

## M4-1c — Bağımsız editoryal haber kaynağı araştırması (2026-11-27, HABA-8)

**Yöntem:** yalnızca resmî sayfalar okundu (sayfa başına tek GET, tanımlayıcı User-Agent; haber API'sine çağrı yok, anahtar yok, hesap açılmadı, şart kabul edilmedi). Guardian (❌), Finnhub (🟡) ve GNews kayıtları yukarıdadır; burada tekrar edilmedi. Okunamayan şart **"doğrulanmadı"** olarak yazıldı. Hukuki görüş değildir.

### Özet tablo

| Aday | Erişim yöntemi | Otomatik erişim | AI işleme | Saklama / gösterim | Maliyet | Bağımsızlık değeri | Karar |
|---|---|---|---|---|---|---|---|
| **AP (Associated Press)** | AP Media API / Media Agent — **lisanslı müşteri** içeriği | Site: yasak; Media API: lisansla | Şartlarda madde bulunamadı | Site içeriği yalnızca kişisel, ticari olmayan kullanım | Fiyat yayımlanmıyor (satış/sözleşme) | Ajans **kökeni** (`wire`); en değerli ama lisans şart | ❌ **not approved** (ücretsiz/otomatik yol) · lisans yolu → **needs board decision** |
| **Reuters** | Reuters Connect, Reuters API, Reuters MCP — **satış formu** ile lisans | robots.txt: yazılı izin olmadan otomatik toplama **yasak** | Şart sayfası okunamadı → doğrulanmadı | doğrulanmadı | Fiyat yayımlanmıyor | Ajans kökeni (`wire`); lisans şart | ❌ **not approved** (ücretsiz/otomatik yol) · lisans yolu → **needs board decision** |
| **NYT Developer API** | REST API, anahtar (bilinen) | **doğrulanmadı** | **doğrulanmadı** | **doğrulanmadı** | **doğrulanmadı** | Tek yayıncı (`news`) olurdu | ❌ **not approved (şimdilik)** — şartlar okunamadı; kurul elle okursa yeniden değerlendirilir |
| **NewsAPI.org** | REST `/v2/everything`, anahtar (`X-Api-Key` başlığı destekli) | Ücretsiz plan yalnızca geliştirme/test; "staging veya production (dahili dahil)" yasak | Şartlarda madde yok | İçerik 200 karaktere kesik; saklama/önbellek maddesi yok | Ücretsiz: 100 istek/gün, 24 sa gecikme · Business **$449/ay** | Toplayıcı → `news_aggregated` | ❌ **not approved** (ücretsiz) · ücretli → **needs board decision** (maliyet) |
| **Marketaux** | REST `/v1/news/all`, `api_token` **URL parametresi** | Bulunan tek şart metni site ToS'u: bot/script ile erişim yasak; API'yi kapsayıp kapsamadığı **belirtilmemiş** | Madde yok | Saklama/yeniden dağıtım maddesi yok; `source` = alan adı | Ücretsiz: 100 istek/gün, **istek başına 3 makale** · $29–199/ay | Toplayıcı → `news_aggregated` | ❌ **not approved** — şart kapsamı belirsiz, anahtar URL'de, değer düşük |
| **NewsAPI.ai (Event Registry)** | REST + SDK, anahtar (hesap gerekir) | API amaçlı erişim yolu; limit aşma yasak | **İzinli** (kendi yazılımınız ve AI sistemleri; sağlayıcı veriyi eğitimde tutmamak kaydıyla) | Başlık, kısa alıntı, kaynak adı, tarih, bağlantı gösterilebilir; yeniden dağıtım yasak; saklama süresi kısıtı yok | Ücretsiz: **tek seferlik** 2.000 token, son 30 gün · ücretli $90/ay'dan | Toplayıcı → `news_aggregated` | 🟡 **needs board decision** — ücretsiz plan "dolaylı da olsa ticari veya kurumsal değer" üreten kullanımı yasaklıyor; kişisel yatırım takibinin buna girip girmediği hukuki yorum ister |

**Genel sonuç:** *gerçekten bağımsız, ajans kökenli* haber (AP/Reuters) yalnızca **ücretli lisansla** alınabiliyor; ücretsiz/otomatik yol iki ajans için de kapalı. Ücretsiz veya düşük maliyetli adayların hepsi **toplayıcıdır** → `news_aggregated`, bağımsız teyit **sayılmaz** (kural sürer). Bu turda **bağımsız editoryal haber açığı kapanmadı.**

### Ayrıntılar ve kanıtlar

**AP (Associated Press)** — okunma tarihi 2026-11-27
- <https://developer.ap.org/ap-media-api/>: "Access all your licensed content in one place"; API ile "30 days of content"; Agent ile "continuous feed of content from up to the last 72 hours". Erişim **lisanslı müşteriye** yöneliktir; bireysel/ücretsiz anahtar veya fiyat sayfada **yok**.
- <https://www.ap.org/terms-and-conditions/> (site şartları, © 2024; aynı sayfada 2007 tarihli abone şartları da var): "You may not (i) deep link or employ software or any automatic device, technology or algorithm, to 'crawl', 'scrape', search or monitor this Site and/or retrieve or copy Content…"; "repeated automated access … other than those made generally available by AP" yasak; robots.txt talimatlarına uyma yükümlülüğü; içerik "for personal non-commercial use only". AI / makine öğrenmesi / veri madenciliği maddesi **bulunamadı** (doğrulanmadı).
- <https://apnews.com/robots.txt>: `Disallow: /*.rss` ve `Disallow: /api/v2/feed/` (genel botlar için); GPTBot, ClaudeBot, CCBot, PerplexityBot vb. için `Disallow: /`. → apnews.com RSS'i otomatik kullanılamaz.
- <https://apnews.com/termsofservice>: **HTTP 403** (okunamadı, doğrulanmadı).

**Reuters** — okunma tarihi 2026-11-27
- <https://www.reuters.com/robots.txt>: "Collection of content, data and/or information from reuters.com through automated means is prohibited unless you have prior written consent from Reuters"; `User-agent: *` için `Disallow: /`.
- <https://www.reutersagency.com/content-delivery-platforms/api-integrations/>: teslim yolları **Reuters API** ve **Reuters MCP** ("AI-native gateway to trusted Reuters content"); <https://reutersagency.com/license-reuters-content/>: "Simply complete the form and a member of our sales team will be in touch". Ücretsiz plan veya fiyat **yok**.
- <https://www.reuters.com/info-pages/terms-of-use/>: **HTTP 401** (okunamadı) → AI, saklama ve gösterim şartları **doğrulanmadı**.

**The New York Times Developer API** — 2026-11-27
- <https://developer.nytimes.com/terms> ve `/faq`: HTTP 200 ama içerik yalnızca JavaScript ile yükleniyor; okuma aracı da bu alan adına erişemedi. Şartlar, limitler, AI maddesi ve maliyet **doğrulanmadı**. Önceki tur (M3.2) da erişememişti. Bilgi tabanından tahmin **yazılmadı**.

**NewsAPI.org** — okunma tarihi 2026-11-27
- <https://newsapi.org/pricing>: Developer: "100 requests per day", "Articles have a 24 hour delay", "Search articles up to a month old"; plan "development and testing in a development environment only". Business $449/ay (250.000 istek/ay), Advanced $1.749/ay.
- <https://newsapi.org/terms> (*Last updated: April 30, 2020*): Developer planı "cannot be used in a staging or production environment (including internally)"; "use the service to reproduce or republish copyrighted material" yasak; kaynak/atıf bilgisini değiştirmek yasak. Otomasyon, önbellek/saklama süresi ve AI maddesi **yok**.
- <https://newsapi.org/docs/endpoints/everything>: `source.name`, `url`, `publishedAt` (UTC), `content` "truncated to 200 chars".
- **Not:** bu uygulamanın kişisel haftalık raporu da "production (internally)" sayılabilir → ücretsiz plan uygun değil.

**Marketaux** — okunma tarihi 2026-11-27
- <https://www.marketaux.com/pricing>: ücretsiz 100 istek/gün, istek başına 3 makale; ücretli $29–199/ay. Gecikme/geçmiş **belirtilmemiş**.
- <https://www.marketaux.com/tos> (*Last updated January 10, 2021*; `/terms` → 404): "solely for your personal, non-commercial use"; "will not access the Site through automated or non-human means, whether through a bot, script or otherwise". Bu metnin **API'yi kapsayıp kapsamadığı belirtilmemiş**. AI, saklama, yeniden dağıtım maddesi yok.
- <https://www.marketaux.com/documentation>: anahtar `api_token` GET parametresi (URL'de taşınır — bu projenin "anahtar URL'ye girmez" ilkesiyle çelişir); `source` = "The domain of the source" (yayıncı adı değil).

**NewsAPI.ai (Event Registry)** — okunma tarihi 2026-11-27
- <https://newsapi.ai/terms> (*Last updated: October 7, 2026*): ücretsiz erişim "may not be used for any project, research, or application that produces commercial or institutional value, even indirectly"; veriyle "Process the data with your own software and with artificial intelligence systems … provided that such providers do not retain the data to train their own models"; "These Terms set no retention period"; "Share, sell, sublicense, or redistribute the data … as such" yasak; gösterim: "headlines, short excerpts, source names, publication dates, thumbnail images, and links"; "Attribution to Event Registry is not required".
- <https://newsapi.ai/plans>: ücretsiz 2.000 token (tek seferlik, süresiz), istek başına ≤100 makale, son 30 gün; ücretli 5K token $90/ay'dan. Gecikme **belirtilmemiş**; yayıncı adı alanının adı **doğrulanmadı**.
- AI izni bu adaylar arasında **tek açık** izindir; yine de proje kuralı gereği yalnızca başlık/URL/yayıncı/tarih saklanmalı.

### GNews mevcut kayıtlı veri analizi (yalnızca repo içi veri; yeni çağrı yok)

**Kanıt:** `backend/haber_takip.db` salt okunur sorgulandı: `raw_records` içinde `provider='gnews'` **10 kayıt** (tek koşu, `fetched_at` 2026-11-17 16:08:01 UTC — kodda `datetime.now(UTC)`), `source_articles` içinde 7 kayıt (`news_aggregated`, `wire_origin` hepsinde boş). Başka GNews kaydı, log veya canlı yakalanmış fixture yok (`tests/ingestion/test_gnews.py` fixture'ları elle yazılmış).

**`publishedAt` hakkında söylenebilenler:**
- 10/10 değer saat dilimli (`Z`) ve 2026-11-17 03:42:23Z – 04:05:59Z aralığında; alınma zamanına göre **12 sa 02 dk – 12 sa 26 dk** eski → resmî "12 saat gecikme" ile **tutarlı**.
- URL'de tarih taşıyan 4 kayıtta tarih uyumlu: ITV `2026-11-17`, Manila Times `2026/11/17` (×2), U.S. News `2026-11-16` (publishedAt 04:01Z = ABD Doğu saatiyle 16 Kasım akşamı; tutarlı ama bu bir çıkarımdır).
- 3 değer tam dakikada (`:00` saniye); U.S. News ve ITV kayıtlarının ikisi de **aynı an** `04:01:00Z`.

**Söylenemeyenler (veri yetersiz):** `publishedAt`'ın yayıncı sayfasındaki ilk yayın zamanına mı yoksa güncelleme zamanına mı karşılık geldiği (sayfalarla karşılaştırma yapılmadı; canlı çağrı yasak); gecikmenin her zaman 12 saat olduğu (tek koşu, tek sorgu).

**Ajans kopyası hakkında söylenebilenler:**
- 10 kaydın hiçbiri aynı başlığı/hikâyeyi tekrar etmiyor → bu örnekte **yinelenen ajans kopyası gözlenmedi**; ama tek sorgu/10 makale, GNews'in kopya ayıklayıp ayıklamadığını göstermeye **yetmez**.
- **2/10 kayıt basın bülteni dağıtımı:** Manila Times URL'leri `…/tmt-newswire/pr-newswire/…` içeriyor (Agile Robots, MiTAC). Yani GNews, editoryal haber gibi görünen **şirket basın bültenlerini** de "The Manila Times" yayıncı adıyla döndürebiliyor. Bu ikisi şirket eşleşmesi olmadığı için olaya bağlanmadı; ama kural olarak bu tür kayıtlar `company_pr` niteliğindedir, editoryal haber değildir.
- U.S. News (`/news/business/articles/…`, "Asian Shares Decline…") ve ITV (aynı `04:01:00Z`) kayıtlarının ajans (ör. AP) kökenli olması **olası ama doğrulanmadı**: saklanan veride byline/ajans alanı yok, sayfalar açılmadı.

**Sonuç:** GNews kaydı (`news_aggregated`) **bağımsız teyit gibi gösterilmez**; ajans kökenini ayırt edecek alan yok, basın bültenleri karışabiliyor. **Mühendislik önerisi (kod bu görevde yazılmadı):** URL yolunda `pr-newswire`, `businesswire`, `globenewswire` gibi dağıtıcı işaretleri olan toplayıcı kayıtları en azından not/uyarı ile ayırmak; ayrı bir görev olarak CEO'ya bırakıldı.

**Güncelleme (HABA-11, 2026-11-27) — basın bülteni dağıtıcıları ayrı tür:** GNews kayıtlarında URL alan adı `prnewswire.com`, `businesswire.com`, `globenewswire.com`, `accesswire.com`, `newsfilecorp.com` (alt alan adları dahil) **veya** URL yolunda tam segment `pr-newswire`/`prnewswire`/`business-wire`/`businesswire`/`globenewswire`/`accesswire`/`newsfile` olan kayıtlar `press_release_wire` türünü alır (`verification.aggregated_source_type`). Bu tür `company_pr` gibi **bağımsız teyit sayılmaz** (`corroborated` hesabına girmez) ve **birincil kaynak da sayılmaz** (toplayıcı üzerinden geldiği için şirketin kendi kanalı doğrulanmadı). Gruplamada "şirket" ailesindedir: haberle otomatik birleşmez, yalnızca öneri. **Sınırlar:** Finnhub URL'leri `finnhub.io` yönlendirmesi olduğundan Finnhub kayıtları bu yolla ayrılamaz (`news_aggregated` kalır); listede olmayan dağıtıcılar ve URL'sinde işaret taşımayan yeniden yayınlar yakalanmaz; mevcut veritabanı kayıtları yeniden sınıflandırılmadı (yalnızca yeni ingest). **HABA-16:** mevcut `gnews` kayıtları için `python -m app.ingestion.reclassify --source-types [--apply]` (varsayılan kuru çalıştırma); 2026-11-27 gerçek DB kuru çalıştırması 0 değişiklik gösterdi.

### Kurul kararı gereken maddeler
1. **AP veya Reuters lisansı** (ücretli, satış görüşmesi): gerçek ajans kökenli kaynağın tek yolu. Kişisel prototip için önerim: **şimdilik hayır**; ürünleştirme aşamasında yeniden açılsın.
2. **NewsAPI.ai ücretsiz planı:** "dolaylı da olsa ticari veya kurumsal değer" yasağı kişisel yatırım takibini kapsar mı — hukuki yorum gerekir; ayrıca hesabı kurulun açması gerekir. Kabul edilirse bile kaynak `news_aggregated` kalır (bağımsız teyit değil); harici AI izni şartlarda var ama `permissions.py` değişikliği ayrı bir kurul/mühendislik kararıdır.
3. **NYT Developer şartları:** kurul tarayıcıyla okuyup metni paylaşırsa yeniden değerlendiririm; aksi hâlde aday dışı.
4. **NewsAPI.org ücretli plan ($449/ay)**: önerim **hayır** (maliyet, yine toplayıcı).

## M4.1 — Kaynak ritmi ve bayatlık eşikleri (2026-11-27, HABA-19)

**Kapsam:** `backend/app/ingestion/runner.py::build_adapters` içinde kayıtlı her adaptör. Kaynak anahtarı = adaptörün `name` alanı (`ingestion_runs.provider` ile aynı). `official_rss` alt akış anahtarları `official_rss.py` içindeki `Feed` kimlikleridir. Bu turda **canlı API çağrısı yapılmadı**; yalnızca resmî belge sayfaları okundu. "Kodda" sütunu bugünkü `min_run_interval_minutes` değeridir (bilgi amaçlı).

**Tanımlar (öneri):** *Asgari toplama aralığı* = aynı sağlayıcı bu süreden sık çalıştırılmaz. *Bayat eşiği* = son başarılı (`ok` veya `partial`) `ingestion_runs` kaydından bu yana geçen süre bu değeri aşarsa arayüz "bayat" uyarısı gösterir. Yalnızca `is_configured()` doğru olan (açık) sağlayıcılar için uyarı verilmelidir; kapalı kaynak "bayat" değil "kapalı" gösterilir. Eşik, son *yayının* değil son *toplamanın* yaşıdır.

| Kaynak anahtarı | Beklenen yayın ritmi | Bilinen gecikme | Hız limiti / zorunlu başlıklar | Kodda | **Önerilen asgari aralık** | **Bayat eşiği** | Resmî kaynak | Kontrol |
|---|---|---|---|---|---|---|---|---|
| `sec_edgar` | Sürekli; bildirimler yayımlandıkça ("updated throughout the day, in real time, as submissions are disseminated") ✅. Başvuru/yayın saatleri bu turda okunan sayfalarda **not verified** | Submissions API: "typical processing delay of less than a second" ✅ | 10 istek/sn (kullanıcı başına, tüm makineler toplamı) ✅; **ad + e-posta içeren `User-Agent` zorunlu** (bölüm 1, önceki kontrol; bu turda okunan iki sayfada geçmiyor, Developer FAQ'ya yönlendiriyor) | 15 dk | **60 dk** — haftalık rapor için dakikalık tazelik gerekmez; şirket başına 1 istek kotayı zorlamaz | **48 saat** — hafta sonu/tatilde yeni bildirim olmaz ama toplama çalışabilir; 2 gün kaçan çalışma görünür olmalı | <https://www.sec.gov/search-filings/edgar-application-programming-interfaces>, <https://www.sec.gov/about/developer-resources> | 2026-11-27 |
| `eia` (`WCESTUS1`) | **Haftalık**: WPSR "10:30 a.m. eastern time on Wednesday"; tatil haftalarında **Perşembe 12:00 ET** (takvim tablosunda) ✅. Veri haftası Cuma ile biter (takvim tarihlerinden çıkarım 🟡) | Rapor yayını ile API güncellemesi arasındaki süre **not verified** (belgelerde yok) | Sayısal limit yayımlanmamış; aşılırsa anahtar "automatically but temporarily suspended" ✅. Anahtar URL sorgusunda | 60 dk | **360 dk** (6 saat) — veri haftada bir değişir; Çarşamba yayınını aynı gün yakalamaya yeter | **192 saat** (8 gün) — 7 günlük ritim + tatil kayması (1 gün) | <https://www.eia.gov/petroleum/supply/weekly/schedule.php>, <https://www.eia.gov/opendata/documentation.php> | 2026-11-27 |
| `official_rss` → `sec_press` | Düzensiz (SEC basın bültenleri); güncelleme sıklığı **not verified** ("not stated") | **not verified** | Akış sayfasında limit/başlık yok; kod SEC kuralı gereği `SEC_USER_AGENT` gönderir (10 istek/sn SEC geneli ✅) | 30 dk (sağlayıcı geneli) | **60 dk** | **48 saat** | <https://www.sec.gov/about/rss-feeds> | 2026-11-27 |
| `official_rss` → `fed_monetary`, `fed_enforcement` | Düzensiz (FOMC/uygulama duyuruları); sıklık **not verified** ("not stated") | **not verified** | Limit/başlık/otomasyon şartı **not stated**; kod e-postasız genel `User-Agent`, ≥1 sn aralık | 30 dk | **60 dk** | **48 saat** | <https://www.federalreserve.gov/feeds/feeds.htm> | 2026-11-27 |
| `official_rss` → `nvidia_newsroom`, `amd_ir`, `microsoft_source`, `google_blog`, `apple_newsroom` | Düzensiz (şirket duyuruları) — resmî ritim yok | **not verified**; Apple akışında yayın tarihi yok (yalnızca `updated`) | Limit yayımlanmamış ❌ (M3.1); `microsoft_source` `Crawl-delay: 10` ✅ (kodda uygulanıyor) | 30 dk | **60 dk** — M3.1'deki "≥30 dk" korumacı alt sınırının iki katı; izinsiz bot yasağı olan sitelerde (NVIDIA/Apple) isteği azaltır | **48 saat** | M3.1 tablosundaki robots/ToS bağlantıları | 2026-10-13 (M3.1) |
| `finnhub` | Sürekli (toplayıcı); resmî ritim **not verified** | **not verified** (canlıda en yeni haber "son birkaç saat" içindeydi, M3.4; resmî değer değil) | 60 çağrı/dk + 30/sn ✅; anahtar `X-Finnhub-Token` başlığında | 30 dk | **60 dk** — şirket başına 1 çağrı; kotaya uzak | **48 saat** | <https://finnhub.io/terms-of-service>; API belgesi bölüm M3.2 | 2026-10-15 (M3.4) |
| `gnews` (varsayılan **kapalı**) | Sürekli (toplayıcı) | Ücretsiz planda **12 saat gecikme** ✅ | 100 istek/gün, 1 istek/sn ✅; anahtar `X-Api-Key` başlığında | 60 dk | **360 dk** — 12 saat gecikmeli veride sık çalışma değer katmaz; çalıştırma başına ≤3 istekle günde ≤12 istek | **36 saat** (12 saat gecikme + 24 saat) | <https://gnews.io/pricing>, <https://docs.gnews.io> | 2026-11-17 (M4) |
| `alpha_vantage` (fiilen çalışmıyor) | — (ücretsiz anahtarda premium kapılı) | **not verified** | 25 istek/gün ✅ | 240 dk | **240 dk** (koddaki gibi) | **Uyarı yok** önerilir; açılırsa 48 saat | Bölüm 3 | 2026-10-13 |
| `gdelt` (varsayılan kapalı, 429) | **not verified** | **not verified** | "5 sn'de 1 istek" yalnızca 429 mesajından 🟡 | 15 dk | **60 dk** | **Uyarı yok** önerilir; açılırsa 48 saat | Bölüm 4 | 2026-10-13 |

**Varsayılan gerekçesi (`not verified` hücreler için):** resmî ritim/gecikme belgesi olmayan olay akışlarında (SEC/Fed duyuruları, şirket akışları, toplayıcılar) **60 dk aralık / 48 saat eşik** önerildi: ürün haftalık rapor üretir, dolayısıyla günlük tazelik yeterlidir; 48 saat bir hafta sonunu veya bir kaçan günü tolere eder ama iki günlük kesintiyi görünür kılar. Aralıklar mevcut kod değerlerinden **daha seyrek** (asla daha sık değil) seçildi.

**Doğrulanamayanlar:** SEC EDGAR başvuru/yayın saatleri; EIA API'nin rapordan ne kadar sonra güncellendiği; SEC/Fed RSS güncelleme sıklığı ve otomasyon şartları; şirket akışlarının ritmi; Finnhub haber gecikmesi; EIA'nın Kasım 2026 Şükran Günü haftası istisnası (takvim tablosunda listelenmemiş — normal Çarşamba yayını varsayılmamalı, 8 günlük eşik bunu karşılar).

### Backend Engineer için not (tek yapılandırma)
Değerleri tek bir sözlükte toplayın (anahtar = `adapter.name`; dakika / saat):

```
sec_edgar:     min_interval_min=60,  stale_after_h=48
eia:           min_interval_min=360, stale_after_h=192
official_rss:  min_interval_min=60,  stale_after_h=48
finnhub:       min_interval_min=60,  stale_after_h=48
gnews:         min_interval_min=360, stale_after_h=36
alpha_vantage: min_interval_min=240, stale_after_h=None  # uyarı yok
gdelt:         min_interval_min=60,  stale_after_h=None  # uyarı yok
```

- Eşik sağlayıcı düzeyindedir; `official_rss` alt akışları ayrı eşik gerektirmez (bir akışın başarısızlığı zaten `partial` olarak raporlanıyor). Akış bazında uyarı istenirse aynı 48 saat kullanılabilir.
- Uyarı yalnızca `is_configured()` doğru olan sağlayıcılar için gösterilmeli; `disabled` durumu bayatlık değildir.
- **Uygulandı (M4.2, HABA-20):** değerler `backend/app/ingestion/schedule.py::SCHEDULE` içinde; durum `GET /api/sources/status` → `freshness`.
- `min_run_interval_minutes` değerlerini yükseltmek bir davranış değişikliğidir (`--force` yine aşar); zamanlanmış toplama bu aralıkları alt sınır olarak kullanmalı.
- **Uygulandı (M4.3, HABA-21):** `python -m app.ingestion --due` bu aralıkları son gerçek denemeden (başarılı veya hatalı) itibaren alt sınır olarak uygular; kapalı kaynakları açmaz.

## M2.6 sonrası kayıt anlamları (özet)

| Kaynak | Kayıt türü | Olay listesinde | Doğrulama anlamı | Yayın tarihi |
|---|---|---|---|---|
| SEC 8-K (içerikli kalem) | `event` | evet | Resmî belge mevcut | `acceptanceDateTime` (gerçek) |
| SEC 8-K (yalnızca 9.01), 10-K, 10-Q, 6-K, 20-F | `document` | hayır (`kind=document`) | Resmî belge mevcut | `acceptanceDateTime` (gerçek) |
| EIA veri noktası | `indicator` | hayır (`kind=indicator`) | Resmî veri mevcut | **yok** (alınma zamanı yayın değildir) |
| Alpha Vantage haberi | `event` (tür bilinmiyor) | evet, otomatik birleşmez | `single_source` | `time_published` |
| GDELT haberi | `event` (tür bilinmiyor) | evet, otomatik birleşmez | `single_source` | **yok** (`seendate` = ilk görülme, ayrı alan) |
| SEC/Fed resmî duyurusu (`official_rss`) | `event` (tür bilinmiyor) | evet, otomatik birleşmez | `confirmed_by_primary_source` = **resmî belge mevcut** (editoryal haber doğrulaması değil) | `pubDate` (gerçek) |
| **Bağımsız haber toplayıcı** (`finnhub`, `news_aggregated`) | kural sınıflı olay | evet | `single_source`; bağımsız kaynak sayısı 1 (toplayıcı) | UNIX `datetime` (gerçek) — **canlı denenmedi** |
| **Şirket IR/basın duyurusu** (`official_rss`, `company_pr`) | kurallı sınıf (`earnings`, `m_and_a`…) veya `""`; rutin ilan → `document` | `event` evet; `document` hayır | **`single_source`**: şirketin KENDİ açıklaması, bağımsız teyit yok | `pubDate` (NVIDIA/AMD/MSFT/Google); Apple: yalnızca `updated` → yayın tarihi yok |

- **Şirket eşleştirme:** AV yalnızca `ticker_sentiment` içinde izlenen ticker `relevance_score >= 0.5` ise; GDELT yalnızca başlıkta TAM KELİME olarak yalnızca BİR izlenen şirket geçiyorsa. Aksi hâlde kayıt ham saklanır, olaya bağlanmaz (`raw_records.note` nedeni yazar).
- **EIA değişimi:** satırlar `period`'a göre sıralanır; değişim, sayısal değeri olan bir önceki dönemle hesaplanır ve hangi dönemle kıyaslandığı claim'de yazar.
- **Belge doğrulaması ≠ iddia doğrulaması:** bir habere kural eşleşmesiyle (şirket/tür/tarih) bağlanan resmî belge, haberin ayrıntılarını doğrulamaz; durum yalnızca haber kaynaklarına göre hesaplanır.
- M2.6 öncesi kaydedilen satırlar (başlık/claim metni) eski biçimini korur; yeni toplamalar yeni etiketlerle gelir.

## Ortak ilkeler (uygulamada)

- Tüm adaptörler `backend/app/ingestion/` altındadır; router/frontend sağlayıcı kodu içermez. Ham kayıt `raw_records`, normalize edilmiş kayıt `source_articles` (+ `events`) tablosundadır.
- Hiçbir kayıt "doğrulanmış haber" sayılmaz: yalnızca resmî belge/veri (`primary_filing`, `official_data`) `confirmed_by_primary_source` (= *resmî belge mevcut*) alır; bu, belgedeki beyanların doğruluğu değildir. Haber kayıtları `single_source` kalır.
- Sağlayıcı olayları doğrudan oluşturmaz; hepsi `apply_grouping` (gruplama + doğrulama) üzerinden geçer. Olay türü bilinmeyen (haber) kayıtlar otomatik birleştirilmez.
- Önem puanı girdileri kural tabanlı ve **geçicidir** (`watchlist.py`); yatırım değerlendirmesi değildir.
- Paralel istek yok; kayıt başına en az-aralık koruması; 429/`Retry-After`, zaman aşımı, 5xx için sınırlı yeniden deneme (en çok 2). Eksik alanlı kayıt atlanır, çökmez.
- Fixture'lar (`backend/tests/ingestion/helpers.py`) **elle yazılmıştır**, canlı yanıttan yakalanmamıştır.
