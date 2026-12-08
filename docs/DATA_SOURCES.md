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
- ~~Doğrulanmayanlar~~ — **M10.14 (2026-12-03) canlı doğrulandı**, kodda `verified=True`, varsayılan olarak çekilir:

  | Seri | Rota | API'deki resmî ad (`series-description`) | Birim | Son 3 dönem (canlı) |
  |---|---|---|---|---|
  | `WGTSTUS1` | `petroleum/stoc/wstk` | U.S. Ending Stocks of Total Gasoline (Thousand Barrels) | `MBBL` | 2026-11-20 → 217 682; 11-13 → 215 949; 11-06 → 210 757 |
  | `WDISTUS1` | `petroleum/stoc/wstk` | U.S. Ending Stocks of Distillate Fuel Oil (Thousand Barrels) | `MBBL` | 2026-11-20 → 105 616; 11-13 → 104 901; 11-06 → 103 330 |
  | `NW2_EPG0_SWO_R48_BCF` | `natural-gas/stor/wkly` | Weekly Lower 48 States Natural Gas Working Underground Storage (Billion Cubic Feet) | `BCF` | 2026-11-20 → 3 858; 11-13 → 3 882; 11-06 → 3 862 |

  Kontroller: `wstk` seri listesinde iki kimlik VAR; `natural-gas/stor/wkly` rota meta verisi HTTP 200 (frekans yalnız `weekly`, `YYYY-MM-DD`; facet'ler duoarea/product/process/series; veri kolonu `value`); her seri için `length=3` veri isteği HTTP 200 (toplam satır: 1925 / 2304 / 882). Doğal gaz bilgi sayfası `https://ir.eia.gov/ngs/ngs.html` açılıyor ("Weekly Natural Gas Storage Report - EIA"; imzalı bir adrese yönlendirir, giriş adresi bağlantı olarak kullanılır). Toplam 5 API isteği + adaptör üzerinden yazmasız 4 istek. Benzin serisinin Türkçe adı "motor benzini"nden "toplam benzin"e düzeltildi (resmî ad "Total Gasoline"). `BCF = milyar fit küp` açıklaması da `MBBL` gibi kayda yazılır; değer dönüştürülmez.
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

### GDELT — 4. canlı deneme (M10.17, 2026-12-03)
- **Tek istek**, adaptörün kendisiyle (`GdeltAdapter.fetch`; izleme listesi sorgusu, `maxrecords=5`, son 24 saat), yeniden deneme yok, DB'ye yazma yok: **HTTP 429**, 12,0 sn. Bu, ~2 aydır GDELT'e giden ilk istekti.
- M3.1'de tek kelimelik sorgu da aynı sonucu vermişti; yani neden sorgunun uzunluğu değil, IP/trafik düzeyinde bir sınır görünüyor 🟡 (GDELT bunu açıklamıyor).
- **Sonuç:** dört denemenin dördü 429. GDELT bu ortamdan **kullanılamaz**; adaptör varsayılan **kapalı** kalır, yeniden denenmeyecek. Alternatif (GDELT'in kendi önerisi: ngrams veri seti / BigQuery) farklı bir mimari ve kapsam dışı.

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

- **Kullanım şartları/limit doğrulanamayanlar:** hiçbir şirket sitesi RSS akışı için açık bir otomasyon izni veya istek limiti yayımlamıyor ❌. NVIDIA ve Apple ToS'u genel bir bot/scrape yasağı içeriyor; akışlar şirketlerin **kendi yayımladığı, amaçlı sunulan** makine okunur kanallardır ve `robots.txt` bunları engellemiyor, ancak bu hukuki görüş değildir. AMD ve Google şartları M10.15'te (2026-12-03) okundu; aşağıdaki bölüme bakın. Bu yüzden: **kişisel, yerel kullanım**, akış başına **çalıştırma başına 1 istek**, çalıştırmalar arası ≥30 dk, yalnızca başlık+bağlantı+tarih saklama, tam metin/görsel saklamama. **Ürünleştirmeden önce her şirketin şartları/izni ayrıca alınmalı.**
- **Kapsam dışı bırakılan (HTML-only):** Alphabet IR, Amazon IR — RSS yok; otomatik HTML kazıma için önce şartlar/`robots.txt`/sayfa yapısı incelendi: `robots.txt` engellemiyor ama RSS dışı kazıma açıkça izinli değil ve sayfalar JS/şablon bağımlı → uygulanmadı.
- **Canlı sonuç (aynı gün):** 5 akışın hepsi **HTTP 200**, **23 duyuru**; tarih kaynakları: `pubDate` (NVIDIA/AMD/Microsoft/Google), `updated` (Apple, 5 kayıt → yayın tarihi "mevcut değil"). Makale URL'si kontrolü: NVIDIA, AMD, Google, Apple örnekleri HTTP 200 + başlık kelimeleri sayfada ✅; Microsoft örneği botlara 403 (başka bir Microsoft makalesi başka yolla doğrulandı). Duyuru metni saklanmadı.
- **Başlık sınıflandırması** (`backend/app/ingestion/classify.py`; kural tabanlı, yalnızca başlık, kural kimliği `claim`'e yazılır, **emin değilse açık bırakılır**): *rutin* `scheduled_event` (sonuç/kazanç çağrısı ilanı, webcast, konferansa katılım, yatırımcı günü → `kind=document`, olay listesine **girmez**); *olay*: `earnings` (sonuç açıklaması), `m_and_a`, `management_change`, `restructuring`, `dividend`, `product_or_partnership`; kalan **sınıflandırılmaz** (`event_type=""`, olay). Canlıda: 17 sınıflandırılmamış, 4 ürün/ortaklık, 1 satın alma (AMD → World Labs), 1 rutin ilan (AMD sonuç tarihi duyurusu → belge). Sınırlar: yalnızca İngilizce başlık kalıpları; yanlış sınıflandırma olabilir; önem puanı geçici.

### M10.15 — AMD ve Google kullanım şartları (2026-12-03)

Uygulama bu iki akıştan zaten topluyordu (`amd_ir`, `google_blog`); şartları M3.1'de okunamamıştı. Bu turda resmî sayfalar tarayıcıda okundu (çerez onayı verilmedi). Bu bir hukuki görüş değildir.

| | AMD | Google (`blog.google`) |
|---|---|---|
| Şart sayfası | `https://www.amd.com/en/legal/copyright.html` ("Terms of Use / Copyright"; `ir.amd.com` alt bilgisinde yalnız bu sayfaya bağlantı var, IR alt sitesine özel şart bulunamadı) | `https://policies.google.com/terms` ("Effective July 30, 2026"; `blog.google` alt bilgisindeki "Terms" bağlantısı) |
| Otomatik erişim | Açık bir bot/otomasyon maddesi **yok**. Site "kişisel ve/veya bilgi amaçlı" kullanım için; siteyi kesintiye uğratmaya çalışmak yasak. | Otomatik erişim, sayfaların makine okunur talimatlarına (ör. `robots.txt`) **aykırıysa** yasak. `blog.google/robots.txt` yalnız arama yollarını kapatıyor; RSS kapalı değil. |
| İçeriğin kullanımı | Materyaller "iş, ticari veya kamusal amaçla" çoğaltılamaz, yeniden yayımlanamaz, indirilemez, iletilemez; yazılı izin olmadan dağıtılamaz. | Google içeriği şartların izin verdiği ölçüde kullanılabilir; marka/yasal bildirimler kaldırılamaz. Başkalarına ait içerik izinsiz kullanılamaz. |
| AI ile işleme | Ayrıca ele alınmıyor. | Hizmetlerden alınan **yapay zekâ üretimi** içerikle model geliştirmek yasak (blog duyurusu bu kapsamda değil); başka bir AI maddesi yok. |
| `robots.txt` (yeniden kontrol) | `ir.amd.com`: yalnız `/form-submit` kapalı, crawl-delay yok | yalnız `/search` yolları kapalı, crawl-delay yok |

**Sonuç ve uygulama:**
- Mevcut kullanım (kişisel, yerel; akış başına 60 dakikada en çok 1 istek; yalnız başlık, bağlantı ve tarih; tam metin veya görsel yok) iki sayfanın okunan maddeleriyle **çelişmiyor**. Kodda değişiklik gerekmedi.
- **Ürünleştirme** (başka kullanıcılara sunma) AMD şartlarındaki "ticari/kamusal amaç" yasağına girer → önce AMD'den yazılı izin gerekir. Google için de yeniden yayımlama ayrıca değerlendirilmelidir.
- AI izin kaydı (`analysis/permissions.py`) `official_rss` için `external_ai="unverified"` kalır; açıklaması okunan şartlarla güncellendi. Harici AI'ye gönderim yok.
- **Bulunan ve düzeltilen hata:** ilk canlı çalışmada iki *farklı* Apple duyurusu otomatik birleşti: gruplamanın "ortak sayısal bilgi" sinyali, makine üretimi `claim` metnindeki ISO zaman damgalarından (`2026-10-13T12:5…`) rakam çıkarıyordu. Düzeltme: zaman damgaları sayısal sinyalden ayıklanıyor ve `claim` bu sinyalden çıkarıldı (regresyon testi var). Hatalı birleşmiş canlı kayıtlar (yalnızca bu turdaki `company_pr`, 23 kaynak/22 olay/23 ham kayıt) güvenli işlemle kaldırılıp düzeltilmiş kodla yeniden alındı; mevcut SEC/EIA/Fed/demo kayıtlarına dokunulmadı.


### M10.16 — Alphabet ve Amazon akış araştırması (2026-12-03; kod değişikliği yok)

| | Alphabet | Amazon |
|---|---|---|
| Resmî akış | **Yok.** `abc.xyz/investor/rss` ve `abc.xyz/rss` → HTTP 404; M3.1 bulgusu (yalnız HTML ve e-posta uyarısı) geçerli. | **Var:** `https://www.aboutamazon.com/rss/feed.rss` — `aboutamazon.com` ana sayfası bunu `<link rel="alternate" type="application/rss+xml">` ile resmî olarak duyuruyor. HTTP 200, RSS 2.0, kanal "Amazon News", 10 öğe; hepsinde `pubDate`; `guid` izleme parametresiz makale adresi, `link`'te `?utm_source=rss` var (uygulama `canonical_url` ile zaten temizliyor). İçerik Amazon'un kendi duyuruları (AWS, cihazlar, Amazon Leo, sürdürülebilirlik vb.) → `company_pr` olur. IR sitesi (`ir.aboutamazon.com`) ve basın merkezi (`press.aboutamazon.com`) için akış bulunamadı (`/rss`, `/rss/news-releases.xml` → 404). |
| `robots.txt` | `User-agent: *`, `Crawl-delay: 10`, `Allow: /` | `aboutamazon.com` ve `press.aboutamazon.com`: `User-agent: *`, `Crawl-delay: 10`, Disallow yok |
| Kullanım şartları | Google ToS (M10.15) | `aboutamazon.com` alt bilgisi yalnız amazon.com **Conditions of Use** sayfasına bağlanıyor (`amazon.com/gp/help/customer/display.html?nodeId=508088`). Bu sayfa Claude'un tarayıcısında **"Access restricted"** gösterdi: yetkisiz yapay zekâ ajanının erişimi Conditions of Use'a aykırı sayılıyor. Engel aşılmadı ("Continue" tıklanmadı) → **şartlar okunamadı (not verified).** |

**Şartlar (kurul tarafından okunup sohbete kopyalandı, 2026-12-03):** "LICENSE AND ACCESS" maddesi lisansı "personal and non-commercial use" ile sınırlıyor ve lisansın kapsamadığı kullanımlar arasında "any use of data mining, robots, or similar data gathering and extraction tools" sayıyor; yazılı izin olmadan ticari amaçla çoğaltma da yasak.

**Kurul kararı (kurulun sözü: "tamam amazonu ekleme"):** Amazon akışı **eklenmedi**, kapsam dışı. Gerekçe: madde otomatik toplama araçlarını açıkça lisans dışında bırakıyor ve Amazon yapay zekâ ajanlarını aktif olarak engelliyor; NVIDIA/Apple emsaline rağmen kazanç (Amazon gelişmeleri zaten SEC EDGAR ve Finnhub üzerinden geliyor) riske değmez. Bu bir hukuki görüş değildir. Kullanılan istekler: 2 robots.txt + 6 adres denemesi + 2 akış isteği + 2 ana sayfa isteği, aralarında ≥10 sn (crawl-delay).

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
| `alpaca` (varsayılan **kapalı**) | Sürekli (toplayıcı) | Basic: bitiş "15 dk önce" (doküman); canlı ilk sayfada en yeni haber ~13 saat önce (bkz. M9.1) | 200 istek/dk ✅; anahtarlar başlıkta | 60 dk | **60 dk** — çalıştırma başına 1 (en çok 2) istek | **24 saat** | <https://docs.alpaca.markets/us/reference/news-3> | 2026-12-01 (M9.1) |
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

## M5.0 — Kongre bildirimleri (2026-11-27, HABA-23)

**Yöntem:** yalnızca herkese açık bilgi/şart sayfaları ve resmî yasa metinleri okundu; sayfa başına tek GET, istekler arasında ≥2 sn, tanımlayıcı `User-Agent` (`HaberTakipResearch/1.0 (personal research; docs only)`). **Yapılmadı:** form gönderme (House arama formu dahil), şart kabul ekranını geçme, hesap açma, CAPTCHA, toplu indirme (House yıllık ZIP'leri için yalnızca `HEAD`). 403 engeli tarayıcı taklidiyle **aşılmaya çalışılmadı**. Hukuki görüş değildir. Tüm kontroller **2026-11-27** tarihlidir.

### Özet karar tablosu

| Kaynak | Resmî erişim yolu | Otomasyon | Karar |
|---|---|---|---|
| **House — Clerk FD/PTR** (`disclosures-clerk.house.gov`) | Arama formu (POST + anti-forgery token), yıllık ZIP dosyaları, belge başına PDF | `robots.txt` **yok (404)**; sitede otomasyon/şart metni **bulunamadı**; tanımlayıcı UA ile 200 yanıt | 🟡 **approved with conditions** — kişisel, ticari olmayan, düşük hızlı kullanım; entegrasyon yine de kurul onayını bekler (aşağıdaki koşullar) |
| **Senate — eFD** (`efdsearch.senate.gov`) | Şart kabul ekranı + arama (bilinen yapı; bu turda **okunamadı**) | Ana sayfa **ve** `robots.txt` → **HTTP 403** (Akamai "Access Denied"), iki farklı okuma aracıyla | ❌ **not approved (şimdilik)** → kurul şart metnini tarayıcıda okuyup paylaşırsa yeniden değerlendirilir: **needs board decision** |
| **Yasal çerçeve** (5 U.S.C. §13107(c)) | — | — | Kişisel kullanım: kısıta takılmıyor gibi görünüyor (yorum, hukuki görüş değil). **Ürünleştirme / ticari kullanım → needs board decision (hukuki inceleme)** |
| Üçüncü taraf toplayıcılar | — | — | Değerlendirilmedi; **birincil kaynak değil** |

### 1) House — Clerk of the House Financial Disclosure

**Kanıtlar (2026-11-27):**
- <https://disclosures-clerk.house.gov/FinancialDisclosure> → 200; içerik `ViewReport`, `ViewSearch` alt görünümlerinden yükleniyor.
- <https://disclosures-clerk.house.gov/FinancialDisclosure/ViewReport> → 200: "These reports are filed with the Clerk of the House as required by Title I of the Ethics in Government Act of 1978, as amended." ve "Section 8 of the STOCK Act of 2012, as amended, requires the Clerk of the House of Representatives to provide online public access to financial disclosure reports filed by Members of Congress and candidates for Congress." Sayfada "DOWNLOAD FINANCIAL DISCLOSURE REPORTS BY YEAR" başlığıyla `/public_disc/financial-pdfs/{2008…2026}FD.zip` bağlantıları var.
- `HEAD https://disclosures-clerk.house.gov/public_disc/financial-pdfs/2026FD.zip` → 200, `application/x-zip-compressed`, `Content-Length: 66822`, `Last-Modified: Thu, 26 Nov 2026 14:00:32 GMT`. **Çıkarım (doğrulanmadı):** 66 KB boyut, PDF'leri değil bir **dizin** (indeks) dosyasını içerdiğini düşündürüyor; güncelleme sıklığı yalnızca bu tek `Last-Modified` değerinden bilinmiyor. **ZIP içeriği (dosya adları, XML/TXT alanları) not verified** — toplu indirme yasağı gereği açılmadı.
- <https://disclosures-clerk.house.gov/FinancialDisclosure/ViewSearch> → 200. Arama formu (soyadı, yıl, eyalet, bölge) `POST /FinancialDisclosure/ViewMemberSearchResult` + anti-forgery token kullanıyor; **gönderilmedi**. Sayfadaki uyarı (birebir):
  > "It is unlawful to use the information contained in these Financial Disclosure Statements for (A) any unlawful purpose, (B) any commercial purpose, other than by news and communications media for dissemination to the general public, (C) determining or establishing the credit rating of any individual, or (D) use, directly or indirectly, in the solicitation of money for any political, charitable, or other purpose. See 5 U.S.C. app. § 105(c)(1),(2). In conformity with 2 U.S.C. § 104e(b)(3), certain personally identifiable information in these reports, not required to be disclosed, has been redacted."
- <https://disclosures-clerk.house.gov/robots.txt> → **404** (robots kuralı yok). Site genelinde bir kullanım şartı / otomasyon / hız limiti sayfası **bulunamadı**: `/PrivacyPolicy` → 404; menüdeki "Terms of Service" bağlantısı (<https://clerk.house.gov/member_info/Terms_of_Service.pdf>) bir **kullanım şartı değil**, üyelerin görev süreleri listesidir (karıştırılmamalı).
- <https://fd.house.gov/> → yalnızca **bildirim sahiplerinin** giriş ekranı (dosyalama sistemi); kamu erişimi için değil.
- PTR PDF'lerinin URL kalıbı, belge kimliği (DocID) biçimi ve arama sonucu sayfasının yapısı **not verified** (form gönderilmedi).
- Belge biçimi: House Ethics talimatı, PTR'lerin "either by using the electronic filing system or submitting a paper form via hand-delivery or mailed" yoluyla verildiğini yazıyor (<https://ethics.house.gov/wp-content/uploads/2026/07/7-8-2026-2025-Published-Instruction-Guide.pdf>, s. 2). Yani kamuya açık belgeler **iki tür** olabilir: elektronik sistemden üretilmiş PDF ve kâğıt formun **taraması**. Kamu tarafında hangi oranda tarama/el yazısı olduğu **not verified**.

**Koşullar (approved with conditions):**
1. Yalnızca kişisel, ticari olmayan kullanım (§13107(c)(1)(B)); ürünleştirme öncesi hukuki inceleme (kurul).
2. Önce **kurul onayıyla tek bir yıllık ZIP** (ör. `2026FD.zip`, ~66 KB) indirilip içerik yapısı belgelenmeli; PTR PDF URL kalıbı buradan doğrulanmalı. Bu adım yapılmadan adaptör yazılmamalı.
3. Arama formuna otomatik POST **yapılmamalı** (anti-forgery token'lı insan arayüzü); veri yalnızca yıllık ZIP indeksi + belge başına PDF bağlantısıyla alınmalı.
4. Hız: robots/limit yayımlanmadığından korumacı varsayılan — **istekler arası ≥2 sn, paralel yok, ZIP için günde en çok 1 indirme ve `If-Modified-Since`/`Last-Modified` ile koşullu istek**; PDF'ler yalnızca yeni DocID için bir kez indirilir.
5. Tanımlayıcı `User-Agent`; 4xx/5xx'te geri çekilme.
6. Tarama/el yazısı PDF'ler: OCR ile **uydurma veri üretilmemeli**; çıkarılamayan alanlar boş bırakılır, kayıt "elle kontrol gerekli" işaretlenir.
7. Arayüzde §13107(c) uyarısı ve "bildirimler gecikmelidir / portföyün tamamı değildir / yatırım sinyali değildir" notu (CLAUDE.md §6).
8. Saklama: §13107(d)(2) Kongre üyesi raporlarını üyelik bitiminden sonra 6 yıl kamuya açık tutar; ardından resmî kaynaktan kalkabilir → resmî bağlantı kırılabilir, `fetched_at` ve belge kimliği saklanmalı.

### 2) Senate — eFD (Electronic Financial Disclosure)

**Kanıtlar (2026-11-27):**
- `curl` (tanımlayıcı UA): <https://efdsearch.senate.gov/robots.txt> → **403** "Access Denied" (Akamai `errors.edgesuite.net` referansı); <https://efdsearch.senate.gov/search/home/> → **403**; <https://www.senate.gov/robots.txt> → **403**.
- Ayrı web okuma aracı: `efdsearch.senate.gov/search/home/`, `efdsearch.senate.gov/robots.txt`, `www.senate.gov/legislative/common/briefing/public_disclosure.htm`, `ethics.senate.gov/public/index.cfm/financialdisclosure` → hepsi **403**.
- **Şart kabul ekranının metni not verified** (okunamadı). `robots.txt` içeriği **not verified**. Hız limiti, otomasyon izni, belge biçimleri (elektronik HTML/PDF, kâğıt tarama) **not verified**.
- Yorum: kenar ağ (CDN) katmanı otomatik okuyuculara erişimi reddediyor; bu, otomatik toplamaya **izin verilmediğine işaret** olarak ele alınmalı (kesin şart metni değildir). Bu engeli tarayıcı kimliği taklidiyle aşmak bu projenin ilkelerine aykırıdır.

**Karar:** ❌ **not approved (şimdilik)**. Yeniden değerlendirme için kurulun bir tarayıcıda (1) `efdsearch.senate.gov/search/home/` şart ekranının **tam metnini** kabul etmeden kopyalaması, (2) `efdsearch.senate.gov/robots.txt` içeriğini paylaşması gerekir → **needs board decision**. Olası yollar: (a) Senate modülünü ertelemek (önerim), (b) kurul şart metnini elle sağlar, yeniden incelerim, (c) Secretary of the Senate Public Records ofisine yazılı erişim sorusu (kurulun iletişimi).

### 3) Yasal çerçeve (resmî metin)

- **5 U.S.C. §13107(c)(1)** — <https://www.govinfo.gov/content/pkg/USCODE-2025-title5/html/USCODE-2025-title5-partIV-chap131-subchapI-sec13107.htm> (eski 5 U.S.C. app. §105(c); kod sayfası "derived from section 105 of the Ethics in Government Act of 1978"):
  > "It shall be unlawful for any person to obtain or use a report— (A) for any unlawful purpose; (B) for any commercial purpose, other than by news and communications media for dissemination to the general public; (C) for determining or establishing the credit rating of any individual; or (D) for use, directly or indirectly, in the solicitation of money for any political, charitable, or other purpose."
  - §13107(c)(2): Attorney General hukuk davası açabilir; ceza "not to exceed $10,000".
  - §13107(b)(1): raporlar alındıktan sonra **30 gün içinde** kamu incelemesine açılır.
  - §13107(b)(2): kâğıt yolla erişimde yazılı başvuru (ad, meslek, adres, yasakların bilindiği beyanı) gerekir. **Ancak** STOCK Act §8(b)(2) (P.L. 113-7 ile değişik hâli): "For purposes of filings under paragraph (1)(B), section 105(b)(2) of the Ethics in Government Act of 1978 does not apply" → çevrimiçi veritabanı erişiminde bu başvuru şartı uygulanmaz.
  - §13107(d)(2)(A): Kongre üyesi raporları "until a date that is 6 years from the date the individual ceases to be a Member of Congress" kamuya açık kalır.
  - **Not:** <https://uscode.house.gov/> doğrudan bölüm bağlantıları bu tarihte **404** döndü (sitede "temporary format" uyarısı var); bu yüzden govinfo (resmî GPO yayını) kullanıldı.
- **5 U.S.C. §13105(l)** (PTR süresi) — <https://www.govinfo.gov/content/pkg/USCODE-2025-title5/html/USCODE-2025-title5-partIV-chap131-subchapI-sec13105.htm>: "Not later than 30 days after receiving notification of any transaction … but in no case later than 45 days after such transaction"; liste "(9) A Member of Congress" içerir. → **İşlem tarihi ile bildirim tarihi arasında yasal olarak 45 güne kadar fark olabilir**; ayrıca yayımlama 30 gün daha sürebilir (§13107(b)(1)). Geç dosyalama olasılığı bu turda araştırılmadı.
- **5 U.S.C. §13104(a)(5)** (ne raporlanır): "a brief description, the date, and category of value of any purchase, sale or exchange … which exceeds $1,000 … in stocks, bonds, commodities futures, and other forms of securities". **§13104(d)(1)** değer kategorileri: "(A) not more than $15,000; (B) greater than $15,000 but not more than $50,000; … (I) greater than $25,000,000 but not more than $50,000,000; and (J) greater than $50,000,000" — <https://www.govinfo.gov/content/pkg/USCODE-2025-title5/html/USCODE-2025-title5-partIV-chap131-subchapI-sec13104.htm>. → **Kesin tutar yasal olarak raporlanmaz; yalnızca aralık.**
- **STOCK Act** (P.L. 112-105, §6 ve §8) — <https://www.govinfo.gov/content/pkg/PLAW-112publ105/html/PLAW-112publ105.htm>; **P.L. 113-7** (15 Nis 2013) değişikliği — <https://www.govinfo.gov/content/pkg/PLAW-113publ7/html/PLAW-113publ7.htm>. P.L. 113-7, §8(b)(1)(B)'yi "through databases that are maintained on the official websites of the House of Representatives and the Senate" olarak yeniden yazdı; orijinal metindeki "allow the public to search, sort, and download data" ifadesi ve §8(b)(2)'nin ilk iki cümlesi ("No login shall be required…", "A login protocol with the name of the user…") **çıkarıldı**. → **Yasada makine okunur toplu indirme yükümlülüğü yok**; House'un ZIP'i bir hizmettir, hak değildir.

**Uyumluluk yorumu (hukuki görüş değil):** tek kullanıcılı, ticari olmayan kişisel piyasa takibi (c)(1)(A)–(D) maddelerine doğrudan girmiyor gibi görünüyor. Ürün **ücretli/ticari** hâle gelirse (B) maddesi ("other than by news and communications media for dissemination to the general public") doğrudan risk oluşturur → ürünleştirme kararı öncesi **hukuki inceleme gerekir (needs board decision)**.

### 4) Üçüncü taraf toplayıcılar (değerlendirilmedi)

Capitol Trades, Quiver Quantitative, Unusual Whales, House Stock Watcher / Senate Stock Watcher, Financial Modeling Prep (Senate/House trading uç noktaları), Finnhub (congressional trading). **Hiçbiri birincil kaynak değildir**; şartları, lisansları ve veri doğruluğu bu turda **incelenmedi**. Kullanılsa bile her kayıt resmî belge bağlantısıyla eşleşmeden `confirmed_by_primary_source` sayılmamalı; aynı resmî belgeden türeyen toplayıcı kayıtları bağımsız teyit **değildir**.

### 5) Alan eşleştirmesi (CLAUDE.md §6)

Kaynak: House Ethics talimatı, PTR sütun açıklamaları (s. 15, yukarıdaki PDF): "Date of Transaction", "Date Notified of Transaction", "Amount of Transaction", "Type of Transaction" (purchase, full sale, partial sale, exchange), varlık adı ("not just the ticker symbols (using both is the best practice)"), SP/DC/JT sahiplik sütunu ve "Transaction in a Spouse or Dependent Children Asset over $1,000,000" sütunu.

| CLAUDE.md §6 alanı | House PTR | Senate eFD | Biçim / not |
|---|---|---|---|
| Üye adı | ZIP indeksi (içerik **not verified**) + belge başlığı | **not verified** | — |
| Meclis | Kaynağın kendisi (`house`) | Kaynağın kendisi (`senate`) | Kaynaktan türetilir, belgeden değil |
| Varlık (şirket/varlık adı) | PTR "Asset" sütunu (tam ad zorunlu) | **not verified** | PDF metni; taramada OCR gerekir |
| Hisse sembolü | Aynı sütunda **isteğe bağlı** ("best practice") | **not verified** | **Eksik olabilir**; addan sembol çıkarımı yapılırsa "türetilmiş" işaretlenmeli |
| İşlem türü | purchase / full sale / partial sale / exchange | **not verified** | Kapalı liste; bilinmeyen değer `other` + ham metin |
| **İşlem tarihi** | "Date of Transaction" — "generally the date the security was traded" | **not verified** | Belge içi; `transaction_date` |
| Bildirim tarihi (üyeye bildirildiği) | "Date Notified of Transaction" | **not verified** | Belge içi; `notified_date` — işlem tarihinden **ayrı** |
| **Bildirim (dosyalama) tarihi** | ZIP indeksi / belge (alan adı **not verified**) | **not verified** | `filed_date`; yasal üst sınır: işlemden ≤45 gün |
| Kamuya açılma | §13107(b)(1): alındıktan ≤30 gün | aynı yasa | Kesin yayım zamanı kaynakta **not verified** |
| Tutar aralığı | "Amount of Transaction" kategori kutusu | **not verified** | Etiket **birebir** saklanır; yasal kategoriler §13104(d)(1). Form üzerindeki tam etiket metinleri (ör. ilk dilimin "$1,001 –" ile başlayıp başlamadığı) **not verified** (PDF'te görsel) |
| Resmî belge bağlantısı | `/public_disc/…` PDF (kalıp **not verified**) | **not verified** | Kalıcı olmayabilir (6 yıl kuralı) |
| Alınma tarihi | Sistem (`fetched_at`) | Sistem | Uygulama üretir |

**Üç tarih ayrımı (zorunlu):** `transaction_date` (alım-satım) ≤ `notified_date` (üyenin haberdar olduğu; kendi yaptıysa genelde aynı) ≤ `filed_date` (Clerk'e dosyalama; işlemden ≤45, bildirimden ≤30 gün) ≤ kamuya açılma (≤30 gün daha) ≤ `fetched_at`. Arayüz "işlem X tarihinde yapıldı, Y tarihinde bildirildi (Z gün gecikme)" göstermeli; bildirim tarihini işlem tarihi gibi sunmamalı.

**Biçim türleri:** (1) yapılandırılmış indeks (yalnızca House ZIP, içerik doğrulanmadı) → dosya düzeyi metaveri; (2) elektronik sistemden üretilmiş PDF → metin çıkarılabilir (işlem satırları); (3) kâğıt form taraması / el yazısı → OCR, düşük güven. İşlem satırlarının **yapılandırılmış (XML/JSON) bir resmî kaynağı bu turda bulunamadı**.

### 6) Taslak veri modeli (yalnızca belge; kod yazılmadı) — M5.1 bulgularıyla düzeltildi

**`CongressFiling`** (bir resmî belge = indeksteki bir `<Member>` kaydı)
- `id`, `chamber` (`house` | `senate`), `source_doc_id` (House: indeks `DocID`, metin olarak sakla — 4–8 haneli, baştaki rakam anlamlı), `filing_type_code` (ham indeks kodu: `P`, `C`, `X`, `W`, `D`, `A`, `H`, `T`), `filing_type` (normalize; yalnızca `P` → `ptr` doğrulandı, diğerleri `other_<kod>`)
- `member_prefix_raw` (`Hon.`, `Mr.`, `Dr.`… veya boş), `member_first_name`, `member_last_name`, `member_suffix` (indeks alanları; ad birleştirmesi yapılmaz, ham alanlar saklanır), `state_district` (`XX##`, ör. `MO04`; boş olabilir)
- `filer_status_raw` (PDF'teki "Status:" değeri, ör. `Member`; indekste yok — yalnızca elektronik PDF'ten)
- `filed_date` (indeks `FilingDate`, `M/D/YYYY` → ISO tarih; **boş olabilir**, null bırakılır), `filing_year` (indeks `Year`)
- `index_file` (ör. `2026FD.zip`), `index_last_modified` (ZIP `Last-Modified`)
- `document_url` (resmî; PTR için `…/ptr-pdfs/{Year}/{DocID}.pdf`), `document_format` (`electronic_pdf` | `scanned_pdf` | `unknown`) + `document_format_basis` (`text_layer` | `docid_prefix_hint`) — biçim **metin katmanı kontrolüyle** belirlenir, DocID öneki yalnızca ipucu
- `fetched_at` (UTC), `content_sha256`, `parse_status` (`parsed` | `partial` | `needs_manual_review` | `not_parsed`), `parse_notes`
- `filing_status_raw` (elektronik PDF satırlarındaki "Filing Status", ör. `New`) — ~~`is_amendment`, `amends_doc_id`~~: indekste PTR için değişiklik ilişkisi **yok**; bu alanlar kaldırıldı (değişiklik bilgisinin PDF'te nasıl göründüğü **not verified**)
- Benzersizlik: (`chamber`, `source_doc_id`)

**`CongressTrade`** (elektronik PTR'deki bir işlem satırı; taranmış PDF için **satır oluşturulmaz**)
- `id`, `filing_id` → `CongressFiling`, `row_index` (belge içi sıra)
- `owner_code_raw` (PDF "Owner" sütunu: `SP`/`DC`/`JT` veya boş) → `owner` (`self` yalnızca sütun boşsa varsayım olarak — `owner_inferred=true`; `spouse` | `dependent_child` | `joint` | `unknown`)
- `asset_name_raw` (birebir, ör. `Amazon.com, Inc. - Common Stock (AMZN) [ST]`), `ticker` (yalnızca varlık adında parantez içinde yazıyorsa), `ticker_source` (`document` | `derived` | `null`), `asset_type_code` (köşeli parantezdeki kod, ör. `ST`; kod listesi `https://fd.house.gov/reference/asset-type-codes.aspx` — **not verified**, açılmadı)
- `transaction_type_raw` (ör. `S (partial)`) → `transaction_type` (M5.3 uygulaması: `purchase` | `sale` | `partial_sale` | `exchange` | `other`); M5.3'te `P`, `S`, `S (partial)` gözlendi, `E` **not verified**
- `transaction_date`, `notified_date` (PDF `MM/DD/YYYY`; ayrı alanlar, **asla birbirinden türetilmez**)
- `amount_range_label` (birebir, ör. `$1,001 - $15,000`), `amount_min`, `amount_max` (null olabilir); tek "tutar" alanı yok, orta nokta hesaplanmaz
- `cap_gains_over_200_raw` (PDF "Cap. Gains > $200?" sütunu; bu örnekte boş — dolu değer biçimi **not verified**)
- `subholding_of_raw`, `location_raw`, `description_raw` (satır altındaki alt alanlar; açıklama birebir ama kısa tutulur), `extraction_confidence` (`high` yalnızca elektronik; OCR yok)
- Benzersizlik: (`filing_id`, `row_index`)

Türetilen gösterim alanı: `disclosure_lag_days = filed_date − transaction_date` (yalnızca iki tarih de varsa; "gecikme" olarak etiketlenir).

### 7) M5.1 — indeks yapısı (2026-11-27, HABA-25)

**Yöntem:** kurul onayıyla (HABA-24) toplam **4 GET** isteği, sıralı, aralarda ≥2 sn, genel UA `HaberTakipResearch/1.0 (personal research; docs only)` (kişisel bilgi veya `SEC_USER_AGENT` kullanılmadı). Arama formuna POST yok, OCR yok. Dosyalar repo dışında, görev çalışma alanında tutuldu (repoya eklenmedi); analiz betiği de repo dışında.

1. `GET https://disclosures-clerk.house.gov/public_disc/financial-pdfs/2026FD.zip` → 200, 66 822 bayt, `Last-Modified: Thu, 26 Nov 2026 14:00:32 GMT`, `ETag: "17bc3d80ae7ddd1:0"`, `Cache-Control: max-age=28150`. → `ETag`/`Last-Modified` var: koşullu istek (`If-None-Match`/`If-Modified-Since`) mümkün; 304 desteği **not verified** (denenmedi).
2–4. Üç PTR PDF (aşağıda).

**ZIP içeriği:** iki dosya, aynı veri iki biçimde:
- `2026FD.xml` (506 485 bayt, UTF-8 BOM'lu): kök `<FinancialDisclosure>`, her kayıt bir `<Member>` öğesi.
- `2026FD.txt` (96 028 bayt, UTF-8 BOM'lu, sekmeyle ayrılmış, CRLF, ilk satır başlık).
- İki dosya karşılaştırıldı: **1 880 kayıt, (DocID, FilingType) kümeleri birebir aynı.** Önerim: adaptör yalnızca XML'i okusun.

**Alanlar** (her kayıtta 9 alan, hepsi her kayıtta mevcut; anlamlar alan adından ve gözlemden çıkarım, resmî alan sözlüğü **bulunamadı / not verified**):

| Alan | Gözlem |
|---|---|
| `Prefix` | Boş (1 230), `Hon.` (486), `Mr.` (109), `Dr.` (31), `Ms.` (16), `Mrs.` (8) |
| `Last`, `First`, `Suffix` | Ad parçaları; `First` ikinci ad/baş harf içerebilir (ör. `William P.`) |
| `FilingType` | Tek harf belge türü kodu (aşağıda) |
| `StateDst` | `XX##` (ör. `MO04`); 38 kayıtta boş (hepsi `W`) |
| `Year` | Hepsi `2026` |
| `FilingDate` | `M/D/YYYY` (sıfır doldurmasız); aralık 1/1/2026–11/25/2026; 38 kayıtta boş (hepsi `W`). PTR örneğinde PDF'teki "Digitally Signed … 03/31/2026" ile indeks `3/31/2026` aynı |
| `DocID` | Hepsi rakam, tekrar yok, 4–8 hane |

**`FilingType` dağılımı (1 880):** `C` 893 · **`P` 483** · `X` 247 · `W` 106 · `D` 99 · `A` 48 · `H` 2 · `T` 2.
- **`P` = Periodic Transaction Report — doğrulandı**: üç `P` kaydının PDF'i `…/ptr-pdfs/` yolundan geldi; elektronik olanın onay metni "I CERTIFY that the statements I have made on the attached Periodic Transaction Report…" diyor (başlık harf kaybıyla `P T R` olarak çıkıyor).
- Diğer kodların anlamı **not verified** (resmî sözlük bulunamadı; tahmin yazılmadı). Adaptör yalnızca `P`'yi işlemeli, diğerlerini ham kodla saklayıp atlamalı.

**DocID öneki — biçim ipucu** (kod başına, ilk rakam / uzunluk):

| Tür | 8 haneli, önek | 7 haneli `9…`/`8…` | Diğer |
|---|---|---|---|
| `P` (483) | `2…` 425 | `9…` 51, `8…` 7 | — |
| `C` / `A` / `H` / `T` | `1…` | `9…` (C: 41, A: 1) | — |
| `X` (247) | `3…` 200 | `9…` 37, `8…` 10 | — |
| `D` (99) | `4…` 58 | `9…` 38, `8…` 3 | — |
| `W` (106) | — | `9…` 38 | 4 haneli `8…` 68 |

**Çıkarım (kısmen doğrulandı):** 8 haneli tür önekli DocID'ler (`2…` PTR) elektronik dosyalama sistemi, 7 haneli `9…`/`8…` DocID'ler kâğıt/taranmış belge gibi görünüyor. PTR için her gruptan örnek indirildi ve tutarlı çıktı (aşağıda); ancak 3 örnekle genelleme **kesin değildir** → uygulama biçimi her PDF'te **metin katmanı kontrolüyle** belirlemeli, önek yalnızca önceliklendirme ipucu. Bu orana göre 2026 PTR'lerinin ~%12'si (58/483) taranmış olabilir (**çıkarım**).

**PTR URL kalıbı — doğrulandı (3/3, HTTP 200, `application/pdf`):**
`https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{Year}/{DocID}.pdf`
Diğer türler için (`financial-pdfs/{Year}/{DocID}.pdf` olduğu sanılan) kalıp **not verified** (istenmedi).

**İndirilen PDF'ler:**

| DocID | İndeks | Boyut | Metin katmanı | Sonuç |
|---|---|---|---|---|
| `20034201` | P, MO04, 3/31/2026 | 81 513 B, PDF 1.4 | Var (~4 800 karakter, 3 sayfa) | **elektronik** |
| `9116249` | P, OK04, 7/21/2026 | 25 594 B, PDF 1.5 | **Yok** (0 karakter; görüntü nesnesi) | **taranmış** → yalnızca bağlantı + "elle kontrol gerekli" |
| `8221321` | P, TN03, 2/9/2026 | 45 954 B, PDF 1.5 | **Yok** (0 karakter; 2 görüntü nesnesi) | **taranmış** → yalnızca bağlantı + "elle kontrol gerekli" |

Taranmış PDF'lerden veri çıkarılmadı (kurul kararı: OCR yok).

**Elektronik PTR görünümü (`20034201`, `pdftotext -layout`):**
- Başlık: "Filing ID #20034201" (DocID ile aynı), `Name: Hon. …`, `Status: Member`, `State/District: MO04`.
- Tablo sütunları: `ID` · `Owner` · `Asset` · `Transaction Type` · `Date` (işlem) · `Notification Date` · `Amount` · `Cap. Gains > $200?`.
- Örnek satır: `Amazon.com, Inc. - Common Stock (AMZN) [ST]` · `S (partial)` · `03/16/2026` · `03/16/2026` · `$1,001 - $15,000`. → Ticker varlık adında parantez içinde, varlık türü köşeli parantezde (`[ST]`); tarih `MM/DD/YYYY`; tutar etiketi ilk dilim için **`$1,001 - $15,000`** (önceki "not verified" maddesi bu örnek için çözüldü).
- Bu belgede 9 işlem satırı; `ID` ve `Owner` sütunları tüm satırlarda **boş**, `Cap. Gains` sütunu boş. Boş `Owner`'ın "kendisi" anlamına geldiği **çıkarımdır**.
- Her satırın altında alt alanlar: "Filing Status: New", "Subholding Of: …", "Location: US", "Description: …" (serbest metin; bu örnekte işlem adet/fiyat dökümü). **Uyarı:** bu etiketler PDF'te gömülü yazı tipi nedeniyle harf kaybıyla çıkıyor (ör. `F  S : New`, `S  O : …`, `L : US`, `D : …`); etiket adları görsel düzenden **çıkarım** — ayrıştırıcı etiket metnine değil, satır düzenine dayanmalı ve sağlam testlerle doğrulanmalı.
- Sayfa sonları sütun başlığını tekrarlıyor (ayrıştırıcı tekrarı atlamalı). Sonda: varlık türü kod listesi bağlantısı (`https://fd.house.gov/reference/asset-type-codes.aspx`, **açılmadı**), onay metni ve "Digitally Signed: …, 03/31/2026".

**Adaptör için sonuçlar:** (1) indeks = XML, `FilingType == "P"`; (2) URL = `ptr-pdfs/{Year}/{DocID}.pdf`; (3) yeni DocID başına tek PDF indirme, metin katmanı yoksa `scanned_pdf` + `needs_manual_review`; (4) ZIP için `ETag`/`Last-Modified` ile koşullu istek; (5) §6 modeli bu bulgularla düzeltildi.

### 8) M5.2 — `house_fd_index` adaptörü (2026-11-27, HABA-27)

- Kod: `backend/app/ingestion/house_fd_index.py`; tablolar `congress_filings`, `congress_index_files`, `congress_trades` (şema, boş).
- İstek: `GET …/financial-pdfs/{Year}FD.zip`, çalıştırma başına 1 istek, genel UA `HaberTakip/1.0 (personal market research; index only)`, `If-None-Match`/`If-Modified-Since`; 304 → yazma yok. Zaman aşımı `HTTP_TIMEOUT_SECONDS`, en çok 2 yeniden deneme (5xx/ağ), istekler arası ≥2 sn.
- Aralık 1 440 dk / bayatlık 72 sa (`schedule.py`). Gerekçe: indeks günde bir güncelleniyor gibi (`Last-Modified` 14:00 GMT, `max-age` 28 150 sn); daha sık istek yeni veri getirmez.
- Bayrak: `HOUSE_FD_ENABLED=false` (varsayılan); `HOUSE_FD_YEAR` boşsa UTC yılı.
- Canlı (1 istek): HTTP 200, `ETag "17bc3d80ae7ddd1:0"` (M5.1 ile aynı), 483 PTR yazıldı. 304 desteği hâlâ **not verified** (ikinci istek atılmadı).
- **Sınırlamalar:** taranmış PTR PDF'leri elle kontrol gerektirir (OCR yok); bildirimler gecikmeli ve eksik olabilir, kişinin gerçek zamanlı portföyü değildir, yatırım sinyali değildir.

### 9) M5.3 — `house_fd_pdf` PTR PDF ayrıştırma (2026-11-27, HABA-29)

- Kod: `backend/app/ingestion/house_ptr_pdf.py`. İstek: `GET {document_url}` (yalnızca `https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/`), genel UA `HaberTakip/1.0 (personal market research; PTR PDF)`, `HTTP_TIMEOUT_SECONDS`, en çok 2 yeniden deneme (5xx/ağ), 429/401/403'te çalıştırma durur, istekler arası ≥2 sn, sıralı. Yanıt `%PDF-` ile başlamalı, ≤5 MB, ≤50 sayfa. PDF saklanmaz; `content_sha256` saklanır.
- Bayrak `HOUSE_FD_PDF_ENABLED=false` (indeks bayrağından ayrı), `HOUSE_FD_PDF_MAX_PER_RUN=10` (kod tavanı 25), CLI `--limit N`. Aralık 360 dk, bayatlık 72 sa. Seçim: en yeni `filed_date` önce; hiç işlenmemiş veya başka parser sürümüyle işlenmiş PTR'ler; taranmışlar tekrar indirilmez.
- **pypdf metin gözlemleri (5 canlı PDF):** `extraction_mode="layout"` bir belgede **hiç metin vermedi**, diğerlerinde 1. sayfa başlığını düşürdü → düz metin kullanılıyor. Düz metinde gömülü yazı tipli etiketler harf kaybıyla ve NUL baytlarıyla çıkıyor (`F\x00\x00 S\x00: New`); 1. sayfadaki "Filing ID #" rakamları kayboluyor, sonraki sayfaların altbilgisinde tam görünüyor. Taranmış örnekte metin 1 karakter.
- **Satır düzeni (düz metin):** `[SP|JT|DC ]varlık satır 1` / `varlık satır 2 … (SEMBOL) [XX]` / `TÜR AA/GG/YYYY AA/GG/YYYY TUTAR` (varlık tek satıra sığarsa aynı satırda başında) / tutar `-` ile bitiyorsa üst sınır ayrı satırda (`$50,000`) / alt alanlar `F S: New`, `S O: …` (Subholding Of), `L: …` (Location), `D: …` (Description). Tablo `$200?` başlığından sonra başlar, `* For the complete list` ile biter; sayfa başı başlık satırları atlanır.
- **Gözlenen ham değerler:** tür `P`, `S`, `S (partial)` (`E` görülmedi; kodda `exchange`, diğerleri `other`); sahip `SP`, `JT`, boş; tutar etiketleri `$1,001 - $15,000` … `$250,001 - $500,000` (5 dilim); varlık türü kodları `ST`, `GS`, `CS`; sembolde `$` olabilir (`USB$N`).
- **Kurallar:** `amount_min/max` yalnızca §13104(d)(1) (A)–(I) dilimlerinin form etiketiyle tam eşleşmede (`$1,001 - $15,000` … `$25,000,001 - $50,000,000`); "Over …" ve diğerleri boş. Tutar üst sınırı eksik, tarih/tutar biçimi tanınmayan, varlık bloğu >3 satır veya önceki satırın uzun (≥40 karakter) açıklaması taşmış olabilecek satırlar **kaydedilmez**; belge `needs_manual_review` + neden. Belgedeki `State/District` veya "Filing ID #" indeksle uyuşmazsa hiçbir satır yazılmaz.
- Canlı sonuç ve elle karşılaştırma: `docs/PROJECT_STATUS.md` M5.3.

### Açık sorular (kurul / CEO)
1. ~~House tek-ZIP incelemesi~~ → onaylandı ve yapıldı (HABA-24/25, §7).
2. ~~Senate~~ → kurul kararıyla ertelendi.
3. **Ürünleştirme:** §13107(c)(1)(B) "commercial purpose" riski için hukuki görüş ne zaman alınacak? (Kişisel sürüm için engel görmüyorum; hukuki görüş değildir.)
4. ~~Tarama PDF'ler~~ → kurul kararı: yalnızca bağlantı + "elle kontrol gerekli", OCR yok.

### Not verified listesi
- House (M5.1 sonrası): `P` dışındaki `FilingType` kodlarının anlamı; resmî alan sözlüğü; `P` dışı türlerin PDF URL kalıbı; DocID önekinin biçimi her durumda belirlediği (3 örnek); varlık türü kod listesi; `ID`, `Cap. Gains` dolu değer biçimleri (`Owner`: `SP`/`JT`/boş M5.3'te görüldü, `DC` görülmedi); `E` (exchange) ham değeri ve "Over …" tutar etiketleri; çok satırlı açıklamanın düz metindeki görünümü; değişiklik (amendment) PTR'lerinin görünümü; ZIP güncelleme sıklığı ve 304 desteği; resmî hız limiti/otomasyon şartı (yayımlanmamış/bulunamadı).
- Senate: şart kabul ekranı metni; `robots.txt`; hız limiti; otomasyon izni; belge biçimleri; tüm alanların yeri.
- Yasal: geç dosyalama yaptırımları ve bunların veriye etkisi (araştırılmadı); §13107(c) maddesinin kişisel kullanım için yorumu (hukuki görüş gerekir).

## M6.0 — Senate eFD yeniden değerlendirme (2026-11-28, HABA-36/37)

**Yöntem:** yalnızca herkese açık bilgi/şart sayfaları; şart ekranı **geçilmedi**, onay kutusu/form/POST yok, hesap yok, toplu indirme yok, 403 tarayıcı taklidiyle **aşılmaya çalışılmadı**. Genel UA `HaberTakipResearch/1.0 (personal research; docs only)`. Hukuki görüş değildir. Tüm kontroller **2026-11-28**.

**İstekler:**
- Senate sunucuları — **5 istek, 5×403**: `curl` ile sıralı, aralarda ≥3 sn: `https://efdsearch.senate.gov/robots.txt`, `https://efdsearch.senate.gov/search/home/`, `https://www.senate.gov/legislative/disclosure.htm`, `https://www.ethics.senate.gov/public/index.cfm/financialdisclosure`; web okuma aracıyla 1: `https://www.ethics.senate.gov/public/_cache/files/df29d914-0b9c-4431-b09e-bdea62dc7e56/2020-periodic-transaction-report-instructions.pdf`.
- Arşiv kopyaları (Senate sunucusu değil): `web.archive.org` 4 deneme (okuma aracı bu alan adını reddetti); `webharvest.gov` (NARA Kongre web arşivi) ve `webarchive.library.unt.edu` ~13 deneme → 2 başarılı (aşağıda), diğerleri 404/429/503/boş. Okuma aracının istekler arası süresi **ölçülmedi**; webharvest.gov bir noktada 429 verdi, tekrar denenmedi.
- 3 web araması (yalnızca yön bulmak için; sonuçlar ikincil).

### 1) Erişim yolu ve 403'ün nedeni

- Bu tur da tüm Senate alan adları (`efdsearch.`, `www.`, `ethics.`) — **`robots.txt` ve statik bilgi sayfaları dahil** — `Server: AkamaiGHost` ile **403** döndü. Yanıt gövdesindeki yol `http://efdsearch.senate.gov/$(SERVE_403)/robots.txt` biçiminde: istek kaynağa (origin) ulaşmadan **CDN kenar kuralıyla** reddediliyor.
- **Çıkarım:** engel `robots.txt` ve oturumsuz statik sayfalarda da olduğundan neden eFD'ye özgü oturum/CSRF/onay çerezi **olamaz**; kural geneldir (istemci IP'si/ağı, coğrafya, User-Agent veya istemci parmak izi). Hangisi olduğu **not verified** (ayırt etmek tarayıcı taklidi ya da başka ağ gerektirir → yapılmadı).
- **Akış (resmî arşiv kopyasından):** `https://webharvest.gov/congress118th/2024/https://efdsearch.senate.gov/search/home/` (arşiv tarihi 2024-11-06 19:50:12): giriş sayfası bir onay kapısıdır — "You must agree to the following to be able to search reports." Arama, onaydan sonra açılır. Arama alanları ve sonuç sayfası yapısı **not verified**.
- **Belge biçimi:** ikincil bir kaynağa göre (firecrawl.dev araç açıklaması, resmî değil) elektronik PTR'ler `/search/view/ptr/{UUID}/` altında **HTML sayfası**, kâğıt bildirimler `/search/view/paper/{id}/` altında `efd-media-public.senate.gov` üzerinde **sayfa görüntüleri** olarak sunuluyor. Web aramasında `https://efdsearch.senate.gov/search/view/ptr/3e10f881-18e4-4359-8f26-3f9620a103fd` biçimli bir URL göründü (UUID kimlik kalıbıyla tutarlı). Arşiv kopyası bulunamadı → **not verified**. House'tan farkı: House'ta elektronik belge **PDF**, Senate'te (ikincil bilgiye göre) **HTML**.

### 2) Kurallar ve şartlar

- **Şart ekranı (aynı arşiv kopyası, birebir kısa alıntılar):**
  > "Title 1 of the Ethics in Government Act of 1978, as amended, 5 U.S.C. app. § 105(c), states that:"
  > "for any commercial purpose, other than by news and communications media for dissemination to the general public;" … "for determining or establishing the credit rating of any individual; or" … "may assess against such person a penalty in any amount not to exceed $10,000."
  > Onay kutusu: "I understand the prohibitions on obtaining and use of financial disclosure reports."
  > "Senator reports are available for six years from the date a Senator ceases to be a Member of Congress."
  - Atıf yapılan hüküm bugün **5 U.S.C. §13107(c)**'dir (M5.0 §3'teki resmî metinle aynı yasaklar: (A) unlawful, (B) commercial, (C) credit rating, (D) solicitation). Okuma aracının çıkardığı metinde (A) ve (D) maddeleri ayrı görünmedi; sayfada olup olmadığı **not verified** (aynı yasa metni olduğu için büyük olasılıkla var — çıkarım).
  - Çıkarılan metinde **otomatik erişim, kazıma, hız limiti veya bot yasağı ifadesi bulunamadı**. Bu, izin anlamına gelmez; sayfanın tamamının okunduğu da **not verified**. Ayrıca kopya 2024 tarihli; **bugünkü metin not verified**.
- **`robots.txt`:** canlı 403; arşivlerde 404/503 → **not verified**.
- **Site kullanım şartı / gizlilik sayfası:** bulunamadı (erişilemedi) → **not verified**.
- **Senate kuralları:** Senate Ethics Committee'ye göre dosyalama yükümlülüğü Ethics in Government Act, Senate Rule 34 ve 41'den gelir (web arama özeti; `ethics.senate.gov` 403 olduğu için **birincil metin okunamadı, not verified**). Senate Rule XXXIV'ün kamu erişimine dair ek bir otomasyon kuralı içerip içermediği **not verified**.
- **Yasa:** M5.0 §3 geçerli (STOCK Act §8 — P.L. 113-7 sonrası makine okunur toplu indirme yükümlülüğü yok; §13107(b)(1) 30 gün içinde kamuya açma; §13105(l) PTR ≤45 gün; §13104(d)(1) yalnızca tutar aralığı).
- **Çelişki/eksik:** Şart metni otomasyonu yasaklamıyor görünüyor; ancak kenar katman otomatik istemcileri (bizim genel UA'mızla, `robots.txt` dahil) **fiilen reddediyor**. Bu, sitenin otomatik erişimi istemediğinin **işareti** olarak ele alınmalı (kesin şart değil).

### 3) Resmî alternatifler

- **Toplu indirme / veri dosyası / RSS / API:** bulunamadı. `https://webharvest.gov/congress117th/20220920201221/https://www.senate.gov/legislative/Public_Disclosure/DataSummaries.htm` (arşiv 2022-09-19; içerik "as of September 30, 2018") indirme/veri dosyası/RSS/API **içermiyor**; yalnızca: "The Office of Public Records receives, processes, and maintains records, reports, and other documents filed with the Secretary of the Senate." ve iletişim: Office of Public Records, 232 Hart Senate Office Building, Washington, D.C. 20510-7116, (202) 224-0322 (2018 tarihli bilgi; güncelliği **not verified**).
- Bir web arama özeti, Office of Public Records sayfasında "Download the Database" seçeneği ve eski bir sayfada "compressed XML" indirme bahsediyor. Bunun **lobicilik (LDA) bildirimlerine** mi mali bildirimlere mi ait olduğu ve hâlâ çalışıp çalışmadığı **not verified** (ilgili arşiv sayfası boş döndü). Mali bildirimler için bir toplu dosya **doğrulanmadı**.
- **Üçüncü taraf toplayıcılar** (Senate Stock Watcher, Capitol Trades, Quiver, FMP, Finnhub vb.): **birincil kaynak değil**; şartları bu turda da incelenmedi. Aynı resmî belgeden türedikleri için bağımsız teyit sayılmaz.

### 4) Alan eşleştirmesi (CLAUDE.md §6) — Senate tarafı doğrulanamadı

Senate PTR sayfası hiçbir yoldan okunamadı. Aşağıdaki tablo, kurulun bir PTR'yi elle açtığında **kontrol etmesi gerekenleri** gösterir; Senate sütununda iddia yoktur.

| §6 alanı | House (M5.1–M5.3, doğrulandı) | Senate eFD | Kontrol edilecek |
|---|---|---|---|
| Üye adı | İndeks `First`/`Last` + PDF `Name:` | not verified | Sayfa başlığında mı, arama sonucunda mı |
| Meclis | Kaynaktan `house` | Kaynaktan `senate` | — |
| Varlık | `asset_name_raw` (ad + `(SEMBOL)` + `[XX]`) | not verified | Varlık adı ayrı sütun mu |
| Sembol | Varlık adının içinde, isteğe bağlı | not verified | **Ayrı bir sembol sütunu** var mı; boş değer nasıl gösteriliyor |
| İşlem türü | `P`, `S`, `S (partial)`, (`E`) | not verified | Ham etiket listesi (birebir) |
| İşlem tarihi | Satır `Date` | not verified | Biçim |
| Bildirim (notification) tarihi | Satır `Notification Date` | not verified | **Senate sayfasında bu alan var mı** — yoksa `notified_date` boş kalır, işlem tarihinden **türetilmez** |
| Dosyalama tarihi | İndeks `FilingDate` | not verified | Sayfada mı, yalnız arama sonucunda mı ("date received") |
| Tutar aralığı | Etiket birebir (`$1,001 - $15,000`) | not verified | Etiket metinleri §13104(d)(1) dilimleriyle aynı mı |
| Sahip | `SP`/`JT`/`DC`/boş | not verified | Kod mu metin mi (ör. "Spouse") |
| Resmî belge bağlantısı | `ptr-pdfs/{Year}/{DocID}.pdf` | `/search/view/ptr/{UUID}/` (ikincil, not verified) | Bağlantı **onay oturumu olmadan açılıyor mu** — açılmıyorsa kullanıcıya verilen bağlantı da çalışmaz |
| Alınma tarihi | `fetched_at` | `fetched_at` | — |

**Mevcut modele oturma (yalnızca belge, kod yok):**
- `CongressFiling`: `chamber="senate"`, `source_doc_id` = UUID (metin; mevcut tip uygun), benzersizlik (`chamber`, `source_doc_id`) korunur. `filing_type_code` House'a özgü tek harf; Senate için ham rapor türü etiketi saklanmalı (değer listesi **not verified**). `state_district` yerine Senate'te yalnızca eyalet olur (biçim **not verified**). `index_file`/`index_last_modified` Senate'te karşılıksız (indeks dosyası yok) → boş.
- `document_format`: mevcut değerler `electronic_pdf`/`scanned_pdf`/`unknown`; Senate için `electronic_html` ve `scanned_images` gibi yeni değerler gerekir (kurul/mimar kararı). Taranmış kâğıt PTR'ler House kuralıyla aynı: **OCR yok**, yalnızca bağlantı + `needs_manual_review`.
- `CongressTrade`: alanlar büyük olasılıkla örtüşür; fark olası ayrı sembol sütunu (`ticker_source="document"` yine geçerli) ve `notified_date` yokluğu (null). `amount_min/max` yalnızca etiket birebir dilimle eşleşirse.
- `content_sha256`: HTML sayfası dinamik öğeler (oturum belirteci vb.) içerebilir; özet yalnızca tablo içeriğinden alınmalı (çıkarım).

### 5) Karar önerisi

| Yol | Karar | Gerekçe |
|---|---|---|
| **Otomatik toplama** (adaptör, zamanlanmış çalışma) | ❌ **not approved** | Kenar katman otomatik istemcileri `robots.txt` dahil reddediyor; aşmak tarayıcı taklidi/bot korumasını aşma olur (CLAUDE.md §7 ve görev kuralları). Ayrıca her oturumda şart onayı gerekiyor; bir programın kurul adına onay vermesi bu projenin kurallarına aykırı. `robots.txt` ve güncel şart metni **not verified**. |
| **Yarı manuel** (kurul tarayıcıda şartı **kendisi** kabul eder, PTR sayfasını kaydeder; uygulama yalnızca yerel dosyayı ağsız okur) | ⚖️ **needs board decision** (uygulanırsa: approved with conditions) | Hukuken: şart metni (2024 kopyası) yalnızca §13107(c) kullanım yasaklarını içeriyor; kişisel, ticari olmayan takip bu yasaklara girmiyor gibi görünüyor (yorum, hukuki görüş değil). Onay kişisel bir eylemdir; kurul yapmalı. Pratik: her yeni PTR için elle iş; tam kapsam beklenmemeli; kaydedilen dosyanın resmî belgeyle aynı olduğu yalnızca kurulun beyanına dayanır → kayıtlar "manuel içe aktarıldı" işaretlenmeli. |
| **Resmî yazılı soru** (Secretary of the Senate / Office of Public Records: otomatik erişim izni, toplu veri, hız limiti) | ⚖️ **needs board decision** | Kalıcı ve temiz yol; iletişimi kurul yapmalı (kişisel bilgi gerekir). Yanıt süresi bilinmiyor. |
| **Üçüncü taraf toplayıcı** | ❌ şimdilik değerlendirilmedi | Birincil kaynak değil; şart/lisans incelemesi ayrı görev gerektirir. |

**Önerim:** Otomasyon için M5.0 kararı **değişmiyor (not approved)**. Senate verisi kurul için gerçekten gerekliyse önce (1) kurul tarayıcıda bir PTR açıp §4'teki kontrol listesini ve güncel şart metnini paylaşsın; bu olmadan yarı manuel içe aktarıcı da tasarlanamaz. Gerekli değilse modülü ertelemek ve isteğe bağlı olarak (2) Office of Public Records'a yazılı soru göndermek.

**Koşullar (yarı manuel yol seçilirse):** kurul şartı kendisi kabul eder; uygulama Senate sunucusuna **hiç istek atmaz**; yalnızca kurulun kaydettiği HTML dosyaları okunur; kayıtlar `source="manual_import"` benzeri bir işaret taşır; resmî bağlantı oturumsuz açılmıyorsa arayüz bunu belirtir; taranmış PTR → OCR yok; arayüzde §13107(c) ve "gecikmeli / portföyün tamamı değil / yatırım sinyali değil" notları; ürünleştirme öncesi hukuki inceleme (M5.0 açık soru 3).

### M6.0 ek bulgular — kurul doğrulaması (2026-11-28)
- **Kurulun kendi tarayıcısı:** `https://www.senate.gov` açılıyor; `https://efdsearch.senate.gov/search/` **"Access Denied"** (Akamai, Reference #18.d1403617.1795891949.83f164a0). Yani engel yalnız ajanlara özgü değil ve tüm senate.gov'u değil, **yalnız eFD uygulamasını** kapsıyor.
- **DNS (2026-11-28, `Resolve-DnsName`):** iki alan adı ayrı Akamai yapılandırmalarına gidiyor — `www.senate.gov` → `conus1.senate.gov.edgekey.net` → `e10004585.dsca.akamaiedge.net`; `efdsearch.senate.gov` → `conusw.senate.gov.edgekey.net` → `e10004881.dsca.akamaiedge.net`. Ayrı yapılandırma, ayrı erişim kurallarıyla tutarlı. **Çıkarım (not verified):** "CONUS" (Continental United States) adlandırması, eFD'nin ABD dışı trafiği engelleyen bir kuralı olabileceğini düşündürür; Akamai kuralları dışarıdan görülemez. Daha fazla HTTP yoklaması yapılmadı (erişim kısıtını test etmek olurdu).
- **Şart metni kurul tarafından görsel olarak doğrulandı** (webharvest.gov arşivi, 2024-11-06 kopyası, ekran görüntüsü): "Title 1 of the Ethics in Government Act of 1978, as amended, 5 U.S.C. app. § 105(c)" atfı; (1) yasaklar: unlawful purpose / commercial purpose (haber medyası hariç) / credit rating / solicitation of money — **dört madde de sayfada var** (yukarıdaki "(A) ve (D) ayrı görünmedi" belirsizliği çözüldü); (2) Attorney General'ın hukuk davası, ≤10 000 $ ceza; onay kutusu "I understand the prohibitions on obtaining and use of financial disclosure reports." Sayfada Office of Public Records: 144 Hart Senate Office Building, Washington, D.C. 20510-7116, (202) 224-0322 (2024 kopyası; güncelliği not verified). Arşiv kopyası salt okunurdur; form/onay/arama çalışmaz — belge erişimi için kullanılamaz.
- **Kurul kararı:** (b) yarı manuel yol denendi, eFD kurulun tarayıcısında da engelli olduğundan **beklemede**. Kurul Office of Public Records'a erişim ve belge kopyası talebiyle e-posta gönderdi (2026-11-28); yanıt bekleniyor. VPN/ağ değiştirme gibi erişim kısıtını aşan yollar **kullanılmayacak**. Senate entegrasyonu yanıta kadar ertelendi.

- **Yeniden kontrol (2026-12-08, kurul: "tamam devam et"):** tek istek, genel UA: `https://efdsearch.senate.gov/robots.txt` → **403** (`Server: AkamaiGHost`). Durum değişmedi; başka yoklama yapılmadı, erişim kısıtı aşılmadı. Senate, Office of Public Records yanıtına kadar ertelenmiş durumda.

### Not verified (M6.0)
Güncel (2026) şart metni (2024 metni kurulca doğrulandı); `robots.txt`; 403'ün kesin nedeni (IP/coğrafya/UA/parmak izi); arama alanları ve sonuç yapısı; PTR HTML sütunları ve tüm §6 alanlarının yeri; PTR bağlantısının oturumsuz açılıp açılmadığı; kâğıt PTR oranı; mali bildirimler için toplu indirme/API/RSS varlığı; Senate Rule XXXIV ve 41'in birincil metni; Office of Public Records iletişim bilgisinin güncelliği.

## M9.0 — Bağımsız editoryal haber kaynağı araştırması, ücretli dahil (2026-12-01, HABA-65)

**Yöntem:** yalnızca herkese açık fiyat, doküman ve şart sayfaları okundu (okuma tarihi hepsi **2026-12-01**). Hesap açılmadı, form gönderilmedi, şart kabul edilmedi, anahtar/deneme alınmadı, **hiçbir haber API'sine çağrı yapılmadı**. 403 veya bot engeli aşılmadı; okunamayan sayfa "okunamadı" yazıldı. Alıntılar ≤ 15 kelime. Hukuki görüş değildir. **Sapma:** NewsAPI.ai sayfalarından ikisi 2 sn beklemeden paralel istendi; Massive dokümanı bir kez fazladan okundu. Üçüncü taraf kaynaktan (arama sonucu) gelen bilgi **not verified** olarak işaretlendi.

### Özet tablo

| Aday | Bağımsızlık (köken) | Otomatik erişim | AI ile işleme | Maliyet (aylık) | Auth | Karar |
|---|---|---|---|---|---|---|
| **Alpaca Market Data – News** | Çoklu akış; örnek `source`: `benzinga`, `fiscal.ai` (Benzinga genel kural olarak **yazmıyor**); `author` alanı var | API amaçlı; şartlar PDF → **okunamadı** | **not verified** | Basic **$0**, Algo Trader Plus $99; haber "Included" | **Başlık** (`APCA-API-KEY-ID` / `APCA-API-SECRET-KEY`) | 🟡 **needs board decision** (kurul 2 PDF'i okumalı) |
| **Benzinga API (doğrudan)** | **not verified** (ana site 403) | **okunamadı** | **okunamadı** | Fiyat yok; lisans e-postası → satış görüşmesi | **URL** `token` parametresi | ❌ **not approved (şimdilik)** |
| **Tiingo News API** | Toplayıcı ("financial news sites, but also financial blogs"); `source` = alan adı | API amaçlı; site kazıma yasak | Sorgu tabanlı AI yalnız "Approved Inference Provider" ile | Free $0 · **Power $30** · Commercial $50 | Başlık `Authorization: Token` **veya** URL | 🟡 **approved with conditions** (kişisel/dahili) |
| **Massive (eski Polygon.io)** | Toplayıcı ("consolidates relevant financial news"); `publisher.name` + `article_url` | Belgelenen yollar dışında otomatik çıkarım yasak | Model **eğitimi** yasak; sorgu/çıkarım maddesi **not verified** | "Included in all Stocks plans"; Advanced **$199**; Starter $29 / Developer $79 **not verified** (3. taraf) | **not verified** | 🟡 **approved with conditions** — ama "Updated hourly" |
| **Financial Modeling Prep** | **okunamadı** | **okunamadı** | **okunamadı** | **okunamadı** | **okunamadı** | ❌ **not approved** (tüm sayfalar 403) |
| **EODHD Financial News** | Toplayıcı ("aggregates financial news from major sources"); **yayıncı adı alanı yok** | Madde yok | Madde yok | Free 20 çağrı/gün; ücretli $19,99–99,99 | **URL** `api_token` | ❌ **not approved** — yayıncı alanı yok, anahtar URL'de |
| **NewsAPI.ai** — güncelleme | Toplayıcı; **kopya tespiti** (`isDuplicateFilter`) ve **olay kümeleme** (`eventUri`) | API amaçlı | **İzinli**, harici AI dahil (eğitimde tutmamak kaydıyla) | **5K $90** · 10K $150 · … | JSON gövde **veya** URL `apiKey` | 🟡 **needs board decision** (bütçe üstü) |
| **AP Media API** — güncelleme | Ajans kökeni (`wire`) | M4-1c bulgusu | — | Satış görüşmesi | — | Değişiklik doğrulanmadı: sayfalar bu turda **okunamadı** |
| **Reuters API/Connect** — güncelleme | Ajans kökeni (`wire`) | M4-1c bulgusu | — | Satış görüşmesi | — | Değişiklik doğrulanmadı: sayfalar bu turda **okunamadı** |
| **NYT Developer API** — güncelleme | Tek yayıncı (`news`) | **okunamadı** (3. tur) | **okunamadı** | **okunamadı** | **okunamadı** | ❌ değişiklik yok |
| **Dow Jones / Factiva** | Özgün (WSJ, DJ Newswires) + lisanslı içerik — **not verified** | **okunamadı** | **okunamadı** | **okunamadı** | — | ❌ **not approved (şimdilik)** |
| **MT Newswires** (yeni aday) | "original and unbiased reporting" — **özgün muhabirlik iddiası** | not verified | not verified | Fiyat yok; "Individual Subscriptions" bağlantısı var (açılmadı) | not verified | 🟡 **needs board decision** (ürünleştirme aşaması) |

**Genel sonuç:** Ayda 0–50 USD bandında **özgün muhabirlik yapan bağımsız bir kaynak doğrulanamadı.** Bu banttaki adaylar (Alpaca, Tiingo, Massive, EODHD) **toplayıcıdır** ya da şartları okunamadı. Özgün muhabirlik yalnızca satış görüşmesi isteyen kaynaklarda var (AP, Reuters, Dow Jones, MT Newswires; Benzinga doğrulanamadı). Ücretli bir toplayıcı alınsa bile kayıtlar `news_aggregated` kalmalı ve **bağımsız teyit sayılmamalı** ("Kaynak aileleri" kuralı sürer). Toplayıcının yararı: ek yayıncı çeşitliliği, `publisher`/`author` alanları ve (NewsAPI.ai'de) kopya/olay kümeleme sinyalleri.

### Ayrıntılar ve kanıtlar (okuma tarihi: 2026-12-01)

**Alpaca Market Data – News**
- <https://docs.alpaca.markets/docs/historical-news-data>: "the source field shows which feed each one came from"; `url` "to the original story".
- <https://docs.alpaca.markets/us/reference/news-3>: alanlar `id, headline, author` ("may be empty"), `created_at`/`updated_at` (RFC-3339; örnekler `Z` ile biter, UTC açıkça **yazmıyor**), `summary`, `content` ("might contain HTML, may be empty"), `url` (null olabilir), `symbols`, `source`, `images`. Sayfa başına en çok 50. Gerçek zamanlı yetki yoksa bitiş "15 minutes before the current time". Auth: başlıklar `APCA-API-KEY-ID` ve `APCA-API-SECRET-KEY`. Haber için ayrı limit ve geçmiş başlangıcı **not stated**.
- <https://docs.alpaca.markets/us/docs/streaming-real-time-news>: WebSocket ile "in real time".
- <https://docs.alpaca.markets/docs/about-market-data-api>: Basic "Free", geçmiş API "200 / min"; Algo Trader Plus "$99 / month". <https://alpaca.markets/data>: News "Included".
- **Şartlar okunamadı:** <https://files.alpaca.markets/disclosures/library/Alpaca+-+Market+Data+-+Master+Services+Agreement.pdf> ve <https://files.alpaca.markets/disclosures/library/TermsAndConditions.pdf> ikili PDF olarak indi, metin çıkarılamadı → otomatik erişim, kişisel kullanım, saklama, yeniden dağıtım, AI ve Benzinga lisans aktarımı **not verified**. Hesabın aracı kurum hesabı gerektirip gerektirmediği **not verified**.
- **Kapsam:** ABD dışı / Çin şirketleri / enerji için haber kapsamı **not stated**.

**Benzinga API (doğrudan)**
- <https://www.benzinga.com/apis/>: **HTTP 403 (okunamadı)**; aynı alandaki fiyat ve şart sayfaları bu yüzden istenmedi.
- <https://docs.benzinga.com>: "Authentication is via API Key set as a URL query parameter" → projenin "anahtar URL'ye girmez" ilkesiyle çelişir. Lisans için `licensing@benzinga.com`; fiyat yok. `/llms.txt`: "Press Releases" ayrı bölüm. Haber alanları sayfası 404 → alanlar ve özgün muhabirlik **not verified**.

**Tiingo News API**
- <https://www.tiingo.com/documentation/news>: kaynaklar "financial news sites, but also financial blogs"; alanlar `publishedDate` ("published in UTC"; tarih yoksa tarama zamanına düşer), `crawlDate` (UTC), `source` ("The domain the news source is from"), `url`, `title`, `description`, `tickers`, `tags`. Yayıncı adı yok, yalnız alan adı.
- <https://www.tiingo.com/products/news-api>: Free $0 / Power $30 / Commercial $50; lisans "Internal Use Only"; haber geçmişi Free "N/A", Power "3 Months"; Power 10.000 istek/saat, 100.000/gün. **Belirsizlik:** <https://www.tiingo.com/about/pricing> Free planda haber olup olmadığını net göstermiyor. Haber gecikmesi **not stated**.
- <https://www.tiingo.com/documentation/general/connecting>: "Pass the token in your request headers." (`Authorization: Token …`) ya da URL `?token=` → başlık yolu kullanılabilir.
- <https://www.tiingo.com/tos> (metnin ilk ~%40'ı birebir, kalanı özetten okundu): lisans "personal or internal business purposes"; §1.4(e) web sitesinden otomatik kazıma yasak (API ayrı); §1.4(a) yeniden dağıtım yasak; §1.6(a) Starter/deneme planında kalıcı saklama yasak, §1.6(b) ücretli plan bitince silme; **§1.7 AI:** sorgu tabanlı AI yalnız "Approved Inference Provider" (sıfır saklama / eğitime kullanmama) ile; üretken model eğitimi Enterprise lisansı ister. Hangi sağlayıcıların "Approved" sayıldığı **not verified**.

**Massive (eski Polygon.io)**
- <https://massive.com/docs/rest/stocks/news>: "consolidates relevant financial news in one place"; alanlar `published_utc`, `publisher{name, homepage_url, …}`, `article_url`, `author`, `tickers`, `description`, `insights` (duygu), `title`, `keywords`. Kayıtlar 22 Haziran 2016'dan. Auth yöntemi bu sayfada **not stated**.
- <https://massive.com/pricing>: News "Included in all Stocks plans", "Updated hourly"; Basic 2 yıl geçmiş, diğerleri "All history"; Advanced "$199/month", "Individual use only"; Benzinga ortak veri seti "$99/month per dataset". Starter/Developer fiyatları sayfada yüklenmedi; aramadaki $29/$79 **not verified**.
- <https://massive.com/legal/individuals-terms-of-service> §2: "personal, non-commercial, and non-business purposes". <https://massive.com/legal/market-data-terms-of-service> §5(c) "Share, redistribute, publish, sell, sublicense or rebrand" yasak; §5(g) AI/ML modeli "train, fine-tune or distill" yasak; §8 lisans bitince 30 gün içinde silme. Harici AI ile sorgu/çıkarım için açık madde **not verified**.

**Financial Modeling Prep** — <https://site.financialmodelingprep.com/pricing-plans>, `/developer/docs/stable/stock-news`, `/terms-of-service`: üçü de **HTTP 403 (okunamadı)**.

**EODHD**
- <https://eodhd.com/financial-apis/stock-market-financial-news-api>: "aggregates financial news from major sources"; alanlar `date` (ISO 8601, örnek `+00:00`), `title`, `content` ("Full article body"), `link` ("Direct URL to the original article"), `symbols`, `tags`, `sentiment`. **Yayıncı adı alanı yok.** Auth `api_token` URL'de. İstek başına 5 çağrı + sembol başına 5.
- <https://eodhd.com/pricing>: Free 20 çağrı/gün; ücretli $19,99 / $29,99 / $59,99 / $99,99, 100.000 çağrı/gün, haber hepsinde "Included". Ücretli plan haber gecikmesi **not stated**.
- <https://eodhd.com/financial-apis/terms-conditions>: kişisel kullanıcı "store, manipulate, and analyze the data for private, non-commercial purposes"; yeniden dağıtım/gösterim yasak. AI maddesi **yok**.

**NewsAPI.ai (Event Registry)** — M4-1c'ye ek
- <https://newsapi.ai/plans>: 5K **$90**, 10K $150, 20K $220, 50K $400 …; ücretli planlarda "Historical data since 2014"; "articles available in real time". Ek token $0,015.
- <https://newsapi.ai/terms> (*Last updated: October 7, 2026* — M4-1c ile aynı sürüm): ücretli planda "use Event Registry data for commercial purposes"; harici AI dahil işleme serbest (sağlayıcı eğitimde tutmamalı); "These Terms set no retention period"; yeniden dağıtım yasak.
- <https://newsapi.ai/documentation?tab=searchArticles>: `isDuplicateFilter` (`skipDuplicates`…), `includeArticleEventUri`, `source{uri,title}`. Ajans kopyasını özel olarak işaretleyen alan **not stated**; zaman alanının UTC olduğu açıkça **not stated** (örnek `Z`). Auth: "Send them in the JSON body" (URL'ye girmez). Çince kaynak kapsamı **not verified**.

**AP, Reuters, NYT, Dow Jones/Factiva** — `developer.ap.org`, `www.ap.org`, `www.reutersagency.com`, `www.reuters.com`, `developer.nytimes.com`, `www.dowjones.com`, `developer.dowjones.com`: okuma aracı alan adına erişemedi (**okunamadı**). AP/Reuters için M4-1c bulguları (lisans, satış formu, robots yasağı) geçerli kabul edildi; **değişiklik doğrulanmadı**.

**MT Newswires** (yeni)
- <https://www.mtnewswires.com/>: "25 years of original and unbiased reporting", "28,000 + original stories published each month"; akışlar arasında "Asia Pacific" ve "Global Energy".
- <https://www.mtnewswires.com/our-distributors>: "available from MT Newswires directly or through any one of our distribution partners". API, fiyat, şartlar, AI kullanımı **not verified**.

### Bağımsızlık değerlendirmesi (doğrulama politikası)
- **Alpaca/Benzinga:** `source` akışı ayırır, `author` var. Benzinga'nın özgün muhabirlik yaptığı **doğrulanmadı** → şimdilik `news_aggregated`. Doğrulanırsa `source=benzinga` + yazar adı olan kayıtların tek yayıncı (`news`) sayılması ayrı bir kurul kararıdır.
- **Tiingo / EODHD:** yayıncı adı yok (alan adı ya da hiç) → ajans kopyası ayırt **edilemez**.
- **Massive:** `publisher.name` + `article_url` var; ajans kökeni alanı yok → kopyalar yine **tek köken**.
- **NewsAPI.ai:** kopya tespiti ve olay kümeleme, aynı ajans haberinin kopyalarını **gruplamaya yardım eder**; bunlar bağımsız teyit **olmaz**.
- **Kural değişmez:** hiçbir toplayıcı kaydı `corroborated` hesabına ayrı köken olarak girmez.

### Öneri (en fazla 2, sırayla)

**1. Tiingo Power — $30/ay (bütçe içinde) — approved with conditions.** Bu turda şartları en açık okunan aday: kişisel/dahili kullanım, başlıkta anahtar, UTC yayın zamanı, AI için yazılı kural (§1.7). **Sınırlar:** toplayıcı (bağımsız teyit **değil**), yalnız alan adı, 3 ay geçmiş, kaynak listesi yok; harici AI'ye gönderim ancak sağlayıcı "Approved Inference Provider" ise → doğrulanana kadar `external_ai="unverified"` kalmalı. Kurulun adımları:
1. <https://www.tiingo.com/tos> (özellikle §1.6, §1.7) ve <https://www.tiingo.com/products/news-api> sayfalarını tarayıcıda okuyup karar vermek.
2. Hesabı **kurulun kendisi** açar, Power planına geçer ve şartları kabul eder.
3. Token'ı yalnızca `backend/.env` dosyasına koyar (ör. `TIINGO_API_KEY`); yoruma/sohbete yazmaz.
4. CEO'ya bildirir → mühendislik adaptörü `Authorization: Token` başlığıyla, `description` saklamadan yazar.

**2. Alpaca Basic — $0 (haber dahil) — needs board decision.** En ucuz; `author` ve `source` alanları, başlıkta anahtar, gerçek zamanlı akış seçeneği. **Ancak şartlar okunamadı.** Kurulun adımları:
1. İki PDF'i (yukarıdaki bağlantılar) okuyup şu soruları yanıtlamak: haber verisini saklama, kişisel kullanım, harici AI'ye gönderme, Benzinga içeriği için ek koşul.
2. Uygunsa hesabı kurul açar (aracı kurum hesabı gerekip gerekmediği **not verified**; yalnız veri/paper hesabı yeterliyse o tercih edilmeli).
3. Anahtar ve gizli anahtarı yalnızca `backend/.env` dosyasına koyar.
4. Şart metnini iletirse bu bölümü güncellerim; sonra CEO mühendislik işini açar.

**Bütçe üstü not:** Ajans kopyalarını ayırmak asıl hedefse **NewsAPI.ai 5K ($90/ay)**, kopya/olay kümeleme ve açık harici AI izni sunan tek adaydır; bütçeyi aştığı için 3. sırada. **Gerçek bağımsız editoryal köken** (AP, Reuters, Dow Jones, MT Newswires) yalnızca satış görüşmesiyle; kişisel prototip için önerim **şimdilik hayır**, ürünleştirmede yeniden açılsın.

### Kurul kararı (HABA-64, 2026-12-01)
Kurulun sözleri: 'Alpaca (ücretsiz)'. Seçilen: **Alpaca Market Data News, Basic ($0)**. Koşul: kurul iki şart PDF'ini okuyup saklama, kişisel kullanım, harici AI ve Benzinga koşullarını onaylar; hesabı kurul açar; anahtarlar yalnız `backend/.env`. Bu adımlar tamamlanıp kurul ayrıca söyleyene kadar adaptör görevi açılmaz. Kayıtlar `news_aggregated` olarak kalır.

### Not verified (M9.0)
Alpaca şart PDF'lerinin içeriği, haber akışlarının listesi ve ABD dışı kapsamı; Benzinga fiyatı, şartları, alanları ve özgün muhabirlik oranı; Tiingo'da Free planın haber kapsamı ve "Approved Inference Provider" listesi; Massive Starter/Developer fiyatları ve auth yöntemi; FMP'nin tümü; NYT, AP, Reuters, Dow Jones/Factiva sayfalarının güncel hâli; MT Newswires API/fiyat/şartları; hiçbir adayda Çin teknoloji haberi kapsamı açıkça doğrulanamadı.

### M9.0 ek — Alpaca şart PDF'leri okundu (2026-12-01, kurul isteğiyle)

İki PDF kurulun onayıyla indirildi ve okundu (hukuki görüş değildir). Kurul kararı: Alpaca Basic (ücretsiz).

- **Master Market Data Services User Agreement** (*Last Updated: Oct 19, 2026*, 13 sayfa):
  - §2(a): Market Data hesabı için **aracı kurum (brokerage) hesabı gerekmez**; §2(b): Basic plan bir brokerage hesabı üzerinden alınırsa brokerage sözleşmeleri geçerli olur → **yalnız Market Data Account açılmalı**.
  - §6(b): bireysel kullanıcı yalnız kişisel, ticari olmayan amaçla kullanabilir; yeniden dağıtım yasak (§9(a)).
  - Saklama: abonelik süresince kullanım serbest; sözleşme bitince 5 iş günü içinde silme (§20(d)); kendi türettiğimiz, ham veriyi içermeyen çıktılar ("Customer Output") hariç (§6(c), §13(c)).
  - **AI:** §1 "Non-Display Use" AI araçlarının kullanımını kapsar; §9(i) veriyi saklayabilecek, onunla eğitim yapabilecek ya da kendi amacıyla kullanabilecek bir AI aracına vermeyi ve veriyle model eğitmeyi/değerlendirmeyi yasaklar (Product T&C açıkça izin vermedikçe). → Yerel model (Ollama) uygun görünür; harici AI ancak sıfır saklama ve eğitimde kullanmama garantisiyle; varsayılan `external_ai="no"`.
  - §8(a): kayıtta **Non-Professional** statüsü ve kullanım türleri (ekranda gösterim + otomatik işleme/analitik + AI) beyan edilmeli; §9(c) beyan dışı kullanım yasak.
  - §3(b), §3(d): ürüne özel şartlar (Product T&Cs) ve üçüncü taraf (ör. Benzinga) şartları kayıtta ayrıca sunulur; en kısıtlayıcı madde geçerli. **Benzinga'ya özel koşul bu iki PDF'te yok → kayıt ekranındaki haber ürünü şartları okunmalı (not verified).**
  - §10(c): 3 yıl kullanım kaydı tutma; §10(d): denetim hakkı. §21: yaptırım listesi/ülkesi değilsen uygun; ABD-dışı ikamet yasağı yok.
- **Alpaca Terms and Conditions** (brokerage/uygulama şartları, tarihsiz, 4 sayfa): "U.S. Residents Only" bölümü var, ancak bu belge Alpaca Securities/Crypto hizmetlerini kapsıyor. Market Data hesabı MSA'ya tabi; yine de ABD dışından kayıt yapılabildiği **kayıt sırasında doğrulanmalı (not verified)**.
- **Sonuç:** kişisel prototip için uygun görünüyor; koşullar: yalnız Market Data hesabı, Non-Professional beyanı, haber verisini yalnız yerel/AI-saklamayan araçlarla işlemek, yeniden dağıtmamak, kayıtta Benzinga/haber ürünü şartlarını okumak.

## M9.1 — Alpaca Market Data News adaptörü (2026-12-01, HABA-71)

**Uygulama:** `backend/app/ingestion/alpaca_news.py`, sağlayıcı adı `alpaca` (CLI: `--providers alpaca`). Varsayılan **kapalı** (`ALPACA_NEWS_ENABLED=false`); ayarlar `ALPACA_API_KEY_ID`, `ALPACA_API_SECRET_KEY`, `ALPACA_NEWS_SYMBOLS` (yalnız izlenen şirketler; varsayılan Finnhub listesi), `ALPACA_NEWS_MAX_ITEMS` (kodda tavan 50). Anahtarlar yalnız `APCA-API-KEY-ID` / `APCA-API-SECRET-KEY` başlıklarında; URL, log, hata mesajı ve DB'ye girmez (test + canlı sonrası DB/log taraması). Çalıştırma başına en çok 2 sayfa isteği; 401/403 yeniden denenmez, 429 `Retry-After` ≤ 30 sn ise bekleyip en çok 2 kez yeniden dener, 5xx/ağ hatası üstel geri çekilmeyle 2 kez.

**Normalleştirme:** `source_type = news_aggregated` (bağımsız teyit sayılmaz; kaynak ailesi ve kopya istisnası kuralları aynen). `publisher` = Alpaca `source` (ör. `benzinga`, `fiscal.ai`); `author` yalnız ham kayıtta. **Gerekçe:** yazar adı yayıncı dizesine katılırsa aynı akış her yazar için ayrı "yayıncı" görünür; ayrıca `SourceArticle`'a yeni sütun (migrasyon) gerekmez. `published_at` = `created_at` (saat dilimli olmalı, UTC'ye çevrilir; dilimsizse kayıt atlanır). `external_id` = Alpaca `id`. `url` boşsa kayıt ham saklanır, olaya bağlanmaz. `content` ve `images` ham kayda bile girmez (`include_content=false` da istenir); `summary` en çok 280 karakter `summary_excerpt` olarak yalnız ham kayıtta, `source` alanıyla birlikte (olay özetine yazılmaz). Şirket bağı Finnhub deseni: sembol `symbols` içinde **ve** şirket başlıkta anılmalı, en çok 3 izlenen şirket; `tickers` basis `alpaca_symbols`.

**AI izni:** `permissions.py` `alpaca`: yerel model izinli, `external_ai = "prohibited"` (MSA §9(i), kanıt MSA PDF, 2026-12-01). **Zamanlama:** 60 dk ritim / 24 saat bayatlık.

**Canlı doğrulama (2026-12-01, kurul onaylı tek çalıştırma, bayrak yalnız süreç ortamında açıldı, `.env` değişmedi):** yedek `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_M9.1_alpaca_20261201-133948.db`; **1 istek, HTTP 200**, 50 kayıt (son 7 gün, 6 sembol). 22 yeni olay, 0 mevcut olaya bağlanan, 0 commentary/roundup; 28 kayıt "başlık `symbols` içindeki izlenen şirketi anmıyor" diye atlandı (ham saklandı). **Gözlemler:** 50 kaydın **tamamı `source=fiscal.ai`**, hiçbiri `benzinga` değildi; 50'sinde de `author` boş; hepsinde `url` dolu. `created_at` aralığı 2026-11-25 01:01Z – 2026-11-30 21:31Z; istek 2026-12-01 10:40Z → en yeni haber ~13 saat önce. Bu gecikme mi yoksa o saatlerde haber olmaması mı **doğrulanmadı**; Basic planın yalnız `fiscal.ai` akışı verip vermediği **not verified**. Başlıkların bir kısmı üçüncü şirketlerin basın bülteni niteliğinde (ör. "AnywhereNow Launches Tendfor 3.21 for Microsoft Teams") → başlıkta şirket adı geçtiği için MSFT'ye bağlandı; bu, başlık eşleşmesinin bilinen sınırıdır. Daha eski geçmiş (7 günden önce) denenmedi.

### M10.3 ek (2026-12-02): Alpaca özeti yerel modelde

Ham kayıttaki ≤280 karakterlik `summary` alıntısı yalnız YEREL modele (Ollama, veri makineden çıkmaz) analiz girdisi olarak verilir; harici AI'ya gönderilmez (MSA §9(i)). Kişisel, ticari olmayan kullanım (§6(b)). Alpaca verisi içeren ölçüm çıktıları git deposuna konmaz (§20(d) silme yükümlülüğü).


## M10.28 — Özgün muhabirlik yapan yayıncılar: NYT API ve yayıncı RSS akışları (2026-12-06)

**Kurulun talimatı:** "devam" (editoryal kaynak araştırması); okunacak siteleri kurul seçti: NYT, BBC, CNBC ve NPR, SCMP.
**Yöntem:** yalnız resmî şart, SSS ve RSS dizin sayfaları uygulama içi tarayıcıda okundu (okuma tarihi hepsi **2026-12-06**). Hesap açılmadı, anahtar alınmadı, şart/çerez kabul edilmedi, **hiçbir haber akışı veya API çağrılmadı**. 403/404 aşılmadı, adres tahmin edilmedi. Alıntılar ≤ 15 kelime; hukuki görüş değildir. Önceki turlarda (M3.2, M4-1c, M9.0) NYT şartları JavaScript nedeniyle okunamamıştı; yayıncı RSS akışları hiç değerlendirilmemişti.

### Özet tablo

| Aday | Köken | Otomatik erişim / RSS | YZ ile işleme | Ticari / ürünleştirme | Karar |
|---|---|---|---|---|---|
| **NYT Developer API** | Tek yayıncı, özgün muhabirlik | API (anahtar **URL'de**); 500 istek/gün, 5/dk | İçerikle "yazılım ürünü geliştirme" ve YZ eğitimi **yasak** | Yasak; "ileride ücretli katmanı olacak uygulama" da ticari sayılıyor | ❌ **not approved** — **yeni hesap kaydı kapalı** |
| **BBC News RSS** | Özgün muhabirlik | Akış yalnız **değiştirmeden gösterilebilir**; bireyin akıştan **meta veri çıkarması yasak** | "Bilgisayarla analiz" ve YZ için içerik kullanımı **izne bağlı** | İş kullanımı izin + ücret; meta veri lisansı | ❌ **not approved** |
| **CNBC RSS** | Özgün muhabirlik (NBCU) | RSS dizini **HTTP 403** (okunamadı) | okunamadı | okunamadı | ❌ **not approved (şimdilik)** — şartlar okunamadı |
| **NPR Content Feeds** | Özgün muhabirlik (kamu yayıncısı) | Başlık/özet/bağlantı akışı **kişisel site veya uygulamada** gösterilebilir, alıntılanabilir | YZ **eğitmek/geliştirmek** yasak; çıkarım (yerel modelle yorum) için açık madde **yok** | Kişisel, ticari olmayan; ürünleştirmede izin gerekir | 🟡 **needs board decision** — tek olası aday |
| **SCMP RSS** | Özgün muhabirlik; **China Tech** akışı var | **Her türlü otomatik sistemle** erişim/çıkarma/dizinleme yasak | TDM, veri analitiği ve meta verinin ML ile işlenmesi **yasak** | Kişisel, ticari olmayan | ❌ **not approved** |

**Genel sonuç:** Beş adaydan dördü bu uygulamanın kullanımını (başlık/tarih/bağlantı çıkarıp sınıflandırma, puanlama, yerel modelle yorum) açıkça yasaklıyor ya da okunamadı. **Tek olası aday NPR**'dir, o da kişisel ve ticari olmayan kullanımla sınırlı. Çin teknoloji kapsamı (SCMP) şartlar nedeniyle **kapanmadı**. M9.0 sonucu geçerliliğini koruyor: ürünleştirilebilir özgün muhabirlik ancak lisansla (AP, Reuters, Dow Jones, MT Newswires).

### Ayrıntılar ve kanıtlar (okuma tarihi: 2026-12-06)

**NYT Developer API**
- <https://developer.nytimes.com/terms>: §1(e)(i) ticari amaç yasak (yazılım ürünü geliştirme ve YZ eğitimi örnek olarak sayılıyor); §1(e)(ii) API'yi ya da içeriği "to develop a software product or train" YZ için kullanmak yasak; §1(e)(iii) önbellekli veri setini başkasına vermek yasak; §1(c) uygulama başına tek anahtar.
- <https://developer.nytimes.com/faq>: SSS 1 — "we are no longer accepting new account registrations"; SSS 6 — anahtar sorgu dizesinde (projenin "anahtar URL'ye girmez" ilkesiyle çelişir); SSS 11 — ücretli katmanı olan ya da **gelecekte olacak** uygulamada kullanım ticari sayılır; SSS 12 — 500 istek/gün ve 5 istek/dk. Ticari kullanım ve metin-veri madenciliği için `nytlicensing.com` yönlendirmesi.
- **Sonuç:** kayıt kapalı olduğu için kullanılamıyor; açık olsaydı bile "yazılım ürünü geliştirme" maddesi ve gelecekteki ürünleştirme planı çelişirdi.

**BBC News**
- <https://www.bbc.co.uk/news/10628494> (RSS dizini): sayfa **2011 tarihli**; akış adresleri `feeds.bbci.co.uk/news/…/rss.xml`. Sitede gösterime atıfla izin verdiğini söylüyor, ama güncel şartlara yönlendiriyor.
- <https://www.bbc.co.uk/usingthebbc/terms-of-use> (güncel şartlar): §3 RSS akışları "hizmet" kapsamında; §8(a) meta veri ve "computer analysis" ya da YZ için alınan içerik **izin ister**; §15(a) bireysel kullanıcı "not allowed to pluck metadata" — yalnız akışı değiştirmeden ve atıfla kendi sitesinde gösterebilir; §15(b) iş kullanımı izin ister ve ücretli olabilir; meta veri lisansı `carriage.enquiries@bbc.co.uk`. Şartlarda tarih satırı bulunamadı.

**CNBC** — <https://www.cnbc.com/rss-feeds/>: **HTTP 403 "Access Denied"**. Şartlar sayfası bu nedenle istenmedi; engel aşılmadı. Okunamadı.

**NPR**
- <https://www.npr.org/about-npr/179876898/terms-of-use> (*Updated: September 10, 2025*):
  - "Content Feeds": başlık, özet/kısa metin ve tam habere bağlantıdan oluşur; **kişisel site veya uygulamada** "display, excerpt from, and link to" izinli. Akışın tamamı gösterilirse yeniden dağıtım yasak, yanında "NPR" atfı zorunlu.
  - "Use of Content": kişisel, ticari olmayan kullanım; içeriği değiştirmemek; NPR'nin bir ürünü desteklediği izlenimi vermemek; çoğaltma/yeniden yayın için kazıma yasak; "to build or train" LLM/ML/YZ sistemleri yazılı izinsiz yasak.
  - API: kayıt "certain types of users" ile sınırlı; NPR yeni kaydı durdurabilir. API değerlendirilmedi.
- <https://www.npr.org/rss/>: **HTTP 404** → akış dizini ve iş/teknoloji akış adresleri **doğrulanmadı** (adres tahmin edilmedi).
- **Açık sorular (kurul kararı):** (1) Başlık ve özetin kendi veritabanımızda saklanıp sınıflandırılması, puanlanması ve yerel modelle Türkçe yorumlanması "display, excerpt, link" iznine ve "değiştirmeme" koşuluna uyar mı? Yerel modelle yorum, "YZ sistemi geliştirme" sayılır mı? (2) Uygulama ileride başka kullanıcılara açılırsa NPR'den yazılı izin gerekir. (3) Kapsam: NPR genel kamu yayıncısıdır; ABD iş/teknoloji/enerji haberleri var, Çin teknoloji kapsamı sınırlı (doğrulanmadı).

**SCMP (South China Morning Post)**
- <https://www.scmp.com/rss>: bölüm akışları var; aralarında "China Tech" (`/rss/320663/feed`), "Tech" (`/rss/36/feed`), "Companies" (`/rss/10/feed`) ve "China Economy" (`/rss/318421/feed`). Çerez bandı kabul edilmedi.
- <https://www.scmp.com/terms-conditions> (*Last updated on: Tuesday, 15 September 2026*): §3.2.1 tüm haklar SCMP'de (meta veri ve alıntılar dahil); "any automated system (including web crawlers, spiders, or scrapers)" ile erişim, çıkarma veya dizinleme "for any purpose" yasak; metin-veri madenciliği, veri analitiği, örüntü tanıma ve meta veri dahil ML/YZ işleme ve RAG yasak. Ayrı bir maddede kullanım "personal and non-commercial use only" (madde numarası doğrulanmadı). RSS için istisna bulunamadı. Lisans: `enterprise.scmp.com/licensing`.

### Kurul kararı gereken madde
- **NPR Content Feeds** (🟡): yukarıdaki iki soruyu kurul NPR şartlarını okuyarak yanıtlamalı. "Uygun" denirse adaptör yalnız resmî akış adresleriyle (önce dizin doğrulanmalı), `source_type="news"` (tek yayıncı, özgün muhabirlik), başlık + kısa özet + bağlantı, atıf "NPR" ile yazılır; harici YZ'ye gönderim varsayılan kapalı. Bağımsız teyit kuralı: NPR tek köken sayılır; AP kaynaklı NPR haberleri (varsa) ajans kopyası kuralına tabidir.

### Not verified (M10.28)
CNBC şartları ve akışları; NPR akış dizini, iş/teknoloji akış adresleri ve Çin kapsamı; BBC şartlarının yürürlük tarihi; NYT'nin kayıtları yeniden açıp açmayacağı.

## M10.29 — NPR bölüm akışları adaptörü (2026-12-06)

Kurul kararı: "kanka npr kullanalım devam et". M10.28'deki NPR maddesi kişisel kullanım için **uygun** sayıldı.

| Akış | Adres | Varsayılan kategori |
|---|---|---|
| `npr_business` | https://feeds.npr.org/1006/rss.xml | macro |
| `npr_technology` | https://feeds.npr.org/1019/rss.xml | us_tech |
| `npr_economy` | https://feeds.npr.org/1017/rss.xml | macro |
| `npr_energy` | https://feeds.npr.org/1131/rss.xml | us_energy |

- **Doğrulama:** adresler npr.org bölüm sayfalarının `rel="alternate"` RSS etiketinden alındı (resmî dizin `/rss/` 404). Business akışına tek salt-okunur istek: HTTP 200, ~14.5 KB, 10 kayıt; alanlar `title`, `description`, `pubDate`, `link`, `guid`, `content:encoded`, `dc:creator`.
- **Saklanan:** başlık (değiştirilmeden), bağlantı, yayın zamanı, guid, yazar. `description` ve `content:encoded` SAKLANMAZ.
- **Kaynak türü:** `news`. NPR tek köken sayılır; yazarı Associated Press olan haberler `wire_origin="AP"` (aynı AP haberinin başka kopyalarıyla birlikte tek kaynak).
- **İzin kaydı:** `npr` → `external_ai="prohibited"`, yerel kullanım serbest (kişisel, ticari olmayan). Kanıt: https://www.npr.org/about-npr/179876898/terms-of-use (2026-12-06).
- **Hız:** istekler arası en az 2 sn, zamanlama 60 dk, akış başına en çok 10 kayıt (`NPR_MAX_ITEMS`, üst sınır 25).
- **Durum:** varsayılan kapalı (`NPR_ENABLED=false`); canlı toplama yapılmadı.
- **Güncelleme (M10.36, 2026-12-08):** kurul kararı "npr açılsın" ile `backend/.env`'de `NPR_ENABLED=true`; zamanlanmış toplamaya dahil. Kod varsayılanı ve `.env.example` kapalı kalır.

### Not verified (M10.29)
Economy, Technology ve Energy akışlarının canlı yanıtı (yalnız Business denendi); NPR'nin akışlarda AP haberini `dc:creator` ile nasıl işaretlediği (örnekte AP haberi yoktu, kural "Associated Press"/"AP" yazar adına dayanıyor); gürültü süzgecinin gerçek akışlarda ne kadar haberi olaya çevireceği.

## M10.30 / M10.31 — Alpaca Market Data günlük kapanışları (2026-12-07)

Kurul kararları: "Alpaca prices + new table" (tahmin takibi) ve "Post-trade price move" (Kongre üye sıralaması).

- **Uç nokta:** `GET https://data.alpaca.markets/v2/stocks/bars`, `timeframe=1Day`, `feed=iex` (Basic $0 plan), `adjustment=all`. Anahtarlar yalnız `APCA-API-KEY-ID` / `APCA-API-SECRET-KEY` başlıklarında.
- **Şartlar:** M9.0'da okunan Market Data MSA geçerli (kişisel, ticari olmayan kullanım, yeniden dağıtım yok, veriyi saklayabilen harici YZ araçlarına verilmez).
- **Saklama:** `prediction_outcomes` (yalnız başlangıç/bitiş kapanışları) ve `daily_closes` (fiyat önbelleği), yalnız yerel SQLite'ta. Git'e, belgelere ve harici YZ'ye girmez.
- **Canlı kullanım (2026-12-07):**
  - Tahmin takibi: 1 istek (NVDA, SPY).
  - Kongre fiyatları: 432 sembol, 20'lik gruplar, reddedilen sembol 0, 13 sembolden veri gelmedi.
- **Sınırlama:** IEX tek borsadır; kapanışlar konsolide kapanıştan biraz farklı olabilir.

### Not verified (M10.30/M10.31)
Veri gelmeyen 13 sembolün nedeni (OTC/yabancı hisse, sembol değişikliği veya IEX kapsamı); IEX geçmişinin 2024 öncesine ne kadar uzandığı.

## M10.32 — House geçmiş yılları (2016–2025) ve Alpaca SIP (2026-12-07/08)

Kurulun talimatı: "10 yıllık historical datayı da kullanalım".

- **House:** yalnız M5.0'da onaylanan yol kullanıldı: yıllık indeks ZIP'leri + belge başına PTR PDF. Arama formu kullanılmadı. Koşullar aynen uygulandı: genel User-Agent, istekler arası ≥2 sn, paralel yok, her ZIP bir kez ve koşullu istekle, her PDF bir kez, PDF diske yazılmadı.
  - **Hacim:** 10 indeks ZIP'i (80–124 KB) ve 6.839 PDF isteği (2026'nın bekleyenleri dahil). Başarısız istek 0, HTTP 429/403 yok.
  - **Sayfa:** Clerk sayfası 2008–2026 yıllık ZIP'leri listeliyor (M5.0).
- **Eski PDF biçimi (2016–2021, kısmen 2022):** elektronik PDF'lerin metin katmanı var, ama gömülü yazı tipi harfleri rastgele büyük/küçük çıkarıyor. Örnekler: `gA12`, `(aRlP)s`, `( HsY)P`. Sözcükler bölünüyor, 2017 örneğinde `[ST]` varlık kodu yok. Mevcut ayrıştırıcı bu belgeleri kimlik kontrolünde reddetti ("belge kimliği indeksle eşleşmiyor"). Hiç satır yazılmadı, uydurma yok; belgeler "elle kontrol" durumunda.
  - **İncelenen örnekler:** biçim 2 örnek belgeyle incelendi (2017 ve 2020; 2 ek istek). Ayrıştırıcı yazılmadı.
- **Taranmış belgeler:** DocID'si `8…`/`9…` ile başlayan belgelerin hepsi metin katmanı olmayan taramaydı (gözlem; kural olarak kullanılmıyor). OCR yok.
- **Alpaca SIP:** canlı denemede (2026-12-07) `feed=iex` SPY için 2016-01 ve 2020-07'de boş döndü, 2020-09-01'de veri verdi. `feed=sip` ise 2016-01-04'ten itibaren Basic planda yanıt verdi.
  - Kongre fiyat önbelleği artık SIP'ten (konsolide) alınıyor; yalnız geçmiş günler isteniyor (bitiş = dün).
  - Tahmin takibi (M10.30) IEX'te kaldı.

### Not verified (M10.32)
- Basic planın SIP geçmişi için resmî sınırı (yalnız canlı yanıt gözlendi).
- Eski PDF biçiminin hangi tarihte değiştiği.
- `[ST]` kodunun hangi yıldan itibaren yazıldığı.

## M10.32b — House eski PTR biçimi (2016–2022) ve Alpaca SIP bitiş günü (2026-12-08)

Kurul kararı (2026-12-08), "Varlık türü kodu olmayan sembollü eski satırlar hisse sayılsın mı?" sorusuna: "No, skip those rows".

- **Yeni istek türü yok.** Aynı Clerk PTR PDF adresleri, aynı koşullar (genel User-Agent, istekler arası ≥2 sn, paralel yok, PDF diske yazılmaz). M10.32'de eski biçim nedeniyle reddedilen 3.317 elektronik PTR bir kez daha indirildi (`backfill_house_history --apply --skip-index --reparse-old`); başarısız istek 0, HTTP 429/403 yok.
- **Ayrıştırma metin KONUMLARINDAN** (`backend/app/ingestion/house_ptr_old.py`, sürüm `m10.32-old-1`): düz metin bir önceki satırın "Subholding Of / Description" değerini sonraki varlık adına yapıştırıyor. Sütun x konumları her sayfanın başlık satırından okunur; varlık hücresi tarih satırıyla aynı y'den başlar; sayfaya taşan satırlar ve tam genişlikte açıklamalar izlenir. Örnek inceleme: 26 gerçek belge, yalnız bellekte.
- **Değişen tek şey harf büyüklüğü:** sembol ve varlık kodu büyük harfe çevrilir (`(dWgT)` → DWGT, `[sT]` → ST). Varlık adı ve tutar etiketi belgede yazıldığı gibi saklanır; min/max yalnız resmî aralık etiketlerinden. Kesin tutar yazılmış satırlar (ör. "$67.61") reddedilir, aralık uydurulmaz. Güven düzeyi `medium`.
- **Kodsuz satırlar alınmaz** (kurul kararı). 2016–2017 bildirimlerinin hiçbirinde `[XX]` kodu yok, bu yüzden o yıllardan işlem satırı yok. Belge "elle kontrol" durumunda kalır, notu atlanan satır sayısını söyler.
- **Alpaca SIP bitiş günü:** yalnız tarih verilen `end`, Alpaca'da New York günü sonuna kadar sayılıyor. Canlı gözlem 2026-12-08 02:04 UTC: `end=2026-12-07` → HTTP 403 (Basic plan son 15 dakikanın SIP verisine izin vermez), `end=2026-12-06` → 200. Fiyat aracı artık son günü UTC'den 6 saat geri giderek hesaplar (`last_closed_day`).

### Not verified (M10.32b)
- `[XX]` kodunun 2018'de tam hangi tarihte belgelere eklendiği.
- Eski biçimde "Comments" ve "Location" alt alanlarının bütün varyantları (örneklerde görülmeyen bir etiket varlık adına karışırsa satır kodsuz sayılıp atlanabilir; yanlış satır yazılmaz ama işlem eksik kalabilir).
- Basic planın SIP gecikme kuralının resmî metni (yalnız canlı yanıt gözlendi).
