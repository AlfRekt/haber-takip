# M10.65 — Nvidia 10-Q haberlerinin toparlanması

_2026-12-17. Kurul: "Nvidia 10-Q haberlerini toparlayalım". Envanter salt okunur. S283 reddedildi (öneri kapsamında, yedekli). Öneri dışı 9 birleştirme kurul kararıyla UYGULANDI (§7)._

## 1. Veri durumu (önce bunu bilmek gerek)

- Haber kayıtlarında yalnız **başlık** var. Özet ve gövde yok (Finnhub/Yahoo `summary` boş). Gruplama kararları başlık, yayıncı, saat ve URL'ye dayanıyor.
- Yahoo/Finnhub kaynakları `news_aggregated`. Doğrulama kuralı bunları tek kaynak sayar (bağımsızlık bilinmiyor). Bu yüzden birleştirmeler `single_source` durumunu değiştirmiyor.
- **Birincil kaynaklar (SEC EDGAR, DB'de):**
  - #943 — 10-Q, dönem 25 Eki 2026, kabul 2026-12-09 21:41 UTC, `document/periodic_report` ([EDGAR](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm)).
  - #944 — 8-K, rapor tarihi 7 Ara, kabul 9 Ara 21:39 UTC, yönetici/yönetim kurulu değişikliği. 10-Q zincirinin parçası değil, ayrı gelişme.
  - **NT 10-Q (Form 12b-25) DB'de yok.** EDGAR adapter'ı yalnız `8-K, 10-K, 10-Q, 6-K, 20-F` çekiyor (`backend/app/ingestion/sec_edgar.py:27`). 4–5 Ara gecikme haberleri bu yüzden birincil belgeyle doğrulanamıyor. Kurula ayrı soru (§5).

## 2. Zaman çizelgesi ve gelişmeler

Saatler UTC. "Asıl" = korunacak olay.

### G1 — 4 Ara (ABD seans içi): 10-Q'nun gecikeceği haberi, dosyalama öncesi
| # | Tür | Başlık (kısa) | Yayıncı / saat | Puan | Rol |
|---|---|---|---|---|---|
| **577** | event, legal_regulatory | "Reportedly Set To Miss Today's Deadline for a Key Financial Filing…" | Yahoo 19:42 | 43 | **Asıl** (analizi var) |
| 578 | event | "Plunging on Expected Delay of 10-Q Filing. Experts Weigh in" | Yahoo 19:28 | 33.5 | Kopya + fiyat yorumu |
| 576 | event | "Nvidia's Delayed 10-Q Adds to Anxiety" | Yahoo 19:45 | 33.5 | Kopya / yorum |

### G2 — 4 Ara akşamı / 5 Ara: gecikme bildirimi dosyalandı, "material weakness", denetçi güveni
| # | Tür | Başlık (kısa) | Yayıncı / saat | Puan | Rol |
|---|---|---|---|---|---|
| **597** | event | "delays SEC quarterly report as it investigates 'material weaknesses'…" | CBS News 5 Ara 01:33 | 33.5 | **Asıl** (en açıklayıcı başlık) |
| 598 | event, legal_regulatory | "In new SEC filing, Nvidia faults its own bosses as Huang probe continues" | TechCrunch 01:29 | 43 | Aynı bildirim |
| 599 | event | "delays quarterly report in wake of Jensen Huang scandal" (URL: "pwc-audit-no-longer-reliable") | AFR 01:26 | 33.5 | Aynı bildirim |
| 595 | event (3 kaynak; S282 ile #694, zincirle #829) | "misses quarterly filing deadline for first time in 20 years" | Livemint 01:42 | 33.5 | Aynı bildirim |
| 614 | event | "to delay SEC report in wake of Jensen Huang scandal" | Hindu BusinessLine 07:16 | 33.5 | Aynı bildirim (AFR ile neredeyse aynı başlık, muhtemelen aynı ajans: bağımsız doğrulama sayılmamalı) |
| 636 | event | "Q-10 Report Is Late. Here's What You Need to Know." | Yahoo 6 Ara 15:25 | 33.5 | Geç açıklayıcı yazı, yeni bilgi yok |
| 590, 736 | document (commentary/roundup) | "next Enron?", "Stock Market Today, Dec. 7…" | — | 0 | Yorum/özet, dokunulmaz |
| 825 | document (commentary) | "Stocks Fall 5.72% as Delayed 10-Q Flags Material Weaknesses" | Yahoo 8 Ara 17:47 | 0 | Fiyat yazısı (S283 reddedildi, §3) |

### G3 — 7–8 Ara: bazı yöneticiler ek süre istiyor, 9 Ara (Çarşamba) son tarihi
| # | Tür | Başlık (kısa) | Yayıncı / saat | Puan | Rol |
|---|---|---|---|---|---|
| **756** | event | "Some Nvidia directors want more time to submit delayed 10-Q, Semafor reports" | Yahoo 8 Ara 03:27 | 33.5 | **Asıl** (özgün kaynağı adlandırıyor) |
| 762 | event | "10-Q Delay: Some Board Members Reportedly Seek More Time Ahead Of Wednesday Deadline…" | Yahoo 05:26 | 33.5 | Kopya |
| 775 | event | "Faces Wednesday Filing Deadline as Some Directors Push for More Time: Report" | Yahoo 05:51 | 33.5 | Kopya |
| 711 | event | "Huang's odds of exiting… as a key filing deadline looms" | Yahoo 7 Ara | 33.5 | Ayrı konu (tahmin piyasası), dokunulmaz |
| 786, 859 | event | "Stock Has a New Problem…", "10-Q filing risks…" | Yahoo | 33.5 | Yorum. Belgeye çevirme önerilmiyor (kapsam dışı) |
| 846 | event | Piyasa günlük özeti | Yahoo | 33.5 | S284 reddi geçerli, dokunulmaz |
| 827, 877 (→778), 918 | document/merged | Piyasa özetleri | — | — | Dokunulmaz |

### G4 — 9 Ara: 10-Q yayımlandı (birincil: #943)
| # | Tür | Başlık (kısa) | Rol |
|---|---|---|---|
| 943 | document, periodic_report | EDGAR 10-Q | Birincil belge. `periodic_report` kuralı gereği belge. Olaya çevirme önerilmiyor (§4) |
| **970** | event | "Key takeaways from Nvidia's delayed 10-Q SEC filing" (10 Ara) | **Asıl** haber olayı. Tek kayıt, birleştirme yok |
| 902 | event | "Rallies As Investors Brace For 10-Q Report" (9 Ara, dosyalama öncesi) | Fiyat yazısı, ayrı, dokunulmaz |
| 1025 | event | "10-Q With No Retrospective Change, Strong Broadcom Report Soothed…" | Haftalık çok konulu özet, ayrı |
| 1002 (+#1069) | event | "warns of 'material' fines tied to Taiwan chip flows" | 10-Q'daki ayrı bir açıklama (ihracat cezası riski). Ayrı gelişme |
| 990, 1089, 1148, 1018, 952 | document | Neocloud finansmanı / yorum / özet | Dokunulmaz |

## 3. S283 (#597 ↔ #825): **reddedildi**

- #825, M10.60'ta `commentary.stock_price_move` kuralıyla belgeye döndü. Birleştirme ucu `_reviewable` olmadığı için ekranda birleştirilemez (409).
- Birleştirmek için belgeyi olaya geri çevirmek gerekirdi. Gerekçe yok: başlık yüzdelik fiyat hareketi yazısı, G2'ye yeni bilgi eklemiyor. 8 Ara'daki ayrı bir fiyat hareketi olup olmadığı da ayırt edilemiyor.
- Ret geri alınabilir (`/reopen`). Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1065_s283_20261217_164712.db` (`integrity_check` ok). Reddedildiği an `ingest.lock`/`auto_analyze.lock` yoktu. Son durum: 9 `pending` (hiçbiri 10-Q ile ilgili değil: S298–S306 duruşma/NY başsavcı/Lutnick konuları), 156 `rejected`.

## 4. Plan — öneri listesinde OLMAYAN birleştirmeler (kurul onayı gerekli)

| Grup | Korunacak | Taşınacak | Gerekçe |
|---|---|---|---|
| G1 | #577 | #578, #576 | Aynı saat diliminde (19:28–19:45) aynı habere dayanan üç Yahoo başlığı. Dosyalama öncesi, yeni bilgi yok |
| G2 | #597 | #598, #599, #614, #595, #636 | Aynı gecikme bildirimi (01:26–01:42 arası dört yayıncı). #614 ve #636 geç aktarım. Yeni bilgi yok |
| G3 | #756 | #762, #775 | Aynı Semafor haberi, iki saat içinde iki kez yeniden yayımlanmış |

Kuru çalıştırma (DB'nin geçici kopyasında, `docs/review/m1065/m1065_merge.py`): 9 birleştirme, 11 kaynak taşındı, 10 öneri yeniden yönlendirildi, 0 eklendi.
- #577: 43 → 43, 3 kaynak.
- #597: 33.5 → **43** (tür `legal_regulatory`, #598'den), 8 kaynak / 6 yayıncı.
- #756: 33.5 → 33.5, 3 kaynak.
- Hepsi `single_source` kalıyor (toplayıcı kaynaklar tek sayılıyor).

**Önceki reddedilmiş önerilerle çelişki:**
- S250 (#577 ↔ #598, "ayrı gelişmeler") korunuyor: G1 ve G2 ayrı kalıyor. Birleştirmeden sonra bu ret kaydı #577 ↔ #597 olarak yeniden yönlendirilir ve `rejected` kalır. Yeniden açılmıyor.
- S284 (#595 ↔ #846) için de aynısı geçerli: #846 ayrı kalır, ret korunur.
- Hiçbir ret yeniden açılmıyor.

**Geri alınamayan eski durum:** #829 ("Supposed to Submit Its 10-Q by Dec. 9…", G3 konusu) M10.40'ta #694'e, #694 de S282'de #595'e birleşti. Yani G3'e ait bir kaynak (s1855) G2 içinde. Geri alınamaz, not edildi.

**Önerilmeyenler:** #943'ü olaya çevirmek (belge kuralıyla tutarlı, #970 haber olayı var), yorum/fiyat olaylarını (#786, #859, #902) belgeye çevirmek (kapsam dışı, yeni dilim gerekir).

## 5. Haftalık rapora etkisi

- 1–7 Ara haftası: 10-Q zincirinde 9 olay (sıra 7, 9, 91, 113, 116, 118–121) → 2 olay (#577 43, #597 43; ikisi de üst sıralarda).
- 8–14 Ara haftası: #756/#762/#775 (sıra 218–222) → 1 olay. Diğerleri değişmez.
- Varsayılan görünüm (son 7 gün): yalnız #1025. Etkilenmez.

## 6. Kod

- Gruplama kuralında değişiklik önerilmiyor. Kopyaların kaçma nedeni, başlıkların farklı söz dizimiyle aynı olayı anlatması ve gövde metninin olmaması. Kural gevşetilirse yanlış birleşme riski artar (M10.11 ilkesi).
- Ayrı soru: EDGAR'a `NT 10-Q`/`NT 10-K` eklemek (dar değişiklik + test). Geriye dönük olarak 4 Ara bildirimini de getirmesi beklenir (submissions JSON'daki "recent" listesinde ise). Gecikme haberleri böylece birincil belgeyle doğrulanabilir. Kurul onayı olmadan yapılmadı.

## 7. Uygulama (kurul kararı 2026-12-17: "Evet, uygulansın (Önerilen)"; yalnız §4'teki 9 birleştirme)

- Yedek: `HaberTakip-backups/haber_takip_pre_m1065_merge_20261217_165210.db` (`integrity_check` ok). `ingest.lock` ve `auto_analyze.lock` yoktu. Son toplama 16:45'te bitmişti.
- Gerçek DB'nin kopyasında aynı betikle kuru çalıştırma: 9 birleştirme, 11 kaynak, 10 öneri yönlendirmesi, 0 eklenen. §4 ile birebir aynı. Sonra `--apply` çalıştırıldı, sayılar aynı.
- API ile doğrulama (`docs/review/m1065/verify.py`):
  - #577: 43, 3 kaynak. #597: 43, 8 kaynak, `legal_regulatory`. #756: 33.5, 3 kaynak. Hepsi `single_source`.
  - #598/#595 → #597, #762 → #756 adresleri `redirected_from` ile yönleniyor. 9 taşınan olayın hepsi `merged`.
- Retler: S250 (artık #577 ↔ #597), S283 ve S284 (artık #846 ↔ #597) `rejected` kaldı. Öneriler: 9 `pending` / 156 `rejected` (değişmedi).
- Haftalık rapor:
  - 1–7 Ara: 228 → 221 olay. 10-Q zinciri #597 (7.) ve #577 (9.).
  - 8–14 Ara: 238 → 236. #756 220. sırada.
- NT 10-Q/NT 10-K, kurul kararıyla ayrı görev (M10.66).
