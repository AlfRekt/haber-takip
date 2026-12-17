# M10.66 — SEC EDGAR: NT 10-Q / NT 10-K (2026-12-17, CEO)

Kurul (HABA-110): "Evet, eklensin (Önerilen)".

## Şart kontrolü (2026-12-17)

Okunan sayfalar: SEC "Accessing EDGAR Data" (son gözden geçirme 2026-11-20), `sec.gov/developer`, `sec.gov/privacy.htm`.

- Hız sınırı hâlâ **10 istek/sn**. Adapter istekler arasında 0,2 sn bekliyor (en çok ~5/sn).
- SEC tanımlayıcı bir User-Agent ister (örnek: "Sample Company Name AdminContact@…"). Adapter `SEC_USER_AGENT` değerini kullanıyor (`backend/.env`, değişmedi).
- Kayıtlı olmayan ("unclassified") bot yasağı ve aşırı istekte IP engeli sürüyor.
- **Değişiklik yok.** Yeni kişisel bilgi eklenmedi.

## Kod

- `sec_edgar.DEFAULT_FORMS`: `NT 10-K` ve `NT 10-Q` eklendi. Form adı EDGAR'daki gibi boşluklu ve tam eşleşiyor. Fikstür testi var: `NT 20-F` alınmıyor.
- `classify()` artık bu formları `late_filing_notice` / `document` olarak işaretliyor; etiket: "Geç dosyalama bildirimi (NT 10-Q, Form 12b-25)". Eskiden bu formlar "Yabancı ihraççı raporu" dalına düşerdi.
  - Önem puanı girdisi yok. Gruplamaya girmiyor (`kind=document`). Haftalık rapora olay olarak düşmüyor. Konu: `routine_document`.
- Canlı EDGAR verisinde NT formlarının `reportDate` alanı dosyalama günüydü (NVDA: 2026-12-04), dönem sonu değil. Bu yüzden NT kayıtlarında "raporlanan tarih" iddiaya yazılmıyor.

## Doğrulama katmanı

Belge kendi başına `confirmed_by_primary_source` alıyor (kapsam: belgenin VARLIĞI). **Mevcut mekanizma bunu habere bağlamıyor**: `kind=document` kayıtlar eşleşmeye ve birleştirme önerilerine girmiyor (`grouping_service` yalnız `kind=event`).

Öneri (uygulanmadı): olay detayında, aynı şirket için ±3 gün içindeki `late_filing_notice` belgelerini "ilgili birincil belge" olarak listeleyen salt okunur bir ilişki. Bu, haberin doğrulama durumunu değiştirmez.

## `NT 20-F` önerisi (eklenmedi)

İzleme listesinde 20-F veren yabancı ihraççılar var. Bu şirketler 20-F'yi geciktirirse `NT 20-F` verir. Aynı dal ile kolayca eklenebilir. Yılda bir kez olası olduğu için aciliyeti yok. Ekleme kurul kararına bağlı.

## Nvidia NT 10-Q (salt okunur, tek istek, 2026-12-17)

`data.sec.gov/submissions/CIK0001045810.json` → HTTP 200. Kayıt "recent" listesinde:

| Form | filingDate | acceptance (UTC) | accession | belge |
|---|---|---|---|---|
| NT 10-Q | 2026-12-04 | 2026-12-04T21:45:13Z | 0001045810-26-000095 | q3fy27nt10-q.htm |
| 10-Q | 2026-12-09 | 2026-12-09T21:41:29Z | 0001045810-26-000101 | nvda-20261025.htm (DB'de #943) |

- DB'de bu accession yok (salt okunur sorgu).
- Zamanlanmış toplama 14 günlük pencereyle çalışıyor (`INGEST_LOOKBACK_DAYS=14`): SEC her 60 dakikada bir, görev her 15 dakikada bir çalışıyor. Bu yüzden yeni kod NT 10-Q'yu 2026-12-18 sonuna (UTC) kadar; pencere başı gün başına yuvarlanıyor **kendiliğinden alacak**.
- Elle çekim yapılmadı.
