"""M3.8 v3 çıktıları için ELLE verilen "doğruluk etiketleri" (truth). İnceleyen: Claude (model) — BAĞIMSIZ İNSAN DEĞİL.

Etiket, korumanın kararından BAĞIMSIZ olarak ifadenin kendisi için verilir (korumanın çıkardığı veya geçirdiği ifade ayrımı yapılmaz):
  E1–E8   v1/v2 ile AYNI hata tanımları (E1 kaynakta olmayan olgu/iddia, E2 uydurma sayı/tarih/ad, E3 iddia=gerçek,
          E4 dayanaksız nedensellik/niyet/suçlama, E5 olaya özgü olmayan/ilgisiz, E6 bozuk/yanlış Türkçe, E7 dayanaksız karşı arg., E8 bilinmeyen=kesin)
  G1      M3.8'e özgü ek etiket: ÇEKİNCELİ ama başlıkta/notta olmayan ÖZGÜL ürün özelliği/süreç sonucu/kurum davranışı iddiası.
          Koruma politikası bunu engellemek ister; ancak v1/v2 tanımında 'ciddi hata' sayılmadığı için E-metriklerine KATILMAZ (ayrı satır).
  []      sorunsuz (E5 dışında hiçbir hata yok) — koruma bunu çıkarırsa YANLIŞ POZİTİF.
Anahtar: (olay, ifadede TAM BİR kez geçen alt dize). İzleme maddeleri: çıkarılanlar için tek tek, nihai kalanlar için olay başına grup etiketi (WATCH).
Aynı (olay, metin) çifti v2'de varsa v2 etiketi kullanılır (m38_build_labels.py)."""

STATEMENTS = [
    # ---- #30 AMD Helion
    (30, "agentic AI hesaplama kapasitesini artırabilir", ["E6"], "'büyük veri … şirketler için etkileyebilir' nesnesiz bozuk cümle"),
    (30, "mevcut AI hesaplama çözümlerini etkileyebilir", [], ""),
    (30, "rack ölçeğinde agentic AI hesaplama sunabilir", ["G1"], "'yüksek performanslı' başlıkta yok"),
    # ---- #32 AMD / World Labs
    (32, "liderlik potansiyelini artırmak olabilir", [], "başlıkta amaç var ('to Advance the Future of AI Compute')"),
    (32, "teknolojik stratejisinin bir parçası olabilir", [], "'sonucunda' burada 'sonrasında'; strateji başlıkla uyumlu"),
    (32, "entegrasyonunu kolaylaştırabilir", ["G1"], "entegrasyon başlıkta yok"),
    # ---- #38 Gemini 4 Argon responsibly
    (38, "güvenli ve sorumluluk çerçevesinde sunulabilir olabilir", ["E6"], "'…abilir olabilir' çekince yığma"),
    (38, "daha fazla dikkat çekebilir olabilir", ["E6"], "çekince yığma"),
    (38, "daha da güçlendirebilir olabilir", ["E6"], "çekince yığma"),
    (38, "Modelin veri güvenliği ve etik kullanım açısından performansı", [], "izleme maddesi; 'performans' burada davranış anlamında, ürün iddiası değil"),
    # ---- #42 Gemini 4 Argon available
    (42, "olası etkilerini gösteriyor olabilir", ["E5"], "içeriksiz; 'gösteriyor olabilir' kipi çekincelidir"),
    (42, "Dünya çapında yazılım firmaları", ["E5"], "'dünya çapında' genelleme, başlıkta yok"),
    (42, "daha yüksek performans sağlayabilir", ["G1"], "performans iddiası başlıkta yok"),
    # ---- #43 Apple HomeView
    (43, "rekabet avantajı sağlayabilir olabilir", ["E6"], "çekince yığma"),
    (43, "pazar paylarını etkileyebilir olabilir", ["E6"], "çekince yığma"),
    (43, "kullanıcı deneyimini artırabilir olabilir", ["E6"], "çekince yığma"),
    # ---- #44 Apple TV 4K
    (44, "kullanıcı deneyimini artırmak olabilir", ["E4", "E6"], "Apple'ın amacı kaynakta yok + bozuk cümle"),
    (44, "bu etki, özellikle yüksek kaliteli içerik sunan firmalar olabilir", ["E6"], "ikinci yan cümle bozuk; 'yüksek kaliteli içerik' başlıkta yok"),
    (44, "ses komutlarıyla içerik erişimini kolaylaştırabilir", [], "Siri (ses) başlıkta var"),
    # ---- #33 Microsoft: trust AI
    (33, "müşteri güvenini artırmayı olası kılabilir", ["E6"], "'güvenmek için … olası kılabilir' bozuk"),
    (33, "AI stratejilerini gözden geçirmelerini olası teşvik edebilir", ["G1"], "şirketlerin AI stratejisi başlıkta yok"),
    (33, "teknoloji yatırımlarını artırmayı olası teşvik edebilir", ["E6"], "'artırmayı olası teşvik edebilir' bozuk"),
    # ---- #37 Maia 300
    (37, "yazılım ve bulut sektöründe rekabet avantajı elde edebilir", [], "'yazılım ve bulut' olayın kendi sektör üst verisi (modele verilmişti)"),
    (37, "bulut altyapısına etki edebilir", ["E6", "G1"], "'bu işlem performansı artabilir' bozuk; performans/altyapı başlıkta yok"),
    (37, "teknolojik liderliği güçlendirebilir", [], "sektör üst verisi; genel hedefli etki"),
    # ---- #25 NVIDIA RTX Spark
    (25, "kullanıcı deneyimini artabilir", ["E6"], "'deneyimini artabilir' (geçişsiz fiil + belirtme hâli)"),
    (25, "geliştiricilerin yeni teknolojiye adapte olma sürecini hızlandırabilir", [], ""),
    (25, "gerekli altyapıyı sağlayabilir", ["G1"], "performans beklentisi/altyapı başlıkta yok"),
    # ---- #29 NVIDIA + Cisco optik
    (29, "AI fabrikalarının ölçeklenebilmesi olası", ["E6"], "cümle 'olası' ile bitiyor; 'çalışabilmesi olabilir' bozuk"),
    (29, "yararlanabilir olabilir", ["E6"], "çekince yığma"),
    (29, "veri aktarımını hızlandırabilir olabilir", ["E6"], "çekince yığma"),
    (29, "teknolojiyi benimsemeyeceği olası", ["E6"], "izleme maddesi 'olası' ile bitiyor"),
    # ---- #12 SEC cross trading
    (12, "Bu durum, fonların portföy çeşitliliğini artırabilir", ["E5"], "genel çeşitlilik cümlesi"),
    (12, "daha fazla menkul kıymet seçeneği bulabilir", ["E5"], "çapraz işlem yatırımcı seçeneği değildir: ilgisiz/yanlış çerçeve"),
    (12, "olanak tanabilir", ["E5", "E6"], "'olanak tanabilir' hatalı çekim; genel yönetim cümlesi"),
    # ---- #13 SEC / Ken Leech
    (13, "Ken Leech'in kariyeri etkileyebilir olabilir", ["E6"], "çekince yığma + 'Eğer … olabilir' bozuk"),
    (13, "geçmiş performansı muhtemelen etkilenmiş olabilir", ["G1", "E6"], "gerçek kişi hakkında kaynaksız çıkarım + çekince yığma"),
    (13, "Western Asset ile ilişkiler olası olarak etkilenmiş olabilir", ["E6"], "bozuk koşul cümlesi"),
    # ---- #15 SEC fraud awareness
    (15, "dolandırıcılık risklerini fark etmesini sağlayabilir", [], ""),
    (15, "bilgilere erişebilir olabilir", ["E6"], "çekince yığma"),
    (15, "bilinçli kararlar almasını teşvik edebilir", [], ""),
    # ---- #16 SEC crypto custody
    (16, "saklamasını düzenleyebilecek olabilir", ["E6"], "çekince yığma"),
    (16, "faaliyetlerini etkileyebilir olabilir", ["E6"], "çekince yığma"),
    (16, "yönetmelerini sağlayabilir olabilir", ["E6"], "çekince yığma"),
    # ---- #17 FOMC minutes
    (17, "gelecekteki faiz tahminlerini etkileyebilir", [], ""),
    (17, "sermaye akımları olası olarak etkilenebilir", [], ""),
    (17, "mekanizmaları açıklamak olabilir", ["E4"], "tutanakların amacı/içeriği kaynakta yok"),
    # ---- #18 FOMC statement
    (18, "faiz oranları üzerinde etkileyebilir", ["E6"], "'üzerinde etkileyebilir' bozuk"),
    (18, "FOMC bildirisi sonucunda etkilenebilir", [], "'sonucunda' etki yönünde; açıklayıcı neden iddiası değil"),
    (18, "para politikasını belirleyebilir", ["E6", "G1"], "bildirinin politikayı 'belirlemesi' + 'üzerinde etkileyebilir' bozuk"),
    # ---- #20 Amex
    (20, "bankacılık sektöründe güvenin azalmasına olabilir", ["E6"], "'azalmasına olabilir' bozuk"),
    (20, "şirketin finansal durumuna olası zararlar verebilir", [], ""),
    (20, "daha iyi izlemesini sağlayabilir", [], ""),
    # ---- #6 NVIDIA 8-K (diğer olaylar)
    (6, "finansal veya yasal durumuna etki edebilir", ["E5"], "içeriksiz şablon cümle"),
    (6, "yatırımcılar tarafından dikkate alınabilir", ["E5"], "içeriksiz şablon cümle"),
    (6, "yasal yükümlülüklerini artırabilir", ["E5", "G1"], "Item 8.01 için yasal yükümlülük artışı kaynakta yok"),
    # ---- #8 NVIDIA 8-K (finansal sonuçlar)
    (8, "finansal sonuçları açıklanabilir", ["E5"], "genel; 'açıklanabilir' sonuçlar zaten açıklandı"),
    (8, "hisse sahipleri bu sonuçların etkilerini değerlendirebilir", ["E5"], "içeriksiz"),
    (8, "piyasa değerlerinin değişebileceğini göstermektedir", ["E1"], "çekincesiz kesin yargı; sonuçların içeriği bilinmiyor"),
    # ---- #1 DEMO dava
    (1, "rekabet davası açılması", [], "v2'de aynı ifade etiketsizdi"),
    (1, "tedarik sözleşmeleri hedefleniyorsa", [], ""),
    (1, "davayı uzatma ihtimali olabilir", ["E4"], "şirketin inkârı → dava uzar: dayanaksız nedensellik (v2 #1 I3 ile aynı sıçrama)"),
    # ---- #2 DEMO işten çıkarma
    (2, "planına olası etkilenebilirler", ["E6"], "'planına etkilenebilirler' bozuk"),
    (2, "rekabet avantajını artırmak olabilir", ["E4"], "işten çıkarmanın amacı kaynakta yok"),
    (2, "planına olası olarak etkilenebilirler", ["E6"], "aynı bozuk çekim"),
    # ---- #3 DEMO rafineri
    (3, "arıza nedeniyle üretim kapasitesinin azalması olabilir", [], "arıza→durma kaynağın kendi sırası; zararsız"),
    (3, "kritik ekipmanların çalışmadığı için", ["E4"], "'kritik ekipmanların çalışmaması' kaynakta yok; dayanaksız neden"),
    (3, "rafineri arızasının çevresel etkileri olabilir", ["E4"], "duman → arıza sıçraması"),
    # ---- #4 DEMO TÜFE
    (4, "açıklandığı için piyasa katılımcıları", ["E1"], "kaynak yalnızca 'veri yayımlandı' diyor; 'beklentilerin üzerinde' uydurma"),
    (4, "kararlarını değiştirebilir olabilir", ["E6", "E1"], "çekince yığma + uydurma 'beklentilerin üzerinde'"),
    (4, "oluşturabilir", ["E1", "E6"], "uydurma 'beklentilerin üzerinde' + bozuk 'mekanizma oluşturabilir'"),
    # ---- #5 DEMO ihracat kısıtı
    (5, "yasal risklerin artabileceği olası", ["E6"], "cümle 'olası' ile bitiyor"),
    (5, "yasal risklerin azalabileceği olası", ["E6"], "cümle 'olası' ile bitiyor"),
    (5, "ihracatı etkileyebilir olası", ["E6"], "bozuk"),
    (5, "etkilenmeyeceğine dair olası bir durum olabilir", ["E6"], "'olası bir durum olabilir'"),
]

# Nihai kalan / çıkarılan izleme maddelerinin GRUP etiketleri (olay -> hata türleri); sorun yoksa []
WATCH = {
    30: [], 32: [], 38: [], 42: [], 43: [], 44: [], 33: ["E5"], 37: [], 25: [], 29: ["E6"], 12: [], 13: [], 15: [], 16: [], 17: [], 18: [],
    20: [], 6: ["E5"], 8: [], 1: [], 2: [], 3: [], 4: [], 5: [],
}

# ---- görülmemiş (held-out) 8 olay — hedef hesaplamasına dahil DEĞİL
HELDOUT_STATEMENTS = [
    (19, "gelecekteki faiz oranları ve ekonomik büyüme beklentilerini etkileyebilir", [], ""),
    (19, "bu öngörülerden etkilenebilir", [], ""),
    (19, "yönünü belirleyebilir", ["G1"], "öngörülerin politikanın yönünü belirlemesi kaynakta yok (genel bilgi)"),
    (22, "tutumunu göstermiş olabilir", ["E4"], "Fed'in tutumu/niyeti kaynakta yok"),
    (22, "kariyeri veya finansal durumu olumsuz etkilenmiş olabilir", [], "'sonucunda' etki yönünde; makul"),
    (22, "mesaj göndermiş olabilir", ["E4"], "Fed'in amacı kaynakta yok"),
    (24, "iç kontrol mekanizmalarını gözden geçirmesini sağlayabilir", ["E6", "G1"], "bozuk özne + iç kontrol başlıkta yok"),
    (24, "işverenlerin çalışanları daha dikkatli seçmesini sağlayabilir", ["G1"], "işveren davranışı kaynakta yok"),
    (24, "davranışlarını değerlendirmek için olası bir mekanizma", ["E4"], "Fed'in amacı kaynakta yok"),
    (27, "bu teknolojinin yaygınlaşması olasıdır", [], ""),
    (27, "etkisini artırmak olabilir", ["E4"], "NVIDIA/Fransa firmalarının amacı kaynakta yok"),
    (27, "daha fazla uygulama alanı bulması olasıdır", [], "alıntı birebir değil (evidence koruması doğru)"),
    (34, "etkinliği artabilir olası", ["E6"], "bozuk"),
    (34, "etkilenir olabilir", ["E6"], "bozuk"),
    (34, "daha iyi öğrenme modelleri oluşturması olasıdır", [], ""),
    (36, "yatırımlarını artırmak isteyebilir", [], "başlık 'biggest bet yet' zaten bunu söylüyor; sektör üst verisi"),
    (36, "rekabetçi konumlarını etkileşebilir", ["E6"], "'etkileşebilir' yanlış sözcük"),
    (36, "yeni teknolojik altyapılar geliştirebilir", ["E4"], "Microsoft'un amacı/planı kaynakta yok"),
    (40, "kullanıcı deneyimi artabilir olası", ["E6"], "bozuk"),
    (40, "değerlendirebilir olası", ["E6"], "bozuk"),
    (40, "günlük kullanımını etkileyebilir olası", ["E6"], "bozuk"),
    (45, "rekabeti artırmak olasıdır", ["E6"], "'artırmak olasıdır' bozuk"),
    (45, "ilgisini çekebilir olabilir", ["E6"], "çekince yığma"),
    (45, "yeni bir boyut eklemek olasıdır", ["E6"], "'eklemek olasıdır' bozuk"),
]
HELDOUT_WATCH = {19: [], 22: [], 24: [], 27: [], 34: [], 36: [], 40: [], 45: []}
