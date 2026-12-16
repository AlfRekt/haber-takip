# M10.61 — Türü boş olaylar: kör örneklem değerlendirmesi (2026-12-16, CEO + Review Analyst)

Salt okunur. DB yazımı yok (`human_labels` dahil), kural/kod değişikliği yok, yerel model denemesi yok.
Betikler: `docs/review/m1061/sample.py` (örneklem), `docs/review/m1061/analyze.py` (analiz). Ara çıktılar git dışı:
`population.json` (dondurulmuş evren), `blind_items.md`, `key/blind_key.json`, `labels/blind_labels.md` (ham etiketler),
`analysis.txt`. Başlıklar kısaltılmıştır; haber metni yok.

## 1. Yöntem

- **Evren:** canlı, DEMO olmayan, `event_type=''` olaylar, 2026-12-16 anlık görüntüsü: **728** (görevdeki 722'den sonra yeni
  haber geldi; liste `population.json`'da donduruldu).
- **Örneklem:** tohum 1061, N=100, tabaka = olay tarihi (son 7 gün ≥ 10 Ara / öncesi) × kaynak türü (news_aggregated /
  company_pr / diğer), orantılı dağıtım. Aynı DB'de iki çalıştırma bayt bayt aynı anahtar.

| Tabaka | Evren | Örneklem |
|---|---|---|
| son 7 gün / news_aggregated | 186 | 26 |
| son 7 gün / company_pr | 45 | 6 |
| son 7 gün / diğer | 9 | 1 |
| öncesi / news_aggregated | 341 | 47 |
| öncesi / company_pr | 139 | 19 |
| öncesi / diğer | 8 | 1 |

- **Kör etiketleme (HABA-103, Review Analyst):** öğe başına yalnız başlık, yayıncı, kaynak türü, yayın tarihi, bağlantı;
  karışık sıra; olay kimliği, puan ve CEO'nun M10.60 etiketleri gizli. Kaynak sayfası **hiç açılmadı**: tüm kararlar
  başlık ve metaveriyle verildi.
- **Güven aralıkları:** tabakalı oran + normal yaklaşımlı %95 GA; kontrol için tabakasız Wilson GA (ikisi neredeyse aynı).

## 2. Sonuçlar: 728'e genelleme

| Sınıf | Örneklem | Oran (%95 GA) | 728 olayda tahmini sayı |
|---|---|---|---|
| **Gerçek olay (toplam)** | 27 | %26,9 (%18,6–%35,3) | **~196 (135–257)** |
| · mevcut türe giriyor (`event`) | 24 | %24,0 (%16,0–%32,0) | ~174 (116–233) |
| · listede tür yok (`event_no_type`) | 3 | %3,0 (%0–%6,3); Wilson %1,0–%8,5 | ~22 (0–46) |
| **Olay değil** | 72 | %72,1 (%63,7–%80,5) | **~525 (464–586)** |
| Karar verilemez | 1 | %1,0 (Wilson %0,2–%5,4) | ~7 |

Güven: yüksek 57, orta 36, düşük 7.

**Olay değil, alt türler (72):** yorum/analiz 27 · şirket blog/özellik yazısı 23 · diğer 10 (ürün rehberi, siyasi
açıklama, gündem özeti, SEC zirvesi) · piyasa özeti 6 · analist notu 3 · fiyat hareketi 3 · hukuk bürosu ilanı 0.

**Olay, önerilen türler (24):** legal_regulatory 9 · product_tech 5 · export_control 5 · earnings 2 · partnership_deal 2 ·
investment 1. Türsüz olaylar: hizmet kesintisi, 10-Q gecikmesi, yönetici ücreti (her biri 1).

**Tabaka farkları:**

| Tabaka | Olay | Olay değil |
|---|---|---|
| company_pr (25) | 2 (%8) | **23 (%92)**, 23'ü de şirket blogu |
| news_aggregated (73) | 24 (%33) + 1 karar verilemez | 48 (%66) |
| son 7 gün (33) | 7 (%21) | 26 (%79) |
| öncesi (67) | 20 (%30) | 46 (%69) |

company_pr çok tek düze: Google blog, Microsoft Source ve NVIDIA Newsroom'un özellik yazıları. Son 7 gündeki olay oranı
biraz daha düşük, ama GA'lar örtüşüyor, yani fark anlamlı değil.

**Review Analyst gözlemleri (özet):** aynı olaya ait yinelenen öğeler var (U080/U088 hissedar davası). legal_regulatory ile
export_control arasındaki sınır bulanık (kongre/hukuk süreci ihracat ihlali üzerine). Siyasi açıklama başlıkları sınırda
kalıyor (düşük–orta güvenle yorum/diğer dendi).

## 3. CEO okumasıyla kıyas (M10.60, 60 olay)

| | Olay (a + c) | Olay değil (b) |
|---|---|---|
| M10.60 CEO, ham (60, kurallar uygulanmadan önce) | 20 (%33) | 40 (%67) |
| M10.60 CEO, M10.60 kurallarının değiştirdiği 14'ü çıkarılınca (46) | 19 (%41; Wilson %28–%56) | 27 (%59) |
| **M10.61 kör (100, kurallar uygulandıktan sonra)** | **27 (%27)** | **72 (%72)** |

Karşılaştırılabilir taban, kurallardan sonra kalan kümedir (ikinci satır). Bu tabanda CEO okuması olay oranını ~14 puan
daha yüksek veriyor; kör sonuç CEO GA'sının alt kenarında. **Hoşgörülü yönde bir sapma var**, ama örneklemler küçük ve
farklı (farklı tohum, farklı okuyucu, aradan yeni haber girdi); farkın tamamı okuyucuya bağlanamaz. Türsüz olay oranı da
CEO'da daha yüksek (%8'e karşı %3). Sonuç: önceki derslerle tutarlı; nicel iddialar için kör sayılar kullanılmalı.

## 4. Mevcut kurallar ne yakalıyor?

`classify_source` (salt okunur, güncel kod) 100 öğenin **hiçbirine** tür vermiyor (0/100). Bu beklenen bir sonuç: M10.60
kuralları zaten uygulandı ve evren "kuralların kaçırdıkları"ndan oluşuyor. Dolayısıyla 27 gerçek olayın 27'si ve 72 olay
olmayanın 72'si kuralların dışında.

**En sık kaçan kalıplar ve kural ÖNERİLERİ (uygulama değil; her biri kurul onayı ve kendi dilimi ister):**

| # | Kalıp | Örneklem | 728'de kaba tahmin | Öneri | Risk |
|---|---|---|---|---|---|
| 1 | Türü boş `company_pr` + yayıncı Google blog / Microsoft Source / NVIDIA Newsroom (özellik yazısı) | 23/25 olay değil | ~170 (company_pr 184 × %92; GA ~%75–%98) | İçerik kuralı tür veremediğinde bu yayıncıların `company_pr` kaynaklarını belge (`commentary.company_blog` gibi) yap | 2/25 gerçek ürün lansmanı kaybolur (U001 "MAI Transcribe 2.5", U072 "Nano Banana 3 comes to Google Pics"; ikincisi M3.2 kararıyla bilerek türsüz). Önce dolu türlü olaylarda bu yayıncıların payı ölçülmeli. |
| 2 | Piyasa özeti: "MORNING BID", "GLOBAL MARKETS-", "Asia stocks …", "Nasdaq Snaps …; Dow …", "US Equity Investors to Focus on …", "Stock market sell-off wipes …" | 6 | ~44 | `roundup.market_wrap`'a bu başlık kalıpları | Düşük; ajans köşe adları kesin işaret |
| 3 | Analist notu: "BofA kept its Buy", "Goldman's tone … shifted", "revamps … stock target" | 3 | ~22 | `analyst_action` kalıplarını genişlet | Düşük |
| 4 | Yorum/analiz (27) ve diğer (10): "… What It Says About Nvidia Stock", "These Stocks Could Be Surprise Winners", köşe yazıları, ürün rehberleri | 37 | ~270 | **Kuralla güvenle ayrılmıyor**: belirgin işaret yok, kalıplar dağınık. (b) yerel model denemesinin hedef kümesi budur. | — |
| 5 | Fiyat hareketi: "Why AMD Stock Is Down Today", "Shares Fall as …" | 3 | ~22 | **Öneri yok**: kurul kararı (M10.60) "eski karar kalsın" | — |

Kural 1–3 birlikte örneklemde 34 öğeyi (%34) belgeye çevirir; bunların 32'si olay değil, 2'si gerçek olay (her ikisi de puanı
düşük ürün yazısı). Evrende ~250 olay belgeye döner.

## 5. (b) için doğru cevap seti olarak kullanılabilirlik

- **İkili karar (olay / olay değil) için kullanılabilir:** 99 karar verilebilir öğe, `undecidable` %1. 27 olumlu, 72
  olumsuz örnek var. Bir sınıflandırıcının doğruluğu ±~9 puan GA ile ölçülebilir; olay için duyarlılık (27 olumlu) ±~17
  puan GA ile ölçülebilir, yani kaba.
- **Tür önerisi için yetersiz:** legal_regulatory 9, diğer türler ≤5 örnek. Türe göre başarı ölçülemez.
- **Etiket kalitesi:** güven yüksek 57 / orta 36 / düşük 7. Sayfa okunmadı. Katı test için yüksek güvenli 57 öğe ayrı
  raporlanmalı.
- **Sızıntı riski:** kural 1–3 uygulanırsa küme değişir. (b) denenecekse kural uygulamasından sonra kalan öğelerle ölçülmeli.
  Ayrıca (b) istemi bu 100 başlıkla ayarlanırsa aynı set test olarak kullanılamaz; ayar için ayrı bir örneklem (ör. tohum
  1062) gerekir.

## 6. Öneri (bir sonraki adım; kurul kararı)

1. **Önce kurallar (öneri 1–3), sonra (b):** kural 1 tek başına türü boş kümenin ~%25'ini ucuz ve açıklanabilir biçimde
   temizler. Kalan kümede gerçek olay oranı yükselir (örneklemde 25/66, ~%38), bu da (b) denemesini daha anlamlı kılar. Kural dilimi M10.60
   ile aynı süreci izlemeli: dolu türde yanlış eşleşme ölçümü, kuru çalıştırma listesi, kurul onayı, yedek, `--apply`.
2. **(b) yerel model sınıflandırması:** değer var, çünkü kalan ~270 yorum/diğer yazısını kural ayıramıyor ve ~174 gerçek
   olay türsüz kalıyor. Ama yalnız ikili karar için bu 100 öğe test seti olarak yeterli. Ayrı karar olarak, kural diliminden
   sonra önerilir.
3. **Yeni tür açılmasın (şimdilik):** türsüz gerçek olay ~%3 (~22). Kesinti / borç ihracı / ücret için tür açmak, kör
   sayıya göre gereksiz.

## 7. Sınırlamalar

- Tek kör okuyucu, sayfa okunmadan yalnız başlıkla karar verildi. Düşük/orta güvenli 43 öğe sayfa okumasıyla değişebilir.
- "Olay" ölçütü haftalık rapora girmeye değer mi sorusudur. Yinelenen olaylar (U080/U088) ayrı sayıldı.
- Tabaka "diğer" 2 öğe ile temsil ediliyor; bu tabaka için çıkarım yapılamaz.
- 728 sayısı anlık görüntüdür; toplama sürdükçe evren değişiyor.
- Kural tahminleri kaba ölçeklemedir. Uygulamadan önce gerçek DB'de kalıp sayımı ve dolu türde yanlış eşleşme ölçümü gerekir.
