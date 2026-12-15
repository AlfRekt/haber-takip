# Birleştirme önerisi kararları — 2026-12-14 (HABA-80, M10.42, CEO)

Kurul yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03). Kurul bu turu 2026-12-14'te ayrıca istedi: "ayrı bir görev olarak birleştirme önerilerini açalım".

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_review_20261214_212357.db` (sqlite `backup()`, `integrity_check` = ok). Tüm POST işlemlerinden önce alındı.
- Başlangıç: DB'de 154 `pending`, 55 `rejected`. `GET /api/grouping/review` 129 çift gösterdi. Kalan 25 önerinin bir tarafı belge (`kind=document`: #319, #466, #516, #535, #989), bu yüzden ekranda yoklar ve birleştirilemezler. Bu 25 öneriye dokunulmadı: S64, S73, S120–S124, S128–S133, S136–S141, S143, S144, S153–S155, S197.
- Sonuç: 8 birleştirme, 75 ret, ekranda 2 bekleyen (kurula bırakıldı). DB'de: 27 `pending` (2 + dokunulmayan 25), 130 `rejected`. Aradaki 44 öneri, birleştirmeler sırasında uygulama tarafından yeni olaya bağlandı ve tekrarlandığı için kaldırıldı. Bunlar karar sayılarına girmez.
- Haftalık rapor (2026-12-08 – 2026-12-14): 303 → 301 olay. Diğer birleştirmelerin olayları bu haftanın dışında kalıyor.
- Yöntem: Her çift için iki olayın başlığı, tarihi ve yayıncısı tek tek okundu. Kayıtlı özetlerin çoğu yalnız başlık. Kaynak metinleri bu turda açılmadı. Eşik ya da küme düzeyinde karar verilmedi. Retler tek tek `POST /api/grouping/suggestions/{id}/reject` ile verildi, toplu ret ucu kullanılmadı.
- Sıra: Önce 8 birleştirme yapıldı. Sonra liste yeniden çekildi (77 çift) ve retler en son, güncel çiftlere göre verildi.

## Birleştirilenler (8) — geri alınamaz

| Öneri | Olaylar (korunan ← taşınan) | Gerekçe |
|---|---|---|
| S270 | #646 ← #650 | Aynı gün (3 Ara), aynı yayıncı (NPR): Huang'ın Senato komitesindeki ifadesi ve aynı ifadenin özeti. |
| S176 | #828 ← #830 | 4 dk arayla aynı gelişme: DOJ'un Megaspeed'in Nvidia çiplerini Çin'e kaçırdığı iddiası (yeni iddianame). |
| S274 | #883 ← #892 | Aynı gelişme: 2,5 milyar $'lık davanın genişleyen iddianamesi. Biri hisse tepkisini, öteki iddianame ayrıntılarını vurguluyor (HABA-75'teki S91 ile aynı ölçüt). |
| S206 | #246 ← #382 | Aynı gelişmenin önizlemesi: Huang'ın Kongre'de sorgulanacak olması ("to face questioning" / "to appear for questioning"). |
| S203 | #246 ← #296 | Aynı gün, aynı sorgunun önizlemesi (Ars Technica, konular sıralanıyor). |
| S200 | #246 ← #286 | Aynı sorgunun önizlemesi ("faces lawmakers under oath"). 1 Ara 04:26'da yayımlandı; 1 Ara 06:51 tarihli #382'de sorgu hâlâ gelecek zamanda anlatılıyor. |
| S238 | #463 ← #513 | Aynı gelişme: Lutnick'in Senato baskısından sonra ifade vermeyi kabul etmesi. |
| S164 | #802 ← #803 | Aynı gelişme: Tesla–SpaceX birleşmesinin iptali. İkisi de NPR'ın haberi (7 ve 8 Ara). |

Zincir sonucu: #382, #296 ve #286 → #246.

## Kurulun bekletmesiyle M10.40'ta öneriye çevrilen 5 çift

Hiçbiri birleştirilmedi.

| Çift | Karar |
|---|---|
| #154→#130 | Bu turdan önce zaten reddedilmişti (S10, HABA-75). Ekranda yok. Dokunulmadı. |
| #767→#654 (S272) | Ret: farklı kişilerin farklı açıklamaları. |
| #936→#879 (S275) | Kurula bırakıldı (aşağıda). |
| #393→#231 (S214) | Ret: farklı gün, farklı tetikleyici. |
| #647→#221 (S261) | Ret: farklı kişi ve gün. |

## Reddedilenler (75) — geri alınabilir (`POST /api/grouping/suggestions/{id}/reopen`)

Çiftler, ret anındaki (birleştirmeler sonrası güncel) hâlleridir.

| Öneri | Olaylar | Gerekçe |
|---|---|---|
| S125 | #501–#522 | TSMC hisse düşüşü ile Huang'ın ihracat denetimi işbirliği sözleri ayrı gelişmeler. |
| S126 | #446–#530 | Google'ın iki farklı ürün duyurusu. |
| S127 | #530–#533 | Google'ın iki farklı ürün duyurusu. |
| S134 | #413–#563 | DOJ celbi ile Senato duruşmasından bir an (NDTV) ayrı gelişmeler. |
| S135 | #463–#563 | Lutnick'in ifade vermeyi kabulü ile Senato duruşmasından bir an (NDTV) ayrı gelişmeler. |
| S142 | #563–#583 | Senato duruşmasından bir an (NDTV) ile Musk'ın tepkisi ayrı gelişmeler. |
| S145 | #563–#598 | Senato duruşmasından bir an (NDTV) ile Nvidia'nın yeni SEC bildirimi ayrı gelişmeler. |
| S146 | #583–#598 | Musk'ın tepkisi ile Nvidia'nın yeni SEC bildirimi ayrı gelişmeler. |
| S147 | #501–#617 | TSMC hisse düşüşü ile kara listedeki Çinli yapay zekâ firması raporu ayrı gelişmeler. |
| S148 | #522–#617 | Huang'ın ihracat denetimi işbirliği sözleri ile kara listedeki Çinli yapay zekâ firması raporu ayrı gelişmeler. |
| S159 | #577–#668 | Kaçırılan mali rapor tarihi ile Başsavcı'nın Huang'ı savunması ayrı gelişmeler. |
| S160 | #598–#668 | Nvidia'nın yeni SEC bildirimi ile Başsavcı'nın Huang'ı savunması ayrı gelişmeler. |
| S161 | #648–#668 | Temsilciler Meclisi sorgusu: 138 kez 'hatırlamıyorum' ile Başsavcı'nın Huang'ı savunması ayrı gelişmeler. |
| S162 | #668–#768 | Başsavcı'nın Huang'ı savunması ile 2020 Mellanox–Çin anlaşması iddiası ayrı gelişmeler. |
| S163 | #682–#790 | Citi'nin hedef fiyat indirimi ile JD Vance'in açıklaması ayrı gelişmeler. |
| S167 | #668–#828 | Başsavcı'nın Huang'ı savunması ile DOJ Megaspeed iddianamesi (8 Ara) ayrı gelişmeler. |
| S168 | #768–#828 | 2020 Mellanox–Çin anlaşması iddiası ile DOJ Megaspeed iddianamesi (8 Ara) ayrı gelişmeler. |
| S169 | #668–#839 | Başsavcı'nın Huang'ı savunması ile sorguyu yapan avukatın profili ayrı gelişmeler. |
| S170 | #828–#839 | DOJ Megaspeed iddianamesi (8 Ara) ile sorguyu yapan avukatın profili ayrı gelişmeler. |
| S171 | #682–#867 | Citi'nin hedef fiyat indirimi ile uzman yorumu: ihracat denetimlerine baskı ayrı gelişmeler. |
| S172 | #790–#867 | JD Vance'in açıklaması ile uzman yorumu: ihracat denetimlerine baskı ayrı gelişmeler. |
| S174 | #682–#828 | Citi'nin hedef fiyat indirimi ile DOJ Megaspeed iddianamesi (8 Ara) ayrı gelişmeler. |
| S175 | #790–#828 | JD Vance'in açıklaması ile DOJ Megaspeed iddianamesi (8 Ara) ayrı gelişmeler. |
| S177 | #828–#867 | DOJ Megaspeed iddianamesi (8 Ara) ile uzman yorumu: ihracat denetimlerine baskı ayrı gelişmeler. |
| S183 | #682–#940 | Citi'nin hedef fiyat indirimi ile Sam Shao profili ayrı gelişmeler. |
| S184 | #790–#940 | JD Vance'in açıklaması ile Sam Shao profili ayrı gelişmeler. |
| S186 | #867–#940 | Uzman yorumu: ihracat denetimlerine baskı ile Sam Shao profili ayrı gelişmeler. |
| S187 | #828–#940 | DOJ Megaspeed iddianamesi (8 Ara) ile Sam Shao profili ayrı gelişmeler. |
| S189 | #682–#941 | Citi'nin hedef fiyat indirimi ile yeni savunma yasası tasarısı ayrı gelişmeler. |
| S190 | #790–#941 | JD Vance'in açıklaması ile yeni savunma yasası tasarısı ayrı gelişmeler. |
| S192 | #867–#941 | Uzman yorumu: ihracat denetimlerine baskı ile yeni savunma yasası tasarısı ayrı gelişmeler. |
| S193 | #828–#941 | DOJ Megaspeed iddianamesi (8 Ara) ile yeni savunma yasası tasarısı ayrı gelişmeler. |
| S195 | #940–#941 | Sam Shao profili ile yeni savunma yasası tasarısı ayrı gelişmeler. |
| S196 | #828–#1004 | DOJ Megaspeed iddianamesi (8 Ara) ile yeni Kongre sorgusu önizlemesi (10 Ara) ayrı gelişmeler. |
| S198 | #1004–#1092 | Önizleme ile oturum sonrası tepkiler ayrı aşamalar (10 ve 12 Ara). |
| S199 | #1092–#1134 | Kapalı oturum sonrası tepkiler (12 Ara) ile 17 Ara Senato duruşması önizlemesi ayrı gelişmeler. |
| S201 | #246–#293 | Huang'ın Kongre sorgusu önizlemesi (30 Kas–1 Ara) ile çip izleme sıkılaştırması (uyum programı) ayrı gelişmeler. |
| S210 | #246–#391 | Huang'ın Kongre sorgusu önizlemesi (30 Kas–1 Ara) ile Trump'ın Huang'a desteği ayrı gelişmeler. |
| S214 | #231–#393 | Farklı gün, farklı tetikleyici: göreve dönüş (30 Kas) ile CFO onayı (1 Ara). |
| S215 | #246–#413 | Huang'ın Kongre sorgusu önizlemesi (30 Kas–1 Ara) ile DOJ celbi ayrı gelişmeler. |
| S219 | #246–#433 | Huang'ın Kongre sorgusu önizlemesi (30 Kas–1 Ara) ile Lutnick'in ifadeden çekilmesi ayrı gelişmeler. |
| S223 | #246–#463 | Huang'ın Kongre sorgusu önizlemesi (30 Kas–1 Ara) ile Lutnick'in ifade vermeyi kabulü ayrı gelişmeler. |
| S228 | #246–#477 | Sorgu önizlemesi ile Huang'ın ayrı taahhüt açıklaması. |
| S229 | #391–#477 | Trump'ın Huang'a desteği ile Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ayrı gelişmeler. |
| S230 | #413–#477 | DOJ celbi ile Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ayrı gelişmeler. |
| S231 | #433–#477 | Lutnick'in ifadeden çekilmesi ile Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ayrı gelişmeler. |
| S232 | #463–#477 | Lutnick'in ifade vermeyi kabulü ile Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ayrı gelişmeler. |
| S240 | #477–#563 | Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ile Senato duruşmasından bir an (NDTV) ayrı gelişmeler. |
| S242 | #477–#577 | Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ile kaçırılan mali rapor tarihi ayrı gelişmeler. |
| S243 | #463–#577 | Lutnick'in ifade vermeyi kabulü ile kaçırılan mali rapor tarihi ayrı gelişmeler. |
| S244 | #563–#577 | Senato duruşmasından bir an (NDTV) ile kaçırılan mali rapor tarihi ayrı gelişmeler. |
| S245 | #477–#583 | Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ile Musk'ın tepkisi ayrı gelişmeler. |
| S246 | #463–#583 | Lutnick'in ifade vermeyi kabulü ile Musk'ın tepkisi ayrı gelişmeler. |
| S247 | #577–#583 | Kaçırılan mali rapor tarihi ile Musk'ın tepkisi ayrı gelişmeler. |
| S248 | #477–#598 | Huang'ın kaçakçılığı durdurma taahhüdü (duruşma öncesi) ile Nvidia'nın yeni SEC bildirimi ayrı gelişmeler. |
| S249 | #463–#598 | Lutnick'in ifade vermeyi kabulü ile Nvidia'nın yeni SEC bildirimi ayrı gelişmeler. |
| S250 | #577–#598 | Kaçırılan mali rapor tarihi ile Nvidia'nın yeni SEC bildirimi ayrı gelişmeler. |
| S251 | #391–#646 | Trump'ın Huang'a desteği ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S252 | #413–#646 | DOJ celbi ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S253 | #433–#646 | Lutnick'in ifadeden çekilmesi ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S254 | #463–#646 | Lutnick'in ifade vermeyi kabulü ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S255 | #477–#646 | Duruşma öncesi taahhüt ile duruşmanın kendisi ayrı. |
| S258 | #577–#646 | Kaçırılan mali rapor tarihi ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S259 | #583–#646 | Musk'ın tepkisi ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S260 | #598–#646 | Nvidia'nın yeni SEC bildirimi ile Huang'ın Senato ifadesi (3 Ara) ayrı gelişmeler. |
| S261 | #221–#647 | Farklı kişi ve gün: eski milletvekilinin görüş yazısı (29 Kas) ile milletvekillerinin açıklaması (1 Ara). |
| S262 | #563–#648 | Senato duruşması ile Temsilciler Meclisi sorgusu ayrı oturumlar. |
| S263 | #577–#648 | Kaçırılan mali rapor tarihi ile Temsilciler Meclisi sorgusu: 138 kez 'hatırlamıyorum' ayrı gelişmeler. |
| S264 | #583–#648 | Musk'ın tepkisi ile Temsilciler Meclisi sorgusu: 138 kez 'hatırlamıyorum' ayrı gelişmeler. |
| S265 | #598–#648 | Nvidia'nın yeni SEC bildirimi ile Temsilciler Meclisi sorgusu: 138 kez 'hatırlamıyorum' ayrı gelişmeler. |
| S266 | #646–#648 | Senato ifadesi ile Temsilciler Meclisi sorgusu ayrı oturumlar. |
| S272 | #654–#767 | Farklı kişilerin farklı açıklamaları: CIA Direktörü ile Nvidia avukatı. |
| S273 | #768–#883 | 2020 Mellanox–Çin anlaşması iddiası ile DOJ'un 2,5 milyar $ davayı genişletmesi + hisse ayrı gelişmeler. |
| S276 | #883–#1004 | DOJ'un 2,5 milyar $ davayı genişletmesi + hisse ile yeni Kongre sorgusu önizlemesi (10 Ara) ayrı gelişmeler. |
| S278 | #1092–#1120 | Kapalı oturum sonrası tepkiler (12 Ara) ile Megaspeed bağlantılı yöneticiye iddianame (13 Ara) ayrı gelişmeler. |

## Bekleyenler (2) — kurula bırakıldı

| Öneri | Olaylar | Neden emin değilim |
|---|---|---|
| S257 | #563–#646 | İkisi de 3 Ara Senato duruşmasıyla ilgili. Ancak #563 (NDTV Profit) duruşmanın tek bir anını anlatan bir yazı, duruşma haberinin kendisi değil. Birleştirilirse daha eski olan #563 korunur ve olayın başlığı bu yazının başlığı ("...Jensen Huang's Sex Life At Nvidia") olur. |
| S275 | #879–#936 | #936, Nokia–SK Telecom–NVIDIA iş birliğinin basın bülteni. #879 ise aynı gün bu duyuruya dayanan bir hisse yazısı ("NOK Stock Eyes Third Straight Annual Gain"). M10.40 kuru denemesinde "ilgili ama farklı" görülmüştü. Yalnız başlıktan aynı haber olduğu doğrulanamadı. |

### Kurul kararı (2026-12-14): "İkisini birleştir"

Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_S257_S275_20261214_214008.db` (integrity ok). Kararlar uygulamanın birleştirme ucuyla verildi.

| Öneri | Sonuç | Not |
|---|---|---|
| S257 | #646 → #563 birleşti | Aynı duruşma. #563'te 3 kaynak var (NDTV Profit + 2 NPR); doğrulama `single_source` → `corroborated`. Başlık NDTV yazısının başlığı olarak kaldı (bilinen sınırlama). |
| S275 | #936 → #879 birleşti | Aynı duyuru. #879'da 2 kaynak var (Nokia bülteni + hisse yazısı); `single_source` kaldı. Başlık hisse yazısının başlığı olarak kaldı. |

## Gözlem (karar değil)

- #828 (DOJ iddianamesi, 8 Ara) ve #883 (davanın genişlemesi + hisse, 9 Ara) aynı iddianameyi anlatıyor gibi. Aralarında öneri olmadığı için ayrı kaldılar. #1120 (13 Ara, "US indicts Megaspeed-linked executive") da aynı dava olabilir. Bunları bağlamak yeni bir gruplama işi gerektirir ve bu görevin kapsamı dışında.
- #293 (çip izleme sıkılaştırması), HABA-75'te birleştirilen #244 (uyum programı) duyurusunun haberi gibi görünüyor. Bu turda yalnız #246 ile önerisi vardı ve o öneri reddedildi.
