# Birleştirme önerisi kararları — 2026-12-15 (HABA-85, M10.46, CEO)

Kurul yetkisi: "merge kısmını CEO'nun takdirine bırakıyorum" (2026-12-03). Bu tur için kurulun sözleri (2026-12-15): "ayrıca bu görevlerin hepsini CEO'ya ver o yapsın. predictions kontrolü review ve merges kısmını da".

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_merge_review_20261215_143753.db` (sqlite `backup()`, `integrity_check` = ok). POST işleminden önce alındı.
- Başlangıç (yeniden ölçüldü): DB'de 23 `pending`, 123 `rejected`. `GET /api/grouping/review` yalnız 1 çift gösterdi (S279). Kalan 22 önerinin bir tarafı belge (`kind=document`).
  - Görev metnindeki "22 pending, ekranda bir kısmı" rakamı eskiydi. M10.42 kaydındaki "25 belge taraflı öneri" de artık 22: S153, S154, S155 DB'de yok (M10.42'deki S257/S275 birleştirmelerinde uygulama tarafından kaldırılmış olmalı). M10.42 kaydı "130 rejected" diyor, bugün 123. Fark, S257/S275 birleştirmesinde uygulamanın sildiği 10 tekrar öneriden geliyor (#646'ya bağlı; aynı çift ve durum #563'te zaten kayıtlıydı). Kayıp ret yok (`docs/PROJECT_STATUS.md`, M10.42 bölümü; kurul notu 2026-12-15).
- Sonuç: 1 birleştirme, 0 ret. Ekranda bekleyen çift kalmadı. DB'de: 22 `pending` (tümü belge taraflı), 123 `rejected`.
- Haftalık rapor (2026-12-09 – 2026-12-15): 253 → 252 olay.
- #828, #883, #1120'yi içeren bekleyen öneri yoktu (M10.45'e dokunulmadı).

## Birleştirilenler (1) — geri alınamaz

| Öneri | Olaylar (korunan ← taşınan) | Gerekçe |
|---|---|---|
| S279 | #1159 ← #1204 | Aynı gün (14 Ara), aynı analist görüşü: Klay Group, Nvidia'nın 2027 beklentisini düşürmesinin çip hisselerinin dibi bulmasına yardım edeceğini söylüyor. #1159 Yahoo (Finnhub) 07:55, #1204 CNBC 05:46 ([CNBC](https://www.cnbc.com/2026/12/14/an-nvidia-guidance-cut-could-help-chip-stocks-find-a-floor-klay-group.html)). Birleşmiş olayda 2 kaynak var; doğrulama `single_source` kaldı. Başlık Yahoo başlığı olarak kaldı. |

## Belge taraflı 22 öneri — dokunulmadı, kurul kararı bekliyor

Belgeler ve neden belge oldukları (sınıflandırma notu):

| Belge | Başlık (kısaltılmış) | Neden belge |
|---|---|---|
| #319 | Densitas radVox Assist, Microsoft Marketplace'te | İş ortağı/ekosistem duyurusu (izlenen şirket yalnız platform) |
| #466 | Dow Jones Futures Fall… Huang Faces Senate Hearing | Günlük piyasa özeti |
| #516 | US Equity Futures Fall Pre-Bell… Senate Hearing | Günlük piyasa özeti |
| #535 | Huang Expected To Survive Senate Grilling, Says Gary Black | Yorumcu görüşü |
| #989 | Equities Fall Intraday Amid Nvidia Drop… CPI | Günlük piyasa özeti |

Öneriler: S64, S73 (#319); S120–S124 (#516); S128–S133 (#535); S136–S141, S143, S144 (#466/#516/#535 ↔ #563, #583, #598); S197 (#989 ↔ #1021).

### Seçenekler

| Seçenek | Ne olur | Artı | Eksi |
|---|---|---|---|
| A. Tek tek reddet (`POST …/{id}/reject`) | 22 öneri `rejected` olur, olaylar ayrı kalır | Kod değişikliği yok. Geri alınabilir (`/reopen`). Sayılar gerçeği gösterir. Belge, olaya bilinçli olarak katılmayan kayıttır; birleşmesi zaten mümkün değil. | Ret ekranında da görünmezler (o ekran da yalnız iki tarafı olay olan çiftleri gösterir); geri alma yalnız API ile. |
| B. Ekranda ayrı göster | Belge taraflı öneriler için ayrı bölüm | Kurul her birini görür | Kod değişikliği gerekir. Göstersek bile birleştirme ucu belgeyi kabul etmez; tek eylem yine ret olur. |
| C. `pending`'de bırak | Hiçbir şey değişmez | Sıfır risk. Bir belge ileride yeniden olay sayılırsa öneri ekranda kendiliğinden görünür. | `pending` sayısı her turda 22 fazla görünür ve kafa karıştırır. |

**Öneri: A.** Beş belgenin hepsi sınıflandırıcının açık kuralına göre belge (piyasa özeti, yorumcu görüşü, ekosistem duyurusu); bu türlerin bir olaya kaynak olarak katılması kurallarla zaten engelleniyor. Ret geri alınabilir ve kod gerektirmez. Kurul "evet" derse, 22'si yedek alınarak tek tek ret ucuyla reddedilir.

### Kurul kararı (2026-12-15): "Evet, reddetsin"

- Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_doc_reject_20261215_144238.db` (`integrity_check` = ok).
- Retten hemen önce yeniden sayıldı: aynı 22 öneri `pending` idi.
- 22 öneri tek tek `POST /api/grouping/suggestions/{id}/reject` ile reddedildi (toplu ret ucu kullanılmadı); hepsi `rejected` döndü. Gerekçe her biri için aynı: bir taraf belge (yukarıdaki tablo), belge olaya birleştirilemez.
- Sonuç: 0 `pending`, 145 `rejected`. Haftalık rapor 252 → 252 (retler olayları değiştirmez). Ekranda bekleyen çift yok.
- Geri alma: `POST /api/grouping/suggestions/{id}/reopen` (bu öneriler ret ekranında görünmez).

## M10.45 — Megaspeed iddianamesi çiftleri (HABA-84, CEO)

Kurul (2026-12-15): "Evet, uygulasın"; Megaspeed çiftlerine (#828/#883/#1120/#826) kalıcı birleştirme yetkisi, diğer 10 öneri `pending` kalır.
Yedek: `C:\Users\Alf\HaberTakip-backups\haber_takip_pre_m1045_megaspeed_merge_20261215_145638.db` (integrity ok). Gerekçeler: `docs/review/m1045_dry_run.txt`.

| Öneri | Karar | Olaylar | Gerekçe |
|---|---|---|---|
| S287 | ret | #889 ↔ #828 | "DOJ Case Renews Focus On What Nvidia Knew…": davanın Nvidia'ya yansıması üzerine takip/analiz yazısı, iddianamenin kendisi değil. |
| S288 | ret | #889 ↔ #883 | Aynı gerekçe. |
| S290 | ret | #1010 ↔ #828 | Megaspeed'in 11 Ara açıklaması ayrı gelişme. |
| S285 | birleştir | #828 ← #883 | 9 Ara "DOJ Expands $2.5 Billion Chip Diversion Case" = 8 Ara superseding indictment. |
| S293 | birleştir | #828 ← #1120 | The Star/SCMP 13 Ara: iddianame "Tuesday" (8 Ara) açıldı; aynı iddianamenin geç yeniden yayını. |
| S292 | birleştir | #826 ← #828 | Öneri #1120 birleşince #828↔#826'ya yönlendi. #826 "Justice Department indicts Chinese executive…" 8 Ara: aynı iddianame. Uç eski olayı (#826) korudu. |

Sonuç: dört kayıt #826'da (18 kaynak, puan 58, doğrulama `single_source`). DB: 10 `pending`, 148 `rejected`. Haftalık rapor (9–15 Ara) 252 → 250; #826'nın olay tarihi 8 Ara olduğundan olay bu haftanın raporunda yok (bkz. PROJECT_STATUS M10.45 sınırlamaları).
