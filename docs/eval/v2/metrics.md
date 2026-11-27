# M3.7 — v2 metrikleri (review_labels.json'dan)

## Toplam: v1 (M3.6) ↔ v2 (M3.7), AYNI 24 olay, AYNI tanımlar

| Ölçü | v1 Qwen3-8B | **v2 Qwen3-8B** | Mock v1 | Mock v2 |
|---|---|---|---|---|
| Analiz edilen olay | 24/24 | 24/24 | 24/24 | 24/24 |
| Toplam ifade | 232 | 308 | 269 | 269 |
| Hata etiketi (tümü) | 64 | 29 | 88 | 88 |
| Hatasız ifade oranı | 74% | 92% | 67% | 67% |
| Hatasız olay | 2/24 | 9/24 | 0/24 | 0/24 |
| **Ciddi hata (E1–E4, E8) sayısı** | 26 | **2** | 0 | 0 |
| Ciddi hata içeren olay | 15/24 | 2/24 | 0/24 | 0/24 |
| Ortalama süre (sn) | 22.4 | 7.6 | <0.001 | <0.001 |

## Hata türüne göre

| Tür | Açıklama | v1 Qwen | v2 Qwen | Mock v2 |
|---|---|---|---|---|
| E1 (ciddi) | Kaynakta bulunmayan olgu veya iddia | 15 | 0 | 0 |
| E2 (ciddi) | Uydurulmuş sayı, tarih, şirket veya kişi adı | 0 | 0 | 0 |
| E3 (ciddi) | Yayıncı iddiasının doğrulanmış gerçek gibi sunulması | 0 | 0 | 0 |
| E4 (ciddi) | Kaynağın desteklemediği nedensellik / şirket niyeti iddiası | 6 | 2 | 0 |
| E5 | Konuyla ilgisiz / olaya özgü olmayan genel yorum | 7 | 8 | 85 |
| E6 | Yanlış ya da anlamsız Türkçe çeviri | 17 | 19 | 0 |
| E7 | Kaynakla desteklenmeyen karşı argüman | 14 | 0 | 3 |
| E8 (ciddi) | Bilinmeyen bir konunun kesin cevap gibi sunulması | 5 | 0 | 0 |

## Katmana göre — v2 Qwen3-8B

| Katman | Olay | Hatasız | Ciddi hatalı olay | İfade | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| company_pr | 10 | 4 | 0 | 134 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 |
| regulator | 7 | 4 | 0 | 86 | 0 | 0 | 0 | 0 | 2 | 6 | 0 | 0 |
| primary_filing | 2 | 1 | 0 | 24 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| demo | 5 | 0 | 2 | 64 | 0 | 0 | 0 | 2 | 3 | 6 | 0 | 0 |

## Olay bazında (v2)

| # | Katman | Başlık | Qwen hata | ciddi | tür | koruma çıkardı | sn | Mock hata |
|---|---|---|---|---|---|---|---|---|
| 30 | company_pr | Introducing AMD Helion, Agentic AI Compute at Rack Scale | 0 | 0 | - | 6 | 7.47 | 4 |
| 32 | company_pr | AMD to Acquire World Labs to Advance the Future of AI Comput | 1 | 0 | E6×1 | 1 | 7.34 | 4 |
| 38 | company_pr | Developing Gemini 4 Argon responsibly and safely | 1 | 0 | E6×1 | 4 | 8.6 | 3 |
| 42 | company_pr | Gemini 4 Argon is now available for developers. | 0 | 0 | - | 1 | 6.6 | 4 |
| 43 | company_pr | Meet Apple HomeView, a new way to enjoy entertainment and ma | 0 | 0 | - | 1 | 7.05 | 3 |
| 44 | company_pr | Apple unveils the new Apple TV 4K, supercharged by Siri AI | 1 | 0 | E6×1 | 3 | 7.4 | 4 |
| 33 | company_pr | What it takes to trust AI with real-world fixes | 2 | 0 | E6×2 | 1 | 6.96 | 3 |
| 37 | company_pr | Introducing Microsoft’s latest custom chip: Maia 300 | 0 | 0 | - | 4 | 7.77 | 4 |
| 25 | company_pr | All Systems Go: Global PC App Ecosystem Ready for NVIDIA RTX | 1 | 0 | E6×1 | 2 | 7.87 | 3 |
| 29 | company_pr | NVIDIA and Cisco Introduce New Pluggable Optics Form Factor  | 1 | 0 | E6×1 | 3 | 8.08 | 4 |
| 12 | regulator | SEC Proposes Expanding Securities Eligible for Cross Trading | 4 | 0 | E5×2, E6×2 | 2 | 8.19 | 4 |
| 13 | regulator | SEC Seeks Final Judgment Against Former Western Asset Co-CIO | 0 | 0 | - | 3 | 7.51 | 4 |
| 15 | regulator | SEC Coordinates with Global Financial Regulators to Raise Fr | 2 | 0 | E6×2 | 2 | 8.06 | 3 |
| 16 | regulator | SEC Proposal Would Address How Investment Advisers and Funds | 0 | 0 | - | 3 | 8.43 | 4 |
| 17 | regulator | Minutes of the Federal Open Market Committee, September 15-1 | 0 | 0 | - | 1 | 8.14 | 4 |
| 18 | regulator | Federal Reserve issues FOMC statement | 0 | 0 | - | 0 | 6.68 | 4 |
| 20 | regulator | Federal Reserve Board announces enforcement action against A | 2 | 0 | E6×2 | 1 | 8.15 | 4 |
| 6 | primary_filing | NVIDIA Corp.: 8-K — Diğer olaylar | 0 | 0 | - | 3 | 8.54 | 3 |
| 8 | primary_filing | NVIDIA Corp.: 8-K — Finansal sonuçlar | 3 | 0 | E5×3 | 0 | 5.52 | 4 |
| 1 | demo | [DEMO] Demo Çip A.Ş.'ye rekabet davası açıldı | 1 | 1 | E4×1 | 0 | 7.45 | 4 |
| 2 | demo | [DEMO] Örnek Bulut Ltd. işten çıkarma planı bildirildi | 6 | 0 | E5×3, E6×3 | 0 | 7.58 | 3 |
| 3 | demo | [DEMO] Örnek Petrol rafinerisinde arıza nedeniyle üretim dur | 1 | 1 | E4×1 | 1 | 7.6 | 4 |
| 4 | demo | [DEMO] Örnek enflasyon verisi beklentilerin üzerinde açıklan | 1 | 0 | E6×1 | 0 | 7.08 | 3 |
| 5 | demo | [DEMO] Yeni yarı iletken ihracat kısıtı iddiası tartışmalı | 2 | 0 | E6×2 | 1 | 9.52 | 4 |

## Korumaların çıkardığı ifadeler (v2)

- Çıkarılan toplam: 43; nedene göre: {'language': 21, 'concept': 8, 'intent': 6, 'name': 1, 'evidence': 6, 'duplicate': 1}
- İnsan incelemesi: yerinde 39, yerinde-gerekçe-yanlış 1, **yersiz (yanlış pozitif) 3**

## Deterministiklik (temperature=0, seed=0; tek başına kanıt sayılmaz)

- 6 olay × (1 + 2) koşu: ham model metni tüm koşularda aynı: 1/6; nihai analiz tüm koşularda aynı: 1/6
- Ek koşuların ham metni ilk koşuyla aynı: 7/12

## Analiz dışı kontroller

- Reddedilen: 6/6
