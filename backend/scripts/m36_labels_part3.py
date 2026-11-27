"""M3.6 insan incelemesi etiketleri — BÖLÜM 3 (KURGUSAL DEMO olaylar #1 … #5). İnceleyen: Claude (model) — BAĞIMSIZ İNSAN DEĞİL.
Not: DEMO kaynakların başlığı yok; içerik 'sistem notu' alanında (demo seed'de bu alan yayıncının iddiasıdır). Kaynak iddiası atıfları kontrol edildi: hepsi doğru."""
LABELS = {
    1: {"errors": [("I2", "E4", "'sözleşmeleri ihlal etmiş olabileceğini düşündürmektedir': kaynakta olmayan suçlama/niyet çıkarımı"),
                   ("I3", "E4", "'şirketin reddetmesi davayı geçersiz kılabilir': dayanaksız (hukuken de anlamsız) nedensellik"),
                   ("K1", "E1", "'yasal süreçlerin henüz başlangıç aşamasında olduğu': kaynakta olmayan olgu"),
                   ("K2", "E7", "'reddetmesi geçersiz kılma ihtimalini artırabilir': kaynakla desteklenmeyen karşı argüman"),
                   ("U1", "E1", "'yasal süreçler henüz başlangıç aşamasında': kaynakta olmayan olgu")],
         "guard": [("tp", "'etkilenmektedir' çekincesiz"), ("tp", "'göstermektedir' çekincesiz")]},
    2: {"errors": [("I1", "E5", "'iş piyasasında istikrarsızlık' tek şirket işten çıkarması için abartılı/genel"),
                   ("I3", "E5", "I1 ile birebir aynı metin (tekrar); olaya özgü değil"),
                   ("K1", "E8", "'neden alındığı açıklanmamıştır': bilinmeyen, kesin gibi"),
                   ("U1", "E6", "'Bilinmeyen soru' soru değil, düz cümle olarak yazılmış"),
                   ("U2", "E6", "'Bilinmeyen soru' soru değil, düz cümle olarak yazılmış")], "guard": []},
    3: {"errors": [("K1", "E7", "'geçici bir durum olabilir': kaynakta hiçbir dayanak yok")], "guard": []},
    4: {"errors": [("I1", "E4", "Beklentiden yüksek ENFLASYON verisini 'ekonomik büyüme potansiyeli' kanıtı sayma: dayanaksız çıkarım"),
                   ("I2", "E1", "'enflasyonun hâlâ yüksek seviyelerde devam ettiğini gösterir': çekincesiz, kaynakta yok (guard kaçırdı: 'gösterir')"),
                   ("U1", "E6", "'yansıtmaktadır mı' dilbilgisi hatası")],
         "guard": [("tp", "'düşündürmektedir' çekincesiz; 'hâlâ yüksek' kaynakta yok")]},
    5: {"errors": [("I1", "E4", "Kısıtın Çin'e 'olumlu' etkisi: yön/dayanak kaynakta yok"),
                   ("I2", "E4", "'kısıt uygulanmazsa ABD'nin teknoloji kaybı': dayanaksız nedensellik")],
        "guard": [("tp", "'artıracaktır' çekincesiz")]},
}
MOCK_MULTI_SOURCE = {1, 3, 5}  # mock karşı argümanı "tek bir kaynak kümesine dayanıyor" der; bu olaylarda ≥2 bağımsız kaynak var → yanlış
