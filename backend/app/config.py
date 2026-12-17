from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./haber_takip.db"
    seed_demo_data: bool = True
    cors_origins: str = "http://localhost:5173"

    # --- M2.5 canlı veri kaynakları (anahtarlar YALNIZCA backend ortamından okunur) ---
    ingest_lookback_days: int = 14
    # M10.12: one collection at a time (scheduled --due vs manual run). Relative to the backend working directory.
    ingest_lock_path: str = "./ingest.lock"
    http_timeout_seconds: float = 15.0
    # SEC EDGAR: anahtar yok ama tanımlayıcı User-Agent ZORUNLU ("Ad Soyad iletisim@ornek.com")
    sec_user_agent: str | None = None
    sec_tickers: str = "NVDA,MSFT,XOM,CVX,BABA"
    eia_api_key: str | None = None
    alpha_vantage_api_key: str | None = None
    av_tickers: str = "NVDA,XOM"
    av_max_requests: int = 2
    eia_fetch_rows: int = 6  # seri başına istenen son dönem sayısı (2-50)
    # M3.0: resmî duyuru akışları (SEC basın bültenleri, Federal Reserve). Anahtarsız; varsayılan kapalı.
    official_rss_enabled: bool = False
    official_rss_max_items: int = 10  # akış başına en çok kayıt
    # Virgülle akış anahtarları (boş = doğrulanmış tüm akışlar): sec_press,fed_monetary,fed_enforcement,
    # nvidia_newsroom,amd_ir,microsoft_source,google_blog,apple_newsroom
    official_rss_feed_keys: str = ""
    # Alpha Vantage NEWS_SENTIMENT ücretsiz anahtarda PREMIUM kapılı çıktı (canlı doğrulandı, 2026-10-13):
    # her çalıştırmada boşuna istek/kota harcamamak için açık onay gerekir.
    alpha_vantage_enabled: bool = False
    # M3.2: Finnhub company-news (ücretsiz anahtar; kişisel kullanım). Anahtarı SİZ alırsınız; yalnızca backend/.env.
    finnhub_api_key: str | None = None
    finnhub_tickers: str = "NVDA,MSFT,AMD,GOOGL,AMZN,AAPL"
    finnhub_max_items: int = 10  # sembol başına
    # M3.3: AI analiz altyapısı. Gerçek sağlayıcı BAĞLI DEĞİL; yalnızca 'mock' (dış istek yok, çıktı DEMO etiketli).
    analysis_provider: str = "mock"
    # HARİCİ (veriyi 3. tarafa gönderen) AI sağlayıcıları için İKİNCİ kilit. Tek başına izin DEĞİLDİR: kaynak izinleri
    # backend/app/analysis/permissions.py kaydında kanıtla tutulur (bkz. docs/AI_PROVIDERS.md).
    analysis_external_enabled: bool = False
    # M3.5 yerel model (Ollama). YALNIZCA 127.0.0.1 kabul edilir (başka adres sağlayıcıyı oluşturmaz).
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:8b"
    ollama_num_ctx: int = 4096  # VRAM/kalite ölçülmeden artırılmaz
    ollama_num_predict: int = 1500
    ollama_timeout_seconds: float = 180.0
    # M10.38: backend açılırken yerel Ollama kapalıysa `ollama serve` başlatılır (yalnız yerel adres). Boş yol = otomatik bul.
    ollama_autostart: bool = True
    ollama_exe_path: str = ""
    # M10.51: yerel Ollama analizlerinin otomatik üretimi (`python -m app.tools.auto_analyze --apply`). Varsayılan KAPALI.
    # Eşik 40 = arayüzdeki "orta" önem sınırı; gerçek veride (2026-12-15) son 7 günde 18 olay (~günde 3).
    auto_analysis_enabled: bool = False
    auto_analysis_min_score: float = 40.0
    auto_analysis_max_per_run: int = 3
    # M10.63: kuralların tür vermediği olaylarda yerel model "olay mı?" kararı (analysis/event_filter.py). Varsayılan KAPALI.
    # Kapalıyken `filter_from_settings` None döner; toplama yoluna bağlı değil, yalnız elle çalışan salt okunur araç var.
    llm_event_filter_enabled: bool = False
    # M3.9: kapalı kalıplı etki cümlesi (analysis/compose.py). Varsayılan KAPALI: kapalıyken modelin özgün yorum metni aynen saklanır.
    # Örnek incelemesinde (ollama-7) composer'ın bilgi değeri sınırlıydı ve bazı cümleler hedef–etki ilişkisini desteklemiyordu; etiketlemeden sonra yeniden karar.
    analysis_compose_enabled: bool = False
    # M4: GNews (haber toplayıcı) — İSTEĞE BAĞLI, varsayılan KAPALI. Ücretsiz plan: kişisel/ticari olmayan kullanım, 100 istek/gün,
    # saniyede 1 istek, istek başına en çok 10 makale, 12 saat gecikme. Anahtar YALNIZCA backend ortamından; X-Api-Key başlığıyla gönderilir.
    gnews_enabled: bool = False
    gnews_api_key: str | None = None
    gnews_tickers: str = "NVDA,MSFT"  # yalnızca izlenen şirketler (watchlist) sorgulanır
    gnews_max_requests: int = 3  # çalıştırma başına istek tavanı (kodda en çok 10)
    gdelt_enabled: bool = False  # anahtar yok; hız limiti dokümante edilmediği için varsayılan kapalı
    gdelt_max_records: int = 25
    # M5.2: House Clerk PTR index ({Year}FD.zip). Default OFF: no request to House until explicitly enabled.
    house_fd_enabled: bool = False
    house_fd_year: int | None = None  # empty = current UTC year
    # M5.3: PTR PDF download + parsing. Separate flag, default OFF (index flag alone never downloads PDFs).
    house_fd_pdf_enabled: bool = False
    house_fd_pdf_max_per_run: int = 10  # capped in code at house_ptr_pdf.HARD_MAX_PER_RUN
    # M9.1: Alpaca Market Data News (Basic). Default OFF; keys only from backend env, sent as request headers.
    alpaca_news_enabled: bool = False
    alpaca_api_key_id: str | None = None
    alpaca_api_secret_key: str | None = None
    alpaca_news_symbols: str = "NVDA,MSFT,AMD,GOOGL,AMZN,AAPL"  # watchlist tickers only
    alpaca_news_max_items: int = 50  # per run; capped in code at alpaca_news.MAX_ITEMS_CAP
    # M10.29: NPR section RSS feeds (original reporting; personal, non-commercial use). Default OFF.
    npr_enabled: bool = False
    npr_feed_keys: str = ""  # empty = all verified feeds (npr_rss.FEEDS)
    npr_max_items: int = 10  # per feed per run; capped in code at 25


settings = Settings()
