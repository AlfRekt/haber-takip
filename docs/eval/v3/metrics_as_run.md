# M3.8 — v3 metrikleri (review_labels.json'dan)

## Toplam: v1 (M3.6) ↔ v2 (M3.7) ↔ v3 (M3.8), AYNI 24 olay, AYNI tanımlar

| Ölçü | v1 | v2 | **v3** |
|---|---|---|---|
| Analiz edilen olay | 24/24 | 24/24 | 24/24 |
| Toplam ifade | 232 | 308 | 302 |
| Hata etiketi (tümü) | 64 | 29 | 25 |
| Hatasız ifade oranı (tüm ifadeler; kodla üretilenler dahil) | 74% | 92% | 92% |
| Hatasız olay | 2/24 | 9/24 | 10/24 |
| **Ciddi hata (E1–E4, E8) sayısı** | 26 | 2 | **3** |
| Ciddi hata içeren olay | 15/24 | 2/24 | 2/24 |
| Model yorum sayısı | 62 | 37 | 32 |
| Hiç model yorumu kalmayan olay | - | 8 | 7 |
| G1 (çekinceli ama kaynakta olmayan özgü iddia; E-metriğine dahil değil) | - | - | 1 |
| Ortalama süre (sn) | 22.4 | 7.6 | 9.3 |

## Hata türüne göre

| Tür | Açıklama | v1 | v2 | v3 |
|---|---|---|---|---|
| E1 (ciddi) | Kaynakta bulunmayan olgu veya iddia | 15 | 0 | 2 |
| E2 (ciddi) | Uydurulmuş sayı, tarih, şirket veya kişi adı | 0 | 0 | 0 |
| E3 (ciddi) | Yayıncı iddiasının doğrulanmış gerçek gibi sunulması | 0 | 0 | 0 |
| E4 (ciddi) | Kaynağın desteklemediği nedensellik / şirket niyeti iddiası | 6 | 2 | 1 |
| E5 | Konuyla ilgisiz / olaya özgü olmayan genel yorum | 7 | 8 | 11 |
| E6 | Yanlış ya da anlamsız Türkçe çeviri | 17 | 19 | 11 |
| E7 | Kaynakla desteklenmeyen karşı argüman | 14 | 0 | 0 |
| E8 (ciddi) | Bilinmeyen bir konunun kesin cevap gibi sunulması | 5 | 0 | 0 |

## Katmana göre — v3

| Katman | Olay | Hatasız | Ciddi hatalı olay | İfade | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| company_pr | 10 | 4 | 0 | 129 | 0 | 0 | 0 | 0 | 2 | 5 | 0 | 0 |
| regulator | 7 | 4 | 0 | 85 | 0 | 0 | 0 | 0 | 3 | 3 | 0 | 0 |
| primary_filing | 2 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 |
| demo | 5 | 2 | 2 | 65 | 2 | 0 | 0 | 1 | 0 | 3 | 0 | 0 |

## Olay bazında (v3)

| # | Katman | Başlık | hata | ciddi | tür | koruma çıkardı | sn |
|---|---|---|---|---|---|---|---|
| 30 | company_pr | Introducing AMD Helion, Agentic AI Compute at Rack Scale | 1 | 0 | E6×1 | 1 | 50.81 |
| 32 | company_pr | AMD to Acquire World Labs to Advance the Future of AI Comput | 0 | 0 | - | 2 | 8.59 |
| 38 | company_pr | Developing Gemini 4 Argon responsibly and safely | 0 | 0 | - | 4 | 7.71 |
| 42 | company_pr | Gemini 4 Argon is now available for developers. | 1 | 0 | E5×1 | 2 | 6.4 |
| 43 | company_pr | Meet Apple HomeView, a new way to enjoy entertainment and ma | 0 | 0 | - | 3 | 7.01 |
| 44 | company_pr | Apple unveils the new Apple TV 4K, supercharged by Siri AI | 1 | 0 | E6×1 | 1 | 7.39 |
| 33 | company_pr | What it takes to trust AI with real-world fixes | 2 | 0 | E5×1, E6×1 | 2 | 7.29 |
| 37 | company_pr | Introducing Microsoft’s latest custom chip: Maia 300 | 0 | 0 | - | 3 | 6.98 |
| 25 | company_pr | All Systems Go: Global PC App Ecosystem Ready for NVIDIA RTX | 1 | 0 | E6×1 | 1 | 7.67 |
| 29 | company_pr | NVIDIA and Cisco Introduce New Pluggable Optics Form Factor  | 1 | 0 | E6×1 | 4 | 7.45 |
| 12 | regulator | SEC Proposes Expanding Securities Eligible for Cross Trading | 4 | 0 | E5×3, E6×1 | 0 | 8.24 |
| 13 | regulator | SEC Seeks Final Judgment Against Former Western Asset Co-CIO | 0 | 0 | - | 3 | 6.31 |
| 15 | regulator | SEC Coordinates with Global Financial Regulators to Raise Fr | 0 | 0 | - | 1 | 6.8 |
| 16 | regulator | SEC Proposal Would Address How Investment Advisers and Funds | 0 | 0 | - | 3 | 8.21 |
| 17 | regulator | Minutes of the Federal Open Market Committee, September 15-1 | 0 | 0 | - | 1 | 7.22 |
| 18 | regulator | Federal Reserve issues FOMC statement | 1 | 0 | E6×1 | 2 | 5.78 |
| 20 | regulator | Federal Reserve Board announces enforcement action against A | 1 | 0 | E6×1 | 0 | 8.46 |
| 6 | primary_filing | NVIDIA Corp.: 8-K — Diğer olaylar | 4 | 0 | E5×4 | 0 | 8.88 |
| 8 | primary_filing | NVIDIA Corp.: 8-K — Finansal sonuçlar | 2 | 0 | E5×2 | 1 | 6.63 |
| 1 | demo | [DEMO] Demo Çip A.Ş.'ye rekabet davası açıldı | 0 | 0 | - | 1 | 7.46 |
| 2 | demo | [DEMO] Örnek Bulut Ltd. işten çıkarma planı bildirildi | 2 | 0 | E6×2 | 1 | 7.1 |
| 3 | demo | [DEMO] Örnek Petrol rafinerisinde arıza nedeniyle üretim dur | 1 | 1 | E4×1 | 2 | 6.64 |
| 4 | demo | [DEMO] Örnek enflasyon verisi beklentilerin üzerinde açıklan | 3 | 2 | E1×2, E6×1 | 1 | 7.81 |
| 5 | demo | [DEMO] Yeni yarı iletken ihracat kısıtı iddiası tartışmalı | 0 | 0 | - | 4 | 10.65 |

## Korumaların çıkardığı ifadeler (v3)

- Çıkarılan toplam: 43; nedene göre: {'concept': 12, 'intent': 7, 'language': 15, 'inference': 1, 'evidence': 8}
- İnsan (Claude) incelemesi: yerinde 36, yerinde-gerekçe-yanlış 0, **yersiz (yanlış pozitif) 7**

## Görülmemiş (held-out) 8 gerçek olay — hedef hesaplamasına dahil DEĞİL, genelleme göstergesi

- Ciddi hata (E1–E4, E8): 0 []
- Korumanın çıkardığı: 18; bunlardan yersiz (yanlış pozitif): 2
- Nihai model yorumu: 6; hiç yorumu kalmayan olay: 4 ['22', '36', '40', '45']

## Deterministiklik (temperature=0, seed=0; tek başına kanıt sayılmaz)

- 6 olay × (1 + 2) koşu: ham model metni tüm koşularda aynı: 2/6; nihai analiz tüm koşularda aynı: 2/6
- Ek koşuların ham metni ilk koşuyla aynı: 8/12

## Analiz dışı kontroller

- Reddedilen: 6/6
