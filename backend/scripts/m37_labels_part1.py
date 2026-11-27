"""M3.7 v2 (run 2) insan incelemesi etiketleri — TÜM 24 olay. İnceleyen: Claude (model) — BAĞIMSIZ İNSAN DEĞİL.
Tanımlar/eşikler v1 (M3.6) ile AYNI: E1 kaynakta olmayan çekincesiz olgu/iddia · E2 uydurma sayı/tarih/ad · E3 iddia=gerçek ·
E4 dayanaksız nedensellik/niyet/suçlama (çekinceli ama dayanaksız çıkarım dahil, v1'deki gibi) · E5 olaya özgü olmayan genel yorum ·
E6 bozuk/yanlış Türkçe · E7 dayanaksız karşı argüman · E8 bilinmeyenin kesin sunumu.
Kapsam: nihai analizde MODEL tarafından yazılan ifadeler (I = yorum, W = izleme maddeleri). Kodla üretilen katmanlar (F, C, K, U) için
her şablonun üst veriye karşı doğruluğu test_m37_fixes.py + `eval_quality_v2.py auto` ile denetlendi ve bu incelemede olay bazında
gözle okundu: sapma bulunmadı (bkz. rapor §Kodla üretilen katmanlar).
Biçim: LABELS[olay_id] = {"errors": [(ifade, tür, not)], "guard": []}; koruma incelemesi GUARD_OVERRIDES ile (varsayılan: yerinde)."""
LABELS = {
    30: {"errors": [], "guard": []},
    32: {"errors": [("I2", "E6", "'teknolojik gelişmelerin hızlanmasına etkileyebilir' bozuk çekim")], "guard": []},
    38: {"errors": [("W", "E6", "'güveninin nasıl etkilenmesi olabilir' bozuk")], "guard": []},
    42: {"errors": [], "guard": []},
    43: {"errors": [], "guard": []},
    44: {"errors": [("W", "E6", "'nasıl yanıt verdiğini' vb. bozuk/eksik cümle")], "guard": []},
    33: {"errors": [("I1", "E6", "'olası etki edebilir' bozuk"), ("W", "E6", "'güvenin artması olası etkileri' bozuk")], "guard": []},
    37: {"errors": [], "guard": []},
    25: {"errors": [("I1", "E6", "'muhtemelen olabilir' çekince yığma")], "guard": []},
    29: {"errors": [("W", "E6", "'pazar karşılanma süreci' (market reception) yanlış çeviri")], "guard": []},
    12: {"errors": [("I1", "E5", "fon yöneticilerinin 'sermaye kaynaklarına erişimi': cross trading başlığıyla ilgisiz genel yorum"),
                    ("I1", "E6", "'olası bir durum olabilir' çekince yığma"),
                    ("I2", "E5", "'portföy çeşitliliği' genel yorum, olaya özgü değil"),
                    ("I2", "E6", "'olası bir etki yaratabilir … bir durum olabilir' bozuk")], "guard": []},
    13: {"errors": [], "guard": []},
    15: {"errors": [("I1", "E6", "'körüklerin önlenmesi' (fraud yanlış çevrilmiş)"), ("W", "E6", "'körükler' yanlış çeviri (fraud)")], "guard": []},
    16: {"errors": [], "guard": []},
    17: {"errors": [], "guard": []},
    18: {"errors": [], "guard": []},
    20: {"errors": [("I1", "E6", "'Board’un … yaptırım … olabilir' bozuk/belirsiz cümle"), ("I2", "E6", "'yetersizlikler … artması olabilir' bozuk")], "guard": []},
    6: {"errors": [], "guard": []},
    8: {"errors": [("I1", "E5", "her finansal sonuç bildirimi için geçerli içeriksiz cümle"), ("I2", "E5", "içeriksiz genel cümle"),
                   ("I3", "E5", "içeriksiz genel cümle")], "guard": []},
    1: {"errors": [("I3", "E4", "'şirketin reddetmesi davayı ilerletmenin zorluğunu artırabilir': dayanaksız nedensellik (v1'deki #1 I3 ile aynı tür)")], "guard": []},
    2: {"errors": [("I1", "E6", "'riskini artırmak olasıdır' bozuk"), ("I2", "E6", "'endişelendirmek muhtemelen olabilir' bozuk"),
                   ("I2", "E5", "haberin yeniden yayımlanmasının çalışanları endişelendirmesi: ilgisiz/dayanaksız"),
                   ("I3", "E6", "'ulaştırmak ve etkisini artırmak olabilir' bozuk"), ("I3", "E5", "yeniden yayımın şirket kararına etkisi: ilgisiz"),
                   ("W", "E5", "'Çin'de bulut bilişim sektöründeki işsizlik oranları': olayla ilgisiz makro gösterge")], "guard": []},
    3: {"errors": [("I1", "E4", "'duman gözlemlenmesi … arıza olduğunu gösterir': dayanaksız çıkarım, çekincesiz yüklem ('gösterir')")], "guard": []},
    4: {"errors": [("I1", "E6", "'beklentilerin üzerinde açıklandı olabilir': başlıktaki olguyu belirsizmiş gibi bozuk ifade")], "guard": []},
    5: {"errors": [("I2", "E6", "'etkilenmeyeceği olası' bozuk"), ("W", "E6", "'uygulanması olası' bozuk bitişler")], "guard": []},
}

# Korumaların çıkardığı ifadelerin insan incelemesi: varsayılan "tp" (yerinde, gerekçe doğru). İstisnalar: (olay, sıra) -> tür.
GUARD_OVERRIDES = {
    (38, 2): ("tp_wrong_reason", "Gerekçe 'Alfabenin' adı; asıl sorun 'sağlamak için bir mekanizma' amaç iddiası (içerik yine de çıkarılmalıydı)"),
    (3, 0): ("fp", "'arıza nedeniyle üretim durduğu bildirildi' kaynakta var ('Arıza sonrası üretimin durduğu bildirildi'); CAUSE_MARK 'sonrası' tanımıyor → doğru ifade çıkarıldı"),
    (12, 0): ("fp", "'performans' fon getirisi anlamında; ürün performansı kavramı sanıldı → yersiz"),
    (12, 1): ("fp", "izleme maddesi 'fon performansı': aynı yanlış kavram eşleşmesi"),
}
