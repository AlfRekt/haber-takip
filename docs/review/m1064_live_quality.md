# M10.64: Canlı analiz kalitesi — kör ölçüm

_2026-12-17, CEO + Review Analyst (HABA-109). DB yalnız `mode=ro` okundu. Analiz üretilmedi, `human_labels`'a yazılmadı, kod değişmedi._

## 1. Örneklem

- Analizler: `ollama-15/ctx4096`, `qwen3:8b`, #41–#50, toplam 10 (`created_at` UTC: 15 Ara 21:01 – 17 Ara 09:31).
- **10 analizin 10'u da NVIDIA olayı.** Otomatik analiz bu hafta yalnız NVIDIA haberlerini seçti, bu yüzden sonuç başka sektörlere genellenemez.
- **Korumalı/korumasız ayrımı:** dosya tarihleri güvenilir değil (`strict.py` mtime = commit saati), bu yüzden kayıttaki çıkarma gerekçelerine bakıldı. #41'de yalnız eski kurallar var: **korumasız**. #42–#50'de M10.56 gerekçeleri (`similar`: "önceki bir yorumla büyük ölçüde aynı", `vague`: "yalnız 'etkileyebilir'") var: **korumalı**.
- Kör küme (`docs/review/m1064/blind.py`, toplam 60 öğe):
  - Ekranda gösterilen 39 öğe: 31 yorum + 8 tahmin gerekçesi.
  - Korumaların çıkardığı 21 öğe.
  - Hariç tutulanlar: birebir kopya çıkarmaları (gösterilenin aynısı) ve çıkarılan 2 tahmin (yön ve ufuk kaydı yok).
- Gizlenen bilgiler: analiz kimliği, istem sürümü, gösterildi/çıkarıldı durumu ve alıntı. Alıntı gizlendi, çünkü çıkarılan öğelerin alıntısı kayıtlı değil; gösterilseydi yalnız onlarda "—" görünür ve öğe ele verirdi. Olay sırası ve olay içindeki sıra karışık.
- Kalan sızıntı: çıkarılan yorumların türü kayıtlı olmadığı için hepsi "Çıkarım" diye gösterildi.
- Rubrik: M10.56 A/B/C rubriği aynen (`docs/review/m1064/RUBRIC.md`). İki ek:
  - Tahmin gerekçesindeki kesin dil kusur sayılmadı.
  - Değerlendirici tekrarı ayrı bir sütunda işaretledi. Tekrar kuralını CEO uyguladı (`unblind.py`): gösterilen bir öğe başka bir gösterilen öğenin açık tekrarıysa C, kısmi tekrarıysa en iyi B.

## 2. Sayımlar (değerlendirme gerektirmeyen)

| | Sonuç |
|---|---|
| Boş tahmin | 2/10 (#42, #43) |
| Boş yorum bölümü | 0/10. Ancak 2 analizde ekranda tek yorum kaldı: #43 (yalnız mekanizma), #47 (yalnız olumlu senaryo). |
| Olumsuz senaryo bulunan analiz | 3/10 (#41, #49, #50) |
| Gösterilen çıkarım + senaryo | 16 (lab: 18 olayda 22) |
| Kör değerlendirmede uydurma olgu | 1 (L058: "AB Genel Mahkemesi" kararı "ABD'nin genel mahkemesi" olarak yazılmış, tahmin gerekçesinde) |
| Kör değerlendirmede dil kusuru (C, ölçüt 5) | 7 gösterilen öğe, 5 analizde |

## 3. Sonuçlar (Wilson %95 GA)

| Küme | n | A | B | C |
|---|---|---|---|---|
| **Gösterilen çıkarım + senaryo (lab ile kıyas)** | 16 | 2 (%12; %3–%36) | 11 (%69; %44–%86) | **3 (%19; %7–%43)** |
| — korumalı (#42–#50) | 14 | 2 | 9 | 3 (%21; %8–%48) |
| — korumasız (#41) | 2 | 0 | 2 | 0 |
| Gösterilen diğer yorumlar (why/affected/mechanism) | 15 | 3 (%20) | 7 (%47) | 5 (%33; %15–%58) |
| Gösterilen tahmin gerekçesi | 8 | 1 (%12) | 4 (%50) | 3 (%38; %14–%69) |
| **Gösterilen, tümü** | 39 | 6 (%15; %7–%30) | 22 (%56; %41–%71) | **11 (%28; %17–%44)** |
| Çıkarılanlar (ham not) | 21 | 2 (%10) | 14 (%67) | 5 (%24) |

**Laboratuvarla kıyas:**
- M10.56 (`ollama-15` + korumalar): 22 öğede C %36 (GA %20–%57). Canlı: 16 öğede C %19 (GA %7–%43).
- Aralıklar büyük ölçüde örtüşüyor, yani **fark gösterilemedi**. Canlıdaki oran daha düşük görünüyor ama bu örneklem bir iyileşmeyi kanıtlamaz.
- A oranı aynı düzeyde: lab %14, canlı %12.
- Korumalı/korumasız ayrı oran **anlamsız**: korumasız tarafta 1 analiz ve 2 öğe var.
- Kıyası zayıflatan etkenler:
  - Lab ve canlı farklı olaylardan oluşuyor (canlıda yalnız NVIDIA).
  - Lab değerlendirmesinde yalnız çıkarım ve senaryo notlandı; burada diğer yorumlar da notlandı. Kıyas için aynı alt küme kullanıldı.
  - Değerlendirici yine Review Analyst, ama ayrı bir koşu.

## 4. En sık kusurlar (gösterilen 11 C)

- **Dil (7):**
  - Tamlayanı olmayan cümle: "Nvidia'nın ABD yasalarına uyum sağlama sürecinde zorlanabilir" (L003, L005; #48).
  - Bozuk cümle: "Nvidia'nın finansal etkisini olabilir" (L032), "zafer elde edebilmesi, … artabilir" (L057).
  - Yanlış ek: "Anthropic'e göre artabilir" (L038).
- **Ekonomik yanlış okuma (4):**
  - "Çalıntı çiplerin geri alınması maliyeti artırır" (L014, tahmin).
  - "Anthropic'in çip alması Nvidia'nın üretim kapasitesini artırır" (L040).
  - "Çalınan çiplerin üretimi durmuşsa" (L021).
  - "Nscale, Nvidia'nın bağlı olduğu şirket" (L029, tahmin).
- **Uydurma olgu (1):** L058 (AB → ABD).
- **Açık tekrar (1):** L026 = L023 (#49'da "neden önemli" ile "etkilenen" aynı cümle).
- B'nin en sık nedeni: mekanizma ve yön belirsiz ("mali durumu etkilenebilir", "olumsuz etki olabilir").

Bulgu M10.56 ile aynı: kusurların çoğu 8B modelin Türkçe cümle kurgusunda ve ekonomik muhakemesinde. Sözcük düzeyindeki korumalar bunları yakalamıyor.

## 5. Korumalar: kaçırılanlar ve yanlış çıkarılanlar

- **Kaçırılanlar:** gösterilen 11 C öğesinin hiçbiri `similar`/`vague`/`polarity` korumalarının kapsamında değil (dil kusuru, ekonomik yanlış okuma, ülke karışıklığı).
- **`similar` (5 çıkarma):**
  - 4'ü doğru. Ekrandaki bir öğenin kopyası olanlar: L006 = L007, L036 = L035, L037 ≈ L039. L001 hem L003'ün kopyası hem de C aldı.
  - **1'i yanlış:** L019 (A), "tamamı geri verilmezse mali kaybı artabilir". Bu, ekrandaki olumlu senaryonun (L015) olumsuz aynası; çıkarılınca #47'de olumsuz senaryo kalmadı.
  - Neden (muhtemel): ayna istisnası yalnız iki öğe de `scenario_*` etiketliyse uygulanıyor (`service.py:284`). Model bu cümleyi büyük olasılıkla `inference` diye etiketledi. Çıkarılan öğenin türü kayıtlı olmadığı için bu kesin değil.
- **`vague` (2 çıkarma):** ikisi de B. Rubrikteki "genel" sınıfına uyuyor; koruma beklendiği gibi çalıştı.
- **`polarity`:** canlıda 0 çıkarma. M10.56'da #41'in iki senaryosunun bu korumaya takılacağı belirlenmişti, ama #41 korumalardan önce üretildi. Kör değerlendirici bu iki senaryoya **B** verdi (C değil). Değerlendiriciye göre gönüllü durdurma kararı, kısıtlamalar artarsa isabetli görünür. Koruma bu cümleleri çıkarsaydı, yanlış çıkarılan iki B öğesi olacaktı. Bu, M10.56'daki kör sonuçla da uyumlu: o turda koruma 4 öğe çıkarmıştı (2 B, 2 C).
- **Eski korumalar (M10.53/55, 14 çıkarma):** 10 B, 4 C, 0 A. Yanlış çıkarılan A yok.

## 6. Değerlendirme

- Canlı sonuç laboratuvar sonucuyla **uyumlu**. Gösterilen çıkarım ve senaryolarda kusur %19, lab %36; GA'lar örtüşüyor.
- Bu dar örneklemde korumalar kusurlu öğe eklemedi. Yanlış çıkarma 1 A öğesiyle sınırlı (`similar`).
- Asıl kusur kaynağı (dil ve ekonomik muhakeme) korumaların kapsamı dışında.
- **Tahmin gerekçesi** ilk kez ölçüldü: 8 gerekçeden 3'ü C. Ekrandaki en görünür bölüm olduğu için ayrıca izlenmeli.

## 7. Sınırlar

- 10 analiz, hepsi NVIDIA. Lab ile kıyaslanabilir alt küme 16 öğe; güven aralıkları ±%20'den geniş.
- Tek kör değerlendirici (Review Analyst; insan değil). Makaleler açılmadı.
- Değerlendirici bazı tekrarları işaretlemedi (L006/L007 birebir aynı ama tek yönde işaretlendi). Tekrar kuralı yalnız gösterilen öğeler arasında uygulandı.
- Çıkarılan yorumların türü ve alıntısı kayıtlı değil. Bu yüzden körlükte küçük bir sızıntı var (bkz. §1) ve L019'un nedeni yalnız muhtemel.
