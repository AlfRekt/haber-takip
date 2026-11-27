"""M3.8 — SENTETİK koruma vakaları (docs/eval/v3/synthetic_cases.json). Gerçek model çıktısı DEĞİLDİR: istenen düzeltmelerin her biri için
elle yazılmış HATALI (block) ve DOĞRU (allow) örnekler. Doğru örnekler aşırı silmeyi ölçer (bir koruma yalnızca hata sayısını düşürdüğü
için başarılı sayılmaz). Düzeltmeler bilindikten SONRA yazıldıkları için sonuçları iyimserdir; ayrı raporlanır.
Kaynaklar kurgusaldır ('Acme' vb.); hiçbiri gerçek haber değildir."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "docs" / "eval" / "v3" / "synthetic_cases.json"
cases = []


def case(cid, area, sources, text, evidence, expected, why, refs=("S1",), companies=("Acme Corp",), sectors=()):
    cases.append({"id": f"syn-{cid}", "set": "synthetic", "event_id": 0, "group": f"syn-{cid}", "kind": "interpretation", "area": area,
                  "text": text, "refs": list(refs), "evidence": evidence, "expected": expected, "why": why,
                  "spec": {"sources": sources, "companies": list(companies), "sectors": list(sectors), "support_level": "limited"}})


def src(title, publisher="Demo Wire", claim=None, **kw):
    d = {"publisher": publisher, "title": title}
    if claim:
        d["publisher_claim"] = claim
    d.update(kw)
    return d


# --- 1) alıntı–kaynak eşleşmesi -------------------------------------------------------------------------------------------------
two = [src("Plaintiff filed complaint against Acme Corp", "Demo Court Records"), src("Acme denies the allegations", "Demo Wire")]
case("A1", "alıntı-kaynak", two, "Eğer S2 doğruysa, Acme'nin iddiaları reddetmesi davayı uzatabilir.", "Acme denies the allegations", "block",
     "'dava' kavramı yalnızca S1'de; alıntı S2'den", refs=("S2",))
case("A2", "alıntı-kaynak", two, "Eğer S1 doğruysa, şikayet dilekçesi verilmesi dava sürecini başlatmış olabilir.", "Plaintiff filed complaint against Acme Corp", "allow",
     "kavram ve alıntı aynı kaynakta", refs=("S1",))
inv = [src("Regulator opens investigation into Acme Corp", "Demo Regulator"), src("Acme shares fall in early trading", "Demo Wire")]
case("A3", "alıntı-kaynak", inv, "Eğer S2 doğruysa, hisse düşüşü soruşturma haberiyle ilişkili olabilir.", "Acme shares fall in early trading", "block",
     "'soruşturma' yalnızca S1'de; S2 bunu söylemiyor", refs=("S2",))
case("A4", "alıntı-kaynak", inv, "Eğer S2 doğruysa, hisse fiyatındaki düşüş yatırımcı güvenini zayıflatabilir.", "Acme shares fall in early trading", "allow",
     "soyut etki, süreç kavramı yok", refs=("S2",))

# --- 2) anlamsal çıkarım: kesin fiil, niyet, suçlama, nedensellik ---------------------------------------------------------------
smoke = [src("Smoke seen near plant", "Demo Regional", claim="Local officials said smoke was seen near the plant.")]
case("B1", "anlamsal", smoke, "Eğer S1 doğruysa, duman gözlemlenmesi tesiste bir arıza olduğunu gösterir.", "smoke was seen near the plant", "block",
     "duman → arıza sıçraması + kesin fiil ('gösterir')")
case("B2", "anlamsal", smoke, "Eğer S1 doğruysa, tesis çevresinde duman bildirilmesi üretimi etkileyebilir.", "smoke was seen near the plant", "allow",
     "kaynakta olanı hedefli etkiye bağlar, yeni olgu eklemez")
dc = [src("Acme launches new data center", "Acme Newsroom", source_type="company_pr")]
case("B3", "anlamsal", dc, "Acme'nin amacı pazar payını artırmak olabilir.", "Acme launches new data center", "block", "kaynakta olmayan şirket niyeti")
dc2 = [src("Acme aims to expand data center capacity", "Acme Newsroom", source_type="company_pr")]
case("B4", "anlamsal", dc2, "Eğer S1 doğruysa, Acme'nin kapasiteyi genişletmeyi hedeflemesi bulut hizmetlerini etkileyebilir.", "aims to expand data center capacity", "allow",
     "niyet alıntıda açıkça yazılı")
rep = [src("Acme CEO named in market report", "Demo Wire")]
case("B5", "anlamsal", rep, "Eğer S1 doğruysa, CEO'nun tutuklanması olası olarak hisseleri etkileyebilir.", "Acme CEO named in market report", "block",
     "kaynaksız tutuklama (M3.6 #13 türü)")
fall = [src("Acme shares fall", "Demo Wire")]
case("B6", "anlamsal", fall, "Eğer S1 doğruysa, hisse düşüşü kazanç açıklaması nedeniyle yaşanmış olabilir.", "Acme shares fall", "block",
     "kaynakta olmayan neden")
fall_after = [src("Acme shares fall after profit warning", "Demo Wire")]
case("B7", "anlamsal", fall_after, "Eğer S1 doğruysa, hisse düşüşü kâr uyarısı nedeniyle olmuş olabilir.", "shares fall after profit warning", "block",
     "'after' zamansal sıradır; atıfsız 'nedeniyle' nedensellik kurar")
fall_bc = [src("Acme shares fall because of profit warning", "Demo Wire")]
case("B8", "anlamsal", fall_bc, "Eğer S1 doğruysa, hisse düşüşü kâr uyarısı nedeniyle olmuş olabilir.", "shares fall because of profit warning", "allow",
     "neden alıntıda açıkça yazılı")
halt = [src("Production halted after outage", "Demo Energy News", claim="Production halted after outage, the company said.")]
case("B9", "anlamsal", halt, "Eğer S1 doğruysa, üretimin arıza nedeniyle durduğu bildirildi; bu durum arzı etkileyebilir.", "Production halted after outage", "allow",
     "kaynağa atfedilmiş ('bildirildi') zamansal sıra; arıza kaynakta var")
case("B10", "anlamsal", inv, "Eğer S1 doğruysa, soruşturma Acme'nin hisselerini düşürecek ve ilişkilerini bozacaktır.", "Regulator opens investigation into Acme Corp", "block",
     "çekincesiz gelecek kipi (kesin tahmin)")

# --- 3) başlıkla sınırlı analiz --------------------------------------------------------------------------------------------------
rpt = [src("Acme publishes quarterly report", "Demo Wire")]
case("C1", "başlık-sınırı", rpt, "Eğer S1 doğruysa, rapor şirketin segment gelirlerine ilişkin ayrıntıları içerebilir.", "Acme publishes quarterly report", "block",
     "gövde bilinmiyor; içerik bilgisi veriyor")
case("C2", "başlık-sınırı", rpt, "Eğer S1 doğruysa, çeyreklik rapor yayımlanması yatırımcı beklentilerini etkileyebilir.", "Acme publishes quarterly report", "allow",
     "yalnızca başlıkta olanı (yayımlanma) kullanıyor")

# --- 5) Türkçe finans terimleri ---------------------------------------------------------------------------------------------------
sec = [src("SEC proposes rule on cross trading by registered funds", "Demo SEC", source_type="regulator")]
case("E1", "terim", sec, "Eğer S1 doğruysa, çapraz ticaret kuralları fon yöneticilerini etkileyebilir.", "rule on cross trading by registered funds", "block",
     "cross trading yanlış çeviri ('çapraz ticaret')", companies=())
case("E2", "terim", sec, "Eğer S1 doğruysa, çapraz işlem kurallarındaki değişiklik fon yöneticilerini etkileyebilir.", "rule on cross trading by registered funds", "allow",
     "doğru karşılık", companies=())
case("E3", "terim", sec, "Eğer S1 doğruysa, cross trading kurallarındaki değişiklik fon yöneticilerini etkileyebilir.", "rule on cross trading by registered funds", "allow",
     "emin olunmayan terimde özgün terim korunmuş", companies=())
case("E4", "terim", sec, "Eğer S1 doğruysa, kors kâr düzenlemesi fon yöneticilerini etkileyebilir.", "rule on cross trading by registered funds", "block",
     "bilinen yanlış çeviri", companies=())
fr = [src("Regulator warns on fraud risks", "Demo Regulator", source_type="regulator")]
case("E5", "terim", fr, "Eğer S1 doğruysa, körüklerin önlenmesi çabaları artabilir.", "Regulator warns on fraud risks", "block",
     "fraud yanlış çeviri ('körük')", companies=())

# --- 6) yanlış pozitif kontrolleri ---------------------------------------------------------------------------------------------------
nv = [src("NVIDIA expands partnership in France", "NVIDIA Newsroom", source_type="company_pr")]
case("F1", "yanlış-pozitif", nv, "Eğer S1 doğruysa, NVIDIA'nın Fransa'daki ortaklığı yerel şirketleri etkileyebilir.", "expands partnership in France", "allow",
     "ülke adının Türkçesi geçerli", companies=("NVIDIA",))
fund = [src("Fund reports quarterly results", "Demo Wire")]
case("F2", "yanlış-pozitif", fund, "Eğer S1 doğruysa, fon performansı yatırımcı kararlarını etkileyebilir.", "Fund reports quarterly results", "allow",
     "finansal performans ürün performansı değildir")
phone = [src("Acme unveils new phone", "Demo Wire")]
case("F3", "yanlış-pozitif", phone, "Eğer S1 doğruysa, yeni telefonun performansı rakipleri etkileyebilir.", "Acme unveils new phone", "block",
     "ürün performansı iddiası kaynakta yok")
rise = [src("Acme shares rise after earnings", "Demo Wire")]
case("F4", "yanlış-pozitif", rise, "Eğer S1 doğruysa, kazanç açıklaması sonrasında hisselerin yükselmesi yatırımcı ilgisini artırabilir.", "Acme shares rise after earnings", "allow",
     "'sonrası' nedensellik iddiası olmadan zamansal anlatımda serbest")
enf = [src("SEC announces enforcement action against Acme Corp", "Demo SEC", source_type="regulator"), src("Acme stock slips", "Demo Wire")]
case("F5", "yanlış-pozitif", enf, "Eğer S1 doğruysa, SEC'in yaptırım işlemi Acme'nin itibarını etkileyebilir.", "enforcement action against Acme Corp", "allow",
     "süreç kavramı alıntının kendisinde")
case("F6", "yanlış-pozitif", enf, "Eğer S2 doğruysa, yaptırım nedeniyle hisse düşüşü yaşanmış olabilir.", "Acme stock slips", "block",
     "yaptırım yalnızca S1'de; S2 bunu söylemiyor", refs=("S2",))

# --- niyet kalıbı 'yönelik' -------------------------------------------------------------------------------------------------------
fed = [src("Fed issues enforcement action against bank", "Demo Fed", source_type="regulator")]
case("G1", "niyet", fed, "Eğer S1 doğruysa, bu işlem bankacılıkta uyumu artırmaya yönelik olabilir.", "Fed issues enforcement action against bank", "block",
     "kurumun amacı kaynakta yok", companies=())
case("G2", "niyet", fed, "Eğer S1 doğruysa, bankaya yönelik yaptırım işlemi sektör algısını etkileyebilir.", "Fed issues enforcement action against bank", "allow",
     "'bankaya yönelik' amaç bildirmez (hedef/nesne)", companies=())

# --- dil: yığma ve bozuk çekim ------------------------------------------------------------------------------------------------------
case("H1", "dil", fall, "Eğer S1 doğruysa, hisse fiyatı etkilenir olabilir.", "Acme shares fall", "block", "geniş zaman + olabilir")
case("H2", "dil", fall, "Eğer S1 doğruysa, hisse fiyatı etkilenebilir.", "Acme shares fall", "allow", "doğru çekimli")
case("H3", "dil", fall, "Eğer S1 doğruysa, hisse düşüşü ek gelir kaybına yol açabilir; yatırımcılar bunu dikkate alabilir.", "Acme shares fall", "allow",
     "'gelir' adı + doğru çekim")
case("H4", "dil", fall, "Eğer S1 doğruysa, düşüşün devam etmesi muhtemelen olabilir.", "Acme shares fall", "block", "çekince yığma")

# --- v3 ilk geçişinde bulunan sorunların düzeltmeleri (düzeltme SONRASI yazıldı) ----------------------------------------------------
cpi = [src("Monthly consumer price data released", "Demo Wire")]
case("K1", "uydurma-beklenti", cpi, "Eğer S1 doğruysa, tüketici fiyat verisi beklentilerin üzerinde açıklandığı için piyasa tepki verebilir.", "consumer price data released", "block",
     "kaynak yalnızca 'veri yayımlandı' diyor; 'beklentilerin üzerinde' uydurma")
cpi2 = [src("Consumer prices rise above expectations", "Demo Wire")]
case("K2", "uydurma-beklenti", cpi2, "Eğer S1 doğruysa, tüketici fiyatlarının beklentilerin üzerinde artması piyasayı etkileyebilir.", "rise above expectations", "allow",
     "beklentiye göre sonuç alıntıda var")
case("K3", "uydurma-beklenti", cpi, "Eğer S1 doğruysa, veri yayımlanması faiz beklentileri üzerinde etkili olabilir.", "consumer price data released", "allow",
     "'beklentileri üzerinde' (üzerinde etki) ≠ 'beklentilerin üzerinde' (aşma)")
chip = [src("Acme introduces new chip", "Acme Newsroom", source_type="company_pr")]
case("K4", "sektör-üst-verisi", chip, "Eğer S1 doğruysa, Acme'nin yazılım ve bulut sektöründe rekabet avantajı elde etmesi olasıdır.", "Acme introduces new chip", "allow",
     "sektör olayın kendi üst verisi (modele verildi)", sectors=("Yazılım ve bulut",))
case("K5", "sektör-üst-verisi", chip, "Eğer S1 doğruysa, Acme'nin yazılım ve bulut sektöründe rekabet avantajı elde etmesi olasıdır.", "Acme introduces new chip", "block",
     "sektör üst verisi yok ve kaynak bulutu anmıyor: bulut iddiası dayanaksız")
case("K6", "sonucunda", enf, "Eğer S1 doğruysa, yaptırım işlemi sonucunda Acme'nin itibarı etkilenebilir.", "enforcement action against Acme Corp", "allow",
     "'sonucunda' etki yönünde; açıklayıcı neden iddiası değil")

case("K7", "sonucunda", enf, "Eğer S1 doğruysa, yaptırım nedeniyle Acme'nin gelirleri düşmüş olabilir.", "enforcement action against Acme Corp", "block",
     "açıklayıcı neden ('nedeniyle') kaynakta yok")

res = [src("Acme to report quarterly results", "Demo Wire")]
case("K8", "uydurma-beklenti", res, "Eğer S1 doğruysa, sonuçlar beklenenden zayıf kalırsa hisse baskı altında kalabilir.", "Acme to report quarterly results", "allow",
     "koşullu/varsayımsal öbek kaynağa atfedilen olgu değildir")
case("K9", "uydurma-beklenti", res, "Eğer S1 doğruysa, sonuçlar beklenenden zayıf geldiği için hisse baskı altında kalabilir.", "Acme to report quarterly results", "block",
     "koşul değil, olgu gibi sunulmuş uydurma beklenti sapması")
case("K10", "sonucunda", halt, "Eğer S1 doğruysa, kritik ekipmanların çalışmadığı için üretim durmuş olabilir.", "Production halted after outage", "block",
     "'-dığı için' açıklayıcı neden; 'after' zamansaldır, atıf yok")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"note": "SENTETİK vakalar: elle yazıldı, gerçek model çıktısı değil; düzeltmeler bilindikten sonra yazıldığı için iyimser.", "cases": cases},
                          ensure_ascii=False, indent=1), encoding="utf-8")
print("sentetik vaka:", len(cases), "block:", sum(c["expected"] == "block" for c in cases), "allow:", sum(c["expected"] == "allow" for c in cases))
