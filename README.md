# Piyasa İstihbarat Uygulaması

Kişisel kullanım için yerel çalışan piyasa istihbarat uygulaması. Bu uygulama yatırım tavsiyesi vermez.

**Veri durumu** (ayrıntı: [`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md)):
- **DEMO:** `backend/app/seed.py` kayıtları kurgusaldır ve arayüzde "DEMO" etiketiyle görünür. Mock analiz sağlayıcısı da DEMO'dur.
- **Gerçek, canlı doğrulanmış kaynaklar** (anahtar/ayar verildiğinde, komut satırından): SEC EDGAR bildirimleri, EIA (yalnızca `WCESTUS1`), resmî duyuru akışları (SEC, Federal Reserve) ve şirketlerin kendi IR/basın akışları (NVIDIA, AMD, Microsoft, Google, Apple).
- **İsteğe bağlı, toplayıcı** (`news_aggregated`, bağımsız teyit sayılmaz): Finnhub ve GNews (GNews **varsayılan kapalı**, `GNEWS_ENABLED=false`).
- **Bağımsız editoryal haber kaynağı yok.** Alpha Vantage haberleri ücretsiz anahtarla kapalı, GDELT bu ortamda 429 veriyor.
- Yerel model (Ollama) analizi yalnızca taslaktır; kapalı kalıplı etki cümlesi (composer) **varsayılan kapalı** (`ANALYSIS_COMPOSE_ENABLED=false`).

## Yerelde çalıştırma (Windows / PowerShell)

Backend (http://127.0.0.1:8000, API dokümanı: /docs):

```powershell
# proje kökünde, tek geliştirme ortamı: kök .venv
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r backend/requirements.lock
cd backend
..\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Tek geliştirme ortamı proje kökündeki `.venv`'dir (`backend/.venv` kullanılmaz). `requirements.lock`, testleri geçen tam sürümleri sabitler (Python 3.14.2 ile üretildi). İzin verilen aralıklar `requirements.txt` içindedir; kilidi yenilemek için temiz bir ortama `requirements.txt` kurup `pip freeze --exclude pip` çıktısını kaydedin.

Frontend (http://localhost:5173):

```powershell
cd frontend
npm install
npm run dev
```

Opsiyonel: `.env.example` dosyasını `backend/.env` olarak kopyalayıp düzenleyin.

## Testler

```powershell
cd backend; ..\.venv\Scripts\python -m pytest -q
cd ..\frontend; npm test; npm run build
```

## Canlı veri (opsiyonel)

Uygulama anahtarsız da açılır; canlı kaynaklar yapılandırılana kadar "devre dışı" görünür. Ayrıntı, kota ve koşullar: [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md).

1. `.env.example` → `backend/.env` kopyalayın; yalnızca kullanmak istediğiniz kaynakları doldurun
   (`SEC_USER_AGENT="Ad Soyad iletisim@ornek.com"`, `EIA_API_KEY`, `ALPHA_VANTAGE_API_KEY`, `GDELT_ENABLED=true`). `.env` git'e eklenmez.
2. Toplamayı **komut satırından** çalıştırın (tarayıcıdan tetikleme bilinçli olarak yok; kota korunur):

```powershell
cd backend
..\.venv\Scripts\python -m app.ingestion                       # yapılandırılmış tüm kaynaklar
..\.venv\Scripts\python -m app.ingestion --providers sec_edgar --days 7
..\.venv\Scripts\python -m app.ingestion --force               # en az-aralık korumasını atlar (kotaya dikkat)
```

   **Zamanlanmış toplama (M4.3):** `--due` yalnızca aralığı dolmuş kaynakları çalıştırır (aralıklar: `backend/app/ingestion/schedule.py`).
   Son denemesi (başarılı ya da hatalı) aralık içinde olan kaynak `not_due`, kapalı kaynak (ör. GNews) `disabled` olarak atlanır ve
   `ingestion_runs`'a yazılmaz; çalışan kaynakların sonucu yazılır. Bir kaynağın hatası diğerlerini durdurmaz; herhangi biri hata
   verirse çıkış kodu `1`, aksi halde `0`. Art arda çalıştırmak güvenlidir.

```powershell
cd backend
..\.venv\Scripts\python -m app.ingestion --due
```

   Windows Görev Zamanlayıcı için `scripts/collect-due.cmd` kullanın: kök `.venv` Python'unu bulur, `backend`'e geçer,
   `--due` çalıştırır ve çıktıyı zaman damgasıyla `backend/ingest.log` dosyasına ekler (Git'e girmez). Çıkış kodu
   toplamanınkiyle aynıdır. Aynı anda yalnız bir toplama çalışır (`backend/ingest.lock`); başka bir toplama sürerken
   başlatılan çalıştırma hiçbir şey yazmadan çıkış kodu 3 ile biter. Önce elle bir kez deneyin:

```powershell
.\scripts\collect-due.cmd
```

   Sonra görevi kaydedin (15 dakikada bir; **kaydetmek size kalmış** — yolu kendi klasörünüze göre düzeltin):

```powershell
$cmd = (Resolve-Path .\scripts\collect-due.cmd).Path
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(5) -RepetitionInterval (New-TimeSpan -Minutes 15)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
Register-ScheduledTask -TaskPath '\HaberTakip\' -TaskName 'Toplama' -Action (New-ScheduledTaskAction -Execute "$env:WINDIR\System32\conhost.exe" -Argument "--headless `"$cmd`"") -Trigger $trigger -Settings $settings -Force
```

   Not: `conhost --headless` görevi pencere açmadan çalıştırır. Doğrudan `.cmd` çalıştırılırsa her 15 dakikada bir konsol penceresi açılır; pencere kapatılırsa çalıştırma `0xC000013A` ile yarıda kesilir.

   Not: Yol boşluk içerdiği için `schtasks /TR` yerine `Register-ScheduledTask` kullanın; Windows PowerShell 5.1, `schtasks`'a
   iç tırnakları iletmez ve görev `0x80070002` (dosya bulunamadı) ile başarısız olur.

   Kontrol / elle tetikleme / kaldırma: `Get-ScheduledTaskInfo -TaskPath '\HaberTakip\' -TaskName 'Toplama'`,
   `Start-ScheduledTask -TaskPath '\HaberTakip\' -TaskName 'Toplama'`,
   `Unregister-ScheduledTask -TaskPath '\HaberTakip\' -TaskName 'Toplama' -Confirm:$false`.
   Görev yalnızca oturumunuz açıkken ve (dizüstünde) prize takılıyken çalışır (Görev Zamanlayıcı varsayılanları).

3. Arayüzde "Veri → Canlı kaynaklar" seçin; alttaki "Veri kaynakları ve durumları" panelinde son çalışmayı görün.
   EIA için yalnızca canlı doğrulanmış seri (`WCESTUS1`, haftalık ham petrol stoku) çekilir; sonuç **gösterge** olarak `kind=indicator` altında görünür, olay listesine girmez. Seri başına çekilen dönem sayısı `EIA_FETCH_ROWS` (varsayılan 6).
   **Revizyonlar (M2.7):** EIA aynı dönem için sonradan farklı değer/birim dönerse eski değer silinmez; `indicator_observations` (güncel) ve `indicator_revisions` (geçmiş) tablolarında izlenir ve gösterge detayında "Veri revizyonu" bölümünde görünür. Birim değişimi ayrı bir veri kalitesi uyarısıdır. Ayrıntı: `docs/DATA_SOURCES.md`.
   **Haber/duyuru kaynağı (M3.0):** ücretsiz Alpha Vantage anahtarı `NEWS_SENTIMENT`'i **açmıyor** (premium). Çalışan ücretsiz kaynak: SEC basın bültenleri + Federal Reserve duyuruları (`OFFICIAL_RSS_ENABLED=true`; SEC akışı için `SEC_USER_AGENT` gerekir). Bunlar editoryal haber değil, kurumların kendi duyurularıdır. Ayrıntı ve karşılaştırma: `docs/DATA_SOURCES.md`.
   **Şirket IR/basın akışları (M3.1):** `OFFICIAL_RSS_ENABLED=true` ile NVIDIA, AMD, Microsoft, Google ve Apple'ın resmî RSS/Atom akışları da alınır (`OFFICIAL_RSS_FEED_KEYS` ile alt küme seçilebilir). Bunlar şirketin **kendi açıklamasıdır** (`company_pr`, "Tek kaynak"): bağımsız haber teyidi değildir. Rutin ilanlar (kazanç çağrısı tarihi vb.) `kind=document` olarak ayrılır. GDELT bu ortamda 429 verdiği için kapalıdır.
   **Sınıflandırma ve bağımsız haber (M3.2):** duyurular başlıktan kural tabanlı konulara ayrılır (belirsizse "sınıflandırılmamış" + gerekçe); eski kayıtlar için `python -m app.ingestion.reclassify` (varsayılan kuru çalıştırma, `--apply` yazar; önce veritabanı yedeği alın). The Guardian Open Platform şartları otomatik kullanıma izin vermediği için **eklenmedi**. Finnhub şirket haberi adaptörü hazırdır ama **kapalıdır**: ücretsiz anahtarı kendiniz alıp yalnızca `backend/.env` içine `FINNHUB_API_KEY=` olarak yazın (kişisel kullanım; verinin paylaşılması yasak). Finnhub, toplayıcı olduğu için haberleri en fazla "tek kaynak" olarak işaretler.
   **Olay analizi (M3.3):** olay ayrıntısında "Mock analiz oluştur (DEMO)" düğmesi; gerçek AI bağlı DEĞİLDİR (`ANALYSIS_PROVIDER=mock`, dış istek yok, çıktı DEMO etiketli ve şablondur). Analiz kaynak takma adlarıyla (`[S1]`) bağlanır, kaynaksız ifadeler çıkarılır, sonuçlar `event_analyses` tablosunda önbelleklenir. Kaynakların AI girdisine girmesi `backend/app/analysis/permissions.py` izin kaydıyla (kanıt URL'si + tarih) belirlenir; **şu an hiçbir kaynak harici AI için onaylı değildir** ve Finnhub verisi harici AI'ye gönderilemez (ToS). `.env` bayrağı hukuki izin değildir. Gerçek AI sağlayıcısı için hazırlık ve karşılaştırma: `docs/AI_PROVIDERS.md`.
   **Yerel model (M3.5):** Ollama + Qwen3-8B ile analiz, tamamen bu bilgisayarda (yalnızca `127.0.0.1`; veri çıkmaz). Kurulum ve sürücü ayarları sizdedir (`OLLAMA_MODELS`, Windows'ta Vulkan); `ollama pull qwen3:8b`. Arayüzde olay ayrıntısında sağlayıcı seçilir; **Mock (DEMO) korunur**, varsayılan sağlayıcı `ANALYSIS_PROVIDER` ile belirlenir. Model çıktısı **doğrulanmış gerçek değildir**: olgular kodla kaynak üst verisinden üretilir, model yalnızca iddia/yorum/karşı argüman/bilinmeyen üretir; kaynakta olmayan sayılar çıkarılır, özel isimler işaretlenir. Gerçek yerel model testi: `python -m pytest -m local_model` (Ollama çalışıyorsa).
   **Koruma iyileştirmeleri (M3.8):** `docs/eval/v3/M3.8_report.md` — koruma ailesi bazında TP/FN/FP ölçümü, ilk geçiş ve düzeltilmiş sonuçlar ayrı; bağımsız insan inceleme sayfaları `docs/eval/v2/human_review_M3.7.md` ve `docs/eval/v3/human_review_M3.8.md`. Model hâlâ yalnızca taslak yardımcısı.
   **Yeniden değerlendirme (M3.7):** `docs/eval/v2/M3.7_report.md` — düzeltmelerle ciddi hata 26→2, ancak dayanaksız nedensellik/niyet hedefi (0) karşılanmadı; model yalnızca taslak yardımcısı. Ölçüm betiği: `backend/scripts/eval_quality_v2.py` (yalnızca veritabanı KOPYASINDA).
   **Kalite değerlendirmesi (M3.6):** `docs/eval/M3.6_report.md` — Qwen3-8B koşullu yeterli (taslak yorum yardımcısı), güvenilir analiz/rapor için değil; tekrar ölçmek için `backend/scripts/eval_quality.py` (yalnızca veritabanı KOPYASINDA çalışır). Finnhub canlı doğrulaması (2026-10-15): HTTP 200, şema doküman ile uyumlu; haber bağlantıları Finnhub yönlendirmesidir ve `related` etiketi güvenilir değildir (ayrıntı `docs/DATA_SOURCES.md`).
4. Backend'i **yeniden başlatın** (yeni endpoint'ler için). Ağ gerektiren testler: `cd backend; ..\.venv\Scripts\python -m pytest -m network -rs` (anahtar yoksa atlanır).

## API örnekleri

```
GET /api/report/weekly?level=high&company=demo çip&date_from=2026-10-01&date_to=2026-10-12
GET /api/report/weekly               # M7.0: bugün dahil son 7 gün (UTC); canlı veri varsa yalnız canlı
GET /api/report/weekly?period=all&demo=all   # tüm tarihler, canlı + DEMO
GET /api/events?category=macro&min_score=50
GET /api/grouping/suggestions     # otomatik birleştirilmeyen belirsiz eşleşmeler
GET /api/events?demo=false         # yalnızca canlı kaynaklardan gelen olaylar
GET /api/sources/status            # sağlayıcı yapılandırma/son çalışma durumu (anahtar içermez)
GET /api/events?kind=document      # rutin resmî belgeler (10-K, 10-Q, 6-K, yalnızca-9.01 8-K)
GET /api/events?kind=indicator     # veri noktaları (EIA); kind=all hepsi, varsayılan kind=event
GET /api/congress/trades?member=demo&tx_from=2026-01-01&sort=transaction_date&limit=50   # House PTR satırları (salt okunur)
GET /api/congress/review           # elle kontrol gereken / indirilemeyen (failing) belgeler; sayfalı (?limit=50&offset=0, M10.34)
GET /api/predictions/outcomes      # M10.30: AI tahminlerinin fiyatla karşılaştırılması (salt okunur)
GET /api/congress/top-members      # M10.31: işlem sonrası 90 gün hareketine göre ilk 10 üye (kâr DEĞİL; salt okunur)
```

**Tahmin takibi (M10.30, arayüzde `#/predictions`):** `cd backend; ..\.venv\Scripts\python -m app.tools.track_predictions` kuru çalıştırmadır (ağ yok, yazmaz); `--apply` önce yedek alır, Alpaca Market Data (IEX) günlük kapanışlarını çeker, yeni tahminleri kaydeder ve vadesi geçenleri çözer. `ALPACA_API_KEY_ID` / `ALPACA_API_SECRET_KEY` yalnız `backend/.env` içinde. Fiyatlar yalnız yerel veritabanında kalır. Zamanlanmış görev (`scripts/collect-due.cmd`) bunu en çok 20 saatte bir çalıştırır (`backend/track_predictions.stamp`). Başarı ölçümüdür, yatırım tavsiyesi değildir.

**İlk 10 üye (M10.31, Kongre sekmesinde görünüm düğmesi):** fiyatlar `cd backend; ..\.venv\Scripts\python -m app.tools.fetch_congress_prices --apply` ile Alpaca'dan (IEX) yerel `daily_closes` tablosuna yazılır (kuru çalıştırma varsayılan). Sıralama KÂR DEĞİLDİR: tutar aralıkları kullanılmaz; bildirilen hisse işleminden sonraki 90 günde hissenin SPY'ye göre hareketi ölçülür. Zamanlanmış görev önbelleği en çok 20 saatte bir artımlı günceller (`backend/fetch_congress_prices.stamp`). M10.32: fiyatlar Alpaca SIP (konsolide) beslemesinden alınır; `--full` tüm geçmişi yeniden alır. M10.33: backend açılışta sıralamayı arka planda hesaplar (birkaç saniye); sonra yanıt bellekten gelir.

**Kural değişikliğinden sonra mevcut olaylar (M10.39):** `python -m app.ingestion.reclassify --type-changes-only` ve `--cap-unclassified-amounts` (ikisi de kuru çalıştırma; `--apply` ile yazar, yedek çağıranın sorumluluğunda). Bayraksız `reclassify` kullanmayın: M10.24 düzenleyici puan ayarlarını geri alır.

**Aynı haberin farklı başlıkları (M10.40):** gruplama, başlıklar az benzese de en az 3 ortak nadir sözcüğü "aynı haber" sinyali sayar. Mevcut olaylar için `cd backend; ..\.venv\Scripts\python -m app.tools.regroup_events` kuru çalıştırmadır. `--apply` önce yedek alır ve yazar; `--hold EVENT_ID` bir olayı otomatik birleştirmenin iki yönünden de dışarıda tutar; kural birleştirecekse öneri kaydedilir. `#/merges`'te reddedilen çiftler hiçbir zaman otomatik birleştirilmez. Birleştirmeler ekrandan geri alınamaz.

**Ollama otomatik başlatma (M10.38):** backend açılırken yerel Ollama kapalıysa `ollama serve` arka planda başlatılır (yalnız yerel adres; model yalnız analiz istenince yüklenir). Kapatmak için `backend/.env`'de `OLLAMA_AUTOSTART=false`; dosya bulunamıyorsa `OLLAMA_EXE_PATH`.

**Atlanan haberleri yeniden değerlendirme (M10.37):** kural veya izleme listesi değişince `cd backend; ..\.venv\Scripts\python -m app.tools.renormalize_skipped --provider npr` (kuru çalıştırma) son 14 günde atlanan ham kayıtlardan hangilerinin artık olaya dönüşeceğini gösterir; `--apply` yedek alıp yazar. Ağ isteği yapmaz.

**House geçmiş yılları (M10.32):** `cd backend; ..\.venv\Scripts\python -m app.tools.backfill_house_history` kuru çalıştırmadır; `--apply` yedek alır, 2016–2025 yıllık resmî indekslerini ve bekleyen PTR PDF'lerini yavaşça (≥2 sn aralık) işler, `--skip-index` ile kaldığı yerden sürer. Sonra `fetch_congress_prices --apply --full`. M10.35: `--reparse-split-over` satır sonunda bölünen "Spouse/DC Over" tutarı yüzünden satır kaybeden belgeleri yeniden işler. M10.32b: eski PDF biçimi (2016–2022) metin konumlarından ayrıştırılır (`--reparse-old` reddedilmiş belgeleri yeniden işler); varlık türü kodu (`[ST]` vb.) olmayan satırlar kurul kararıyla alınmaz, bu yüzden 2016–2017'den işlem yoktur.

**Kongre işlemleri (M5.4, arayüzde `#/congress`):** bildirimler gecikmeli ve eksik olabilir; kişinin gerçek zamanlı ve eksiksiz portföyünü göstermez; yatırım sinyali değildir. İşlem, haberdar olunma ve bildirim (dosyalama) tarihleri ayrıdır; tutar yalnızca bildirilen aralık etiketidir (toplanmaz, tahmin edilmez).

**Kayıt türleri (M2.6):** varsayılan liste yalnızca piyasa *olaylarıdır* (`kind=event`). Rutin resmî belgeler (`document`) ve EIA veri noktaları (`indicator`) kaynak kaydı olarak saklanır ama olay listesine girmez; önem puanı almazlar. **Tarihler:** `event_date_precision="date"` ise kaynakta yalnızca tarih vardır (saat gösterilmez); `published_at=null` ise kaynak gerçek yayın zamanı vermemiştir (alınma zamanı `ingested_at` olarak ayrıca verilir, yayın diye sunulmaz). **Doğrulama:** `confirmed_by_primary_source` = *resmî belge mevcut*; belgedeki beyanları veya ilişkili haber iddialarını doğrulamaz. Sağlayıcı durumları: `ok`, `partial` (bazı şirket/seri başarısız), `error`, `rate_limited`, `quota_exceeded`, `unavailable`, `disabled`, `skipped_recent`.

Filtreler birlikte uygulanır. Ters tarih aralığı 422 döner; sonuç yoksa boş liste döner. Ayrıntı: `docs/PROJECT_STATUS.md`.

## Yapı

- `backend/app/models.py` — `Event` ve `SourceArticle` (ayrı tablolar)
- `backend/app/verification.py` — kaynaklardan doğrulama durumu + gerekçe (ajans kopyaları tek sayılır)
- `backend/app/scoring.py` — açıklanabilir ağırlıklı önem puanı
- `backend/app/grouping.py` / `grouping_service.py` — olay gruplama kuralları (açıklanabilir) ve idempotent uygulama
- `backend/app/ingestion/` — kaynak adaptörleri (`sec_edgar`, `eia`, `alpha_vantage`, `gdelt`), güvenli `http.py`, `runner.py`, CLI
- `backend/app/seed.py` — idempotent DEMO verisi (tamamı kurgusal)
- `backend/app/routers/events.py` — `/api/events`, `/api/events/{id}`, `/api/report/weekly`; `routers/sources.py` — `/api/sources/status`
- `frontend/src` — React olay listesi ve detay ekranı
