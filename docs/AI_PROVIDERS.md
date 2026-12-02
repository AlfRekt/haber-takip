# Gerçek AI sağlayıcısı hazırlığı (M3.4)

_2026-10-15. **Harici (3. taraf) AI sağlayıcısı bağlı DEĞİL**, ücretli çağrı yapılmadı, anahtar istenmedi. M3.5'te **yerel model (Ollama + Qwen3-8B)** bağlandı (aşağıdaki §5). Bu belge karar içindir; hukuki görüş değildir._

## 1. Gerçek sağlayıcı eklemek için gereken minimum değişiklik

Mimari bunu zaten karşılıyor (`backend/app/analysis/`). Yeni sağlayıcı için **yalnızca** şunlar gerekir:

1. `backend/app/analysis/providers/<ad>.py`: `AnalysisProvider` arayüzünü uygulayan sınıf — `name`, `model`, `prompt_version`, `is_demo = False`, `external = True` (veri makineden çıkıyorsa), `secrets = (api_anahtarı,)` ve `analyze(AnalysisInput) -> AnalysisContent` (sağlayıcının yapılandırılmış/JSON-şema çıktısı ile). HTTP/SDK hataları `analysis/errors.py` sınıflarına çevrilmeli (`ProviderQuotaExceeded`, `ProviderAuthFailed`, `ProviderUnavailable`, `InvalidProviderOutput`); **otomatik yeniden deneme yok**.
2. `config.py`: `<AD>_API_KEY` (yalnızca `backend/.env`; `.env.example`'a boş yer tutucu).
3. `routers/analysis.py`: `PROVIDERS` sözlüğüne kayıt (başka hiçbir yer değişmez).
4. `permissions.py`: hangi kaynakların bu sağlayıcıya gönderilebileceği (bkz. §3) — **kod değişikliği değil kanıt gerektirir**.
5. Testler: sahte HTTP taşıyıcısıyla (ağ yok) hata/kota/şema/maskeleme senaryoları (örnekler `tests/test_analysis_m34.py`).

Değişmeyenler (zaten hazır): şema, kaynak takma adları (`S1…`), **kaynak denetimi** (`ground`: kaynaksız ifade çıkarılır), kesin tahmin reddi, düşük güven kuralı, önbellek/sürüm/bayat tespiti, hata sınıflandırması ve maskeleme, DEMO ↔ gerçek etiketi, arayüz.
Sağlayıcıya giden girdi: **yalnızca** olay üst verisi + kaynakların başlık/URL/yayıncı/tür/tarih'i (+ sistem notu). Haber gövdesi/özet **hiç yoktur** (zaten saklanmıyor).

## 2. Sağlayıcı karşılaştırması

**Yöntem ve sınırlar:** aşağıdaki bilgiler 2026-10-15'te web aramasının özetlerinden alındı; resmî sayfaların **tamamı okunmadı**, bu yüzden "özet" etiketlidir ve karar öncesi resmî sayfadan teyit edilmelidir. **Fiyatlar okunmadı** (değişkendir; token başına ücretlendirme, güncel fiyat sayfası kontrol edilmeli). **Çıkar çatışması notu:** bu aracı geliştiren Claude, Anthropic'in modelidir; Anthropic satırını başkalarıyla aynı kanıt düzeyinde değerlendirin.

| Ölçüt | Anthropic API | OpenAI API | Google Gemini API (ücretli) | Yerel model (ör. Ollama) |
|---|---|---|---|---|
| **Eğitimde kullanım** | Saklanması gereken özelliklerde bile saklanan veri, açık izin olmadan eğitimde kullanılmaz (doküman özeti) | API verisi varsayılan olarak eğitimde kullanılmaz (resmî doküman özeti) | **Ücretli** katmanda istemler/yanıtlar ürün geliştirmede kullanılmaz; **ücretsiz** katmanda kullanılır ve insanlar inceleyebilir (şartlar özeti). Faturalı bir Cloud projesi gerekir | Veri makineden çıkmaz |
| **Saklama** | Varsayılan saklama süresi **resmî sayfadan teyit edilemedi** (bir haber 30 gün diyor; tek kaynak, doğrulanmadı). Sıfır veri saklama (ZDR) onaya bağlı, kuruluş bazında | Kötüye kullanım izleme günlükleri **en çok 30 gün**; ZDR/Modified Abuse Monitoring onaya bağlı | İstemler/yanıtlar yalnızca kötüye kullanım tespiti için sınırlı süre günlüklenebilir | Yok |
| **Türkiye'den erişim** | **Türkiye desteklenen ülkeler listesinde** (Supported Regions Policy). Fiziksel olarak desteklenmeyen bölgedeki kullanım ve belirli şirket yapıları hariç | Bu turda **doğrulanmadı** | Bu turda **doğrulanmadı** | Uygulanamaz |
| **Kaynak içeriğinin 3. tarafa aktarımı** | Evet (başlık/URL/yayıncı/tarih) | Evet | Evet | **Hayır** |
| **Anahtar güvenliği** | `.env`, yalnızca backend, loglarda maskeli | aynı | aynı | Anahtar yok |
| **Maliyet** | Okunmadı | Okunmadı | Okunmadı | Donanım/enerji; API ücreti yok |
| **Kalite/Türkçe** | Bu turda ölçülmedi | ölçülmedi | ölçülmedi | Model büyüklüğüne bağlı; yapılandırılmış çıktı güvenilirliği daha düşük olabilir |

**Öneri (karar sizde):**
1. **Önce yerel/ücretsiz yol:** kaynak izinleri doğrulanana kadar harici sağlayıcıya hiçbir kaynak gidemez (§3). Bu yüzden harici sağlayıcı seçmek **şu an pratikte işe yaramaz** — gönderilecek onaylı kaynak yok. Yerel model (kaynaklar makineden çıkmadığı için) bu engeli taşımaz; kalite/yapılandırılmış çıktı uyumu önce küçük bir deneyle ölçülmelidir.
2. Harici sağlayıcı için: **ücretli/ticari API katmanı** (eğitimde kullanım dışı + sınırlı saklama), Türkiye erişimi doğrulanmış olan, ve ZDR gerekmiyorsa varsayılan saklama süresi yazılı olan bir sağlayıcı. Ücretsiz katmanlar (eğitimde kullanım riski) **kullanılmamalı**.
3. Bütçe üst sınırı ve istek başına token sınırı belirleyin; önbellek sayesinde aynı girdi için tekrar ücret ödenmez.

## 3. Kaynak → AI girdisi izin kontrolü

`backend/app/analysis/permissions.py` — kaynak sağlayıcı başına kayıt: `external_ai` ∈ `verified | unverified | prohibited`, `evidence_url`, `verified_on`, `scope`, `local_ok`.

| Durum | Yerel işleme (mock/yerel model) | Harici AI sağlayıcısı |
|---|---|---|
| `verified` + kanıt URL'si + tarih | evet | **evet**, yalnızca `ANALYSIS_EXTERNAL_ENABLED=true` ise |
| `unverified` | evet | **hayır** |
| `prohibited` | evet (`local_ok`) | **hayır** |
| kayıt yok (bilinmeyen sağlayıcı) | hayır | hayır |
| demo/seed | evet | evet (kurgusal) |

**Güncel durum:** `finnhub` = `prohibited` (ToS, 2026-10-15: veri **veya türev sonuçlar** Finnhub'ın yazılı onayı olmadan hiçbir 3. tarafla paylaşılamaz; harici AI sağlayıcısı 3. taraftır). Diğer tüm sağlayıcılar = `unverified`. **`gnews` (M4, 2026-11-17) = `unverified`, `local_ok=True`:** GNews şartları (2026-10-18 sürümü, 2026-11-17'de okundu) ücretsiz planı kişisel/ticari olmayan kullanım olarak tanımlar, ancak **yerel AI ile işlemeyi ayrıca ve açıkça ele almaz**. Bu yüzden `local_ok=True` **hukuki olarak doğrulanmış bir izin değildir**; uygulamanın yalnızca kişisel ve yerel kullanım (veri makineden çıkmaz) için benimsediği bir **politika yorumudur**. GNews yalnızca kişisel **yerel** analiz girdisi olabilir; harici AI için izin doğrulanmadı ve GNews harici AI'ye açılmadı. GNews bir toplayıcıdır (`news_aggregated`) ve bağımsız teyit sayılmaz; `GNEWS_ENABLED` varsayılanı `false`. **Yani şu an hiçbir kaynak harici AI'ye gönderilemez.**

### Bir `.env` bayrağı hukuki izin değildir
- `ANALYSIS_EXTERNAL_ENABLED=true` yalnızca **ikinci bir kilit**dir (yanlışlıkla harici çağrıyı önler). Bir kaynağın şartlarının AI/3. taraf kullanımına izin verdiği anlamına **gelmez**.
- Eski `*_AI_USE_CONFIRMED` bayrakları bu yüzden **kaldırıldı**: denetlenemez, sürüm kontrolünde iz bırakmaz, sorumluluğu belirsizleştirir.
- İzin, sürüm kontrolündeki kayıtta **kanıt URL'si + doğrulama tarihi + kapsam** ile tutulur; "verified" kaydı kanıtsızsa testler ve çalışma anı kontrolü reddeder.
- Bu kayıt **hukuki onay yerine geçmez**; yalnızca "şartları kim, ne zaman, nereden okudu" izini ve teknik bir güvenlik ağı sağlar.

### Bir kaynağı `verified` yapma kontrol listesi
1. Sağlayıcının güncel kullanım şartlarını/lisansını tarayıcıda tam okuyun; **AI/ML, türev veri, 3. taraflarla paylaşım, saklama** maddelerini bulun.
2. Madde açıkça izin veriyorsa (veya yazılı onay aldıysanız) `evidence_url` (izni gösteren sayfa/yazışma kaydı) ve `verified_on` yazın; kapsamı (`scope`) daraltın.
3. Seçilen **AI sağlayıcısının** girdi saklama/eğitim politikasını kaynak şartlarıyla birlikte değerlendirin (kaynak şartı 3. tarafa aktarımı yasaklıyorsa hiçbir AI sağlayıcısı uygun olmaz).
4. Değişikliği ayrı bir commit olarak gözden geçirtin; `PROJECT_STATUS.md`'ye yazın.
5. Şartlar değişirse kaydı `unverified`'a düşürün.

## 4. Değişmeyen güvenceler (gerçek sağlayıcıda da geçerli)
- Kaynaksız olgu/iddia/yorum/karşı argüman **çıkarılır** (sağlayıcı çıktısına güvenilmez); `unknowns`'a taşınır.
- **Yorumlarda** kesin fiyat tahmini şema düzeyinde reddedilir; güven yalnızca düşük/orta; bağımsız teyit yoksa düşük.
- **M10.0 — `prediction` bölümü (şema 4, `ollama-8`, `mock-2`):** kesin yön tahmini yalnızca bu ayrı bölümde verilir. Öğe: `ticker_or_entity`, `direction` (yalnız `up`/`down`), `horizon` (`1 hafta`/`1 ay`/`3 ay`), `rationale` (1–3 cümle), `evidence_refs` (≥1, hepsi geçerli S#), `strongest_counter` (1 cümle), `generic` (DEMO şablonu). Olasılık yüzdesi yok. Öğe kalmazsa `unknown` = "Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi".
- **M10.1 — `ollama-9`:** `prediction.items` JSON şemasında `minItems: 1`; istem her analizde 1–2 kesin yön ister (zayıf/çelişen kaynakta da tek yön, zayıflık `strongest_counter`'da) ve gerekçe/karşı argümanda girdide olmayan ad yasak. Neden: `ollama-8` ile #327 canlı denemesinde model boş liste döndürdü. Korumalar değişmedi; elenirse `unknown` yine gösterilir.
- **M10.2 — `ollama-10`:** tahmin AYRI bir Ollama çağrısında üretilir (`PREDICTION_SYSTEM` + `prediction_schema`, `minItems: 1`); ana analiz şeması artık `prediction` içermez. Bir analiz = 2 yerel çağrı. Tahmin adımı başarısız olursa analiz korunur, `prediction.unknown` = "Tahmin adımı başarısız oldu (…)". Girdiye `event_type` eklendi. Ölçüm aracı `backend/scripts/eval_prediction.py` (DB'ye yazmaz), sonuçlar `docs/eval/m102/`.
- **M10.3 — `ollama-11`, yayıncı özeti:** `permissions.SourcePermission.local_excerpt_key` tanımlı kaynakların (yalnız `alpaca`: `summary_excerpt`, ≤280 karakter) özeti `SourceRef.excerpt` ile YALNIZ yerel modele verilir; harici sağlayıcıda okunmaz. Korumalar özeti o kaynağın metni sayar. Önbellek anahtarına yalnız özet varken eklenir. Alpaca verisi içeren ölçüm çıktıları git'e girmez.
- **M10.4 — `ollama-12`, tahmin kalite denetimi:** `predcheck.prediction_problem` gerçek model tahmininin gerekçesinde yönle çelişki, Türkçe karşılığı olan İngilizce yer adı ve kalıp mekanizma listesi arar; yakalanan tahmin gösterilmez (`code: quality`). Mock denetlenmez. Ölçüm: `scripts/eval_prediction.py` + `scripts/reground_predictions.py`.
- **M10.7 — varsayılan sağlayıcı:** bu bilgisayardaki `backend/.env` `ANALYSIS_PROVIDER=ollama` (kurul kararı); `.env.example` `mock`. Ollama modeli görmüyorsa kayıtlı analiz yine okunur, üretim pasif kalır.
  - Tahminde GEVŞEYEN denetimler: çekince (`HEDGE_RE`, `unhedged`), kesin çıkarım fiili, niyet/neden-sonuç, alıntı zorunluluğu, `_no_certainty` yasağı.
  - Tahminde DE GEÇERLİ olanlar: geçersiz/eksik atıf → öğe kaydedilmez; kaynakta olmayan sayı, özel isim, kavram (atıf yapılan kaynağa karşı), gövde iddiası, dil denetimi, kaynakta geçmeyen varlık/sembol → öğe kaydedilmez ve `unknowns`'a yazılır. Aynı varlık için ikinci tahmin gösterilmez.
  - Mock (DEMO): olay türü tonu (frontend `labels.ts` `EVENT_TYPE_TONES` karşılığı `mock.NEGATIVE_TYPES`/`POSITIVE_TYPES`, eşitlik testle denetlenir) olumsuz → `down`, olumlu → `up`; diğer türler → öğe yok, "[ŞABLON] tür belirsiz, yön üretilmedi.".
  - Ollama: şemaya uymayan tahmin öğesi analizi düşürmez, yalnızca o öğe atlanır (sessizce; `unknowns`'a yazılmaz). Kaynaklar çelişiyorsa istem boş liste ister (kodla zorlanmaz).
  - Eski (şema 3) önbellek kayıtları okunur (`prediction: null`) ve "güncel değil" görünür; yeniden üretim yalnız kullanıcı isteğiyle.
  - `Interpretation.confidence` "high" almadı ve `compose.DIRECTIONS` yalnız `change` kaldı: kesin yön yorum katmanına sızmasın diye.
- Yayıncı iddiaları `verified=false`; sistem notları yayıncıya atfedilmez.
- DEMO (mock) ve gerçek sağlayıcı çıktıları ayrı önbellek satırları, ayrı etiket (DEMO rozeti ↔ "Yapay zekâ: sağlayıcı" bandı, gönderilen veri açıklaması).
- Başarısız çağrı önbelleğe yazılmaz; hata mesajı ve loglar API anahtarından arındırılır.

Kaynaklar (arama özetleri, resmî sayfalar tam okunmadı): Anthropic API ve veri saklama dokümanı (platform.claude.com/docs/en/build-with-claude/api-and-data-retention), Supported Regions Policy (anthropic.com/legal/supported-regions), OpenAI "Your data" rehberi (developers.openai.com/api/docs/guides/your-data), Gemini API Additional Terms (ai.google.dev/terms).


## 5. Yerel model: Ollama + Qwen3-8B (M3.5, uygulandı)

| Konu | Durum |
|---|---|
| Çalışma ortamı | Ollama 0.40.4 (Windows, resmî `OllamaSetup.exe`, imza doğrulandı); modeller `D:\OllamaModels` |
| Model / lisans | `qwen3:8b`, Q4_K_M, 5,2 GB, **Apache-2.0** (Ollama sayfası + Hugging Face) |
| GPU | RX 6700 XT, **Vulkan** (ROCm yolu "AMD sürücüsü eski" uyarısıyla kapalı); log: `library=Vulkan`, 12 GiB; `ollama ps` %100 GPU; 48–62 token/sn |
| Veri | Yalnızca 127.0.0.1; başlık/yayıncı/tür/tarih; gövde yok; üçüncü tarafa gönderim yok → `external=False` |
| Kaynak izni | Yerel işlemede `prohibited` olmayan her sağlayıcı (Finnhub dahil: ToS yalnızca 3. taraf paylaşımını yasaklar); harici sağlayıcıya hâlâ hiçbir kaynak gidemez |
| Kalite | Orta: Türkçe anlaşılır ama kusurlu; yorumlar genel; istem tek başına yetmedi, korumalar gerekti (aşağısı) |

**Modelin yapabildiği/yapamadığı:** başlıktan iddia, genel yorum, karşı argüman ve bilinmeyen çıkarır. Başlıkta olmayan hiçbir şeyi bilemez; ama eğitim verisinden "bildiği" şeyleri ekleyebilir (örn. cihaz adları). Bu yüzden: **olgular koddan** üretilir; kaynakta olmayan **sayı** içeren her ifade çıkarılır; kaynakta olmayan **özel isim** olgu/iddiada çıkarılır, yorum/karşı argümanda işaretlenir ve güven düşer; **çekincesiz kesin yargı** yorumlardan çıkarılır; kesin fiyat tahmini şema düzeyinde reddedilir. Hepsi sezgiseldir (Türkçe kalıplara ve yazım biçimine dayanır): "üç milyar" gibi yazıyla sayı veya küçük harfli özel isim yakalanmaz.

**Riskler:** Vulkan yolu Ollama'da deneysel/yeni; GPU belleği dar (model yüklüyken başka uygulamalarla ~10,7/12 GiB) → bağlam artırılmadı, oyun açıkken çakışabilir; Windows yeniden başlatma sonrası otomatik başlatma doğrulanmadı; tek model/tek istem ölçüldü (altın küme yok); çıktı sürümler arası birebir tekrarlanmayabilir; kullanıcı arayüzünde bir analiz ~8–20 sn bloklar (tek kullanıcı varsayımı).

**Ayarlar (`backend/.env`):** `ANALYSIS_PROVIDER` (varsayılan `mock`), `OLLAMA_BASE_URL` (yalnızca `http://127.0.0.1:<port>`), `OLLAMA_MODEL`, `OLLAMA_NUM_CTX` (4096), `OLLAMA_NUM_PREDICT`, `OLLAMA_TIMEOUT_SECONDS`. Model adı veya bağlam değişirse önbellek anahtarı değişir (eski analiz bayatlar).


### 5.1 Kalite değerlendirmesi (M3.6)
24 gerçek/DEMO olayda Qwen3-8B ölçüldü (`docs/eval/M3.6_report.md`): olgu ve kaynak-iddiası katmanları 0 hata; ciddi içerik hatası içermeyen olay yalnızca %38 (15/24 olayda en az bir E1–E4/E8 hatası); Türkçe finans terimi çevirileri zayıf; ham çıktı `temperature=0, seed=0` ile bile tekrarlanabilir değil (1/6). Karar: **taslak yorum yardımcısı olarak koşullu yeterli; güvenilir analiz ve haftalık rapor için yeterli değil.** İnceleme Claude tarafından yapıldı, bağımsız insan incelemesi değildir.

### 5.2 Düzeltmeler ve yeniden ölçüm (M3.7)
Model artık yalnızca yorum (kaynaktan doğrulanmış alıntıyla) ve izleme maddeleri yazar; olgu/kaynak iddiası/bilinmeyen/karşı argüman kodla üretilir. Aynı 24 olayda ciddi hata 26→2 (`docs/eval/v2/M3.7_report.md`); **dayanaksız nedensellik/niyet hedefi (0) karşılanmadı** (2 DEMO olayda), Türkçe kalitesi iyileşmedi, yorum sayısı %40 azaldı, çıktı tekrarlanabilir değil. Karar: **yalnızca taslak yardımcısı**; haftalık rapora bağlanmaz. Korumalar kalıp tabanlıdır; anlamsal sıçramaları yakalayamaz. Bağımsız insan incelemesi hâlâ yok.

### 5.3 Koruma iyileştirmeleri (M3.8)
Her model yorumu, alıntının geçtiği kaynağa (`evidence_ref`) bağlıdır; kavram/hukuki süreç/kesin fiil/amaç/neden denetimleri o kaynağın metnine karşı yapılır. Kalan yorumlar `speculative` işaretlidir ve analiz «haber gövdesi yok» uyarısı taşır. Bilinmeyen terimde İngilizce terim korunur; bilinen yanlış çeviriler engellenir. Ölçüm (TP/FN/FP, koruma ailesi bazında): `docs/eval/v3/guard_report.md`. İlk geçişte ciddi hata 3 (hedef 0 karşılanmadı); düzeltmeli korumada 0 ama bağımsız değil. Koruma sözcük/kalıp tabanlıdır; yeni uydurma türleri ancak görüldükten sonra yakalanır. Karar değişmedi: yalnızca taslak yardımcısı.

### 5.4 Ollama model konumu (M3.8 teşhisi)
Tepsi uygulaması `D:\OllamaModels` yerine `C:\Users\Alf\.ollama\models` kullanır: uygulamanın ayar veritabanındaki `models` değeri kullanıcı ortam değişkenini geçersiz kılar. `D:\OllamaModels` bütündür (boyutlar ve ana blob SHA-256 doğrulandı). Önerilen (onay bekleyen) çözüm: Ollama → Settings → Model location = `D:\OllamaModels`. Değerlendirme betikleri bu yüzden `OLLAMA_MODELS=D:\OllamaModels` ile ayrı bir `ollama serve` (127.0.0.1:11435, `OLLAMA_BASE_URL`) kullanır.
