"""Kavram dayanağı denetimi (M3.7 / P0): bir yorumda geçen YÜKSEK RİSKLİ veya OLGUSAL kavramın kaynak metninde karşılığı yoksa
ifade çıkarılır. "Sırf özel isim/sayı içermiyor diye" geçmemesi için sayı ve isim korumasından BAĞIMSIZ çalışır.

Her kavram: (ad, Türkçe kalıp, İngilizce/Türkçe kaynak kalıbı). Metin Türkçe kalıpla eşleşir ama kaynak metinde (başlık, yayıncı
iddiası, sistem notu, olay başlığı, şirket/sektör/ülke) kaynak kalıbı YOKSA kavram dayanaksızdır.

Kapsam bilerek DAR tutuldu: (a) hukuki/itibar riski taşıyan olay-eylem kavramları (tutuklama, suçlama, dava, ihlal, istifa, iflas…),
(b) ürün/belge içeriği hakkında olgusal iddia taşıyan kavramlar (performans, bulut/altyapı, entegrasyon, grafik…). Soyut etki
sözcükleri (gelir, maliyet, rekabet, pazar payı, yatırımcı güveni) kasıtlı olarak DIŞARIDA: bunlar çekinceli yorumda serbesttir.
Sezgiseldir; sözlükte olmayan kavramları yakalamaz (rapora yazılan sınırlama).
"""
import re
import unicodedata


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").replace("İ", "i").replace("I", "i").replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s.lower()).strip()


# Finansal 'performans' (fon getirisi, satış, hisse…) ürün performansı DEĞİLDİR: bu öbekler kavram eşleşmesinden çıkarılır (M3.8 yanlış pozitif düzeltmesi)
FINANCIAL_PERF = r"\b(?:fon|portföy|finansal|mali|hisse|yat[ıi]r[ıi]m|sat[ıi]ş|gelir|kâr|piyasa|borsa|şirket|işletme|operasyonel|çeyrek|ekonomik|getiri|büyüme)\w*\s+performans\w*"

# (kavram, ağırlık, TR kalıbı, kaynak kalıbı [TR|EN], [isteğe bağlı: metinden çıkarılacak bağlam kalıbı])
RISK = [
    ("tutuklama", "yüksek", r"tutukla|gözaltı|yakalan(dı|ma|mış)", r"tutukla|gözaltı|yakalan|arrest|detain|custody|apprehend"),
    ("suçlama", "yüksek", r"suçla|suçlu|\bsuç\w*|iddianame|mahk[uû]m|hapis|cezaland[ıi]r|beraat", r"suçla|suçlu|suç\b|iddianame|mahkum|hapis|charg(e|ed|es|ing)\b|indict|convict|guilt|crim(e|inal)|prosecut|sentenc|plead|acquit|alleg"),
    ("dolandırıcılık", "yüksek", r"doland[ıi]r|hile\b|hileli|sahtekâr|sahtekar|manipülasyon|usulsüz|yolsuz|rüşvet|kay[ıi]rma", r"doland|hile|manipül|usulsüz|yolsuz|rüşvet|fraud|scam|cheat|manipulat|bribe|corrupt|misconduct|improper|cherry.?pick|insider|deceiv|mislead"),
    ("ihlal", "yüksek", r"ihlal|kurallara? ayk[ıi]r|uygunsuz", r"ihlal|aykırı|uygunsuz|violat|breach|fail(ed|ure|ing)? to|non.?compl|improper|infring"),
    ("soruşturma", "yüksek", r"soruşturma|araşt[ıi]r[ıi]l[ıi]yor|inceleme alt[ıi]nda", r"soruşturma|inceleme|investigat|probe\b|inquiry|subpoena|examin"),
    ("dava", "yüksek", r"\bdava\w*|davac[ıi]|davalı|mahkeme|yarg[ıi]lan|nihai hüküm", r"\bdava|davac|davalı|dilekçe|şikayet|mahkeme|yargı|lawsuit|\bsues?\b|sued|suit\b|litigation|court|\bcase\b|complaint|judgment|plaintiff|defendant|trial"),
    ("yaptırım", "yüksek", r"yapt[ıi]r[ıi]m|para cezas[ıi]|\bceza\w*|cezai", r"yaptırım|ceza|sanction|penalt|\bfine[ds]?\b|enforcement|disgorge|settle"),
    ("istifa", "yüksek", r"istifa|görevden|kovul|kovdu", r"istifa|görevden|kov|resign|step(s|ped)? down|ousted|fired|dismiss|removed|retire|depart|appoint|names? (new )?(ceo|cfo|chair)"),
    ("işten çıkarma", "yüksek", r"işten ç[ıi]kar|toplu ç[ıi]kar|iş kayb[ıi]", r"işten çıkar|layoff|lay(s|ing)? off|laid off|job cuts?|redundanc|furlough|workforce reduction|headcount|restructur"),
    ("iflas", "yüksek", r"iflas|temerrüt|konkordato|ödeme güçlüğü", r"iflas|temerrüt|bankrupt|chapter 11|insolven|default|liquidat"),
    # M10.53: 'aklama' sözcük BAŞINA bağlı: 'yasaklama', 'duraklama', 'saklama' kara para sayılmaz (#617, #476)
    ("kara para", "yüksek", r"kara para|\baklama", r"kara para|\baklama|money.?launder|laundering|suspicious activity"),
    ("kaza/zarar", "yüksek", r"\bkaza(?:s[ıi]|y[ıi]|da|dan|lar[ıi]?|n[ıi]n)?(?![a-zçğıöşü])|ölüm|öldü|yaralan|yang[ıi]n|patlama|çöktü|çökme", r"kaza|arıza|yangın|patlama|duman|accident|death|dead|killed|injur|fire\b|explosion|collapse|crash|incident|fault|outage|smoke"),
    # Beklentiye göre sonuç ('beklentilerin üzerinde/altında', 'sürpriz', 'rekor'): kaynak yalnızca 'veri yayımlandı' diyorsa uydurmadır (v3 #4)
    ("beklentiye göre sonuç", "yüksek", r"beklenti(?:ler)?(?:in|nin)\s+(?:üzer|alt|üst)\w*|beklentilerden\s+(?:yüksek|düşük|iyi|kötü|fazla|az)|beklenenden|sürpriz|\brekor\w*",
     r"expect|\bbeat|\bmiss|surpris|record|exceed|above|below|\btops?\b|fall.? short|beklenti|beklenen|sürpriz|rekor|üzerinde|altında",
     # KOŞULLU/varsayımsal öbek ("beklenenden zayıf kalırsa …") kaynağa atfedilen bir olgu değildir: kavram eşleşmesinden çıkarılır
     r"[^.;,]*(?:beklenti|beklenen|sürpriz|rekor)[^.;,]*(?:[ıiuü]rs[ae]|[ae]rs[ae]|halinde|durumunda)\b"),
    # 'duman gözlendi' kaynağı 'arıza' kavramını AKLAMAZ: arıza ayrı kavram (M3.7 #3 sızıntısı; kaza/zarar kalıbındaki 'duman' arızayı kanıtlamaz)
    ("arıza/aksama", "yüksek", r"\barıza\w*|aksama\w*|bozulma\w*|bozuldu", r"arıza|aksama|bozul|outage|malfunction|fault|failure|breakdown|disruption|glitch|defect|stoppage|halt|shutdown"),
    ("siber olay", "yüksek", r"siber|veri ihlali|fidye|hack", r"siber|veri ihlali|cyber|hack|ransom|attack|breach|vulnerab|exploit|leak"),
    ("geri çağırma/arıza", "yüksek", r"geri çağır|ürün hatas[ıi]|donan[ıi]m hatas[ıi]", r"geri çağır|recall|defect|malfunction|outage|glitch|bug\b"),
]

FEATURE = [
    ("performans/hız", "orta", r"performans|\bh[ıi]z\b|h[ıi]zl[ıi]|verimlili[kğ]|verimli\b|enerji tasarruf|güç tüketim", r"performans|hız|verim|perform|faster|speed|fast|efficien|power|watt|throughput|bandwidth|latency|accelerat|supercharg", FINANCIAL_PERF),
    ("grafik/medya", "orta", r"görsel|görüntü kalitesi|çözünürlü[kğ]|grafik|oyun\b|oyunlar|ses komut|ses kalitesi", r"görsel|grafik|oyun|ses|visual|graphics|display|gpu|rtx|resolution|game|gaming|video|audio|voice|sound|siri|4k|render|entertainment"),
    ("bulut/altyapı", "orta", r"\bbulut\b|bulut hizmet|altyap[ıi]|veri merkez|sunucu|hesaplama kapasite", r"bulut|altyapı|veri merkez|sunucu|cloud|azure|infrastructure|data ?cent|server|compute|rack|datacenter|ai factor"),
    ("ekosistem/entegrasyon", "orta", r"ekosistem|entegr|uyumlu|uyumlulu[kğ]|birlikte çal[ıi]ş", r"ekosistem|entegr|uyum|ecosystem|integrat|compatib|interoper|works with|connect|partner|alongside|with\b|supercharg|powered|\bby\b"),
    ("yapay zekâ", "orta", r"yapay zek|makine öğren", r"yapay zek|makine öğren|\bai\b|artificial|machine learning|agentic|llm|gemini|copilot|siri|neural|generative"),
    ("güvenlik/etik", "orta", r"güvenlik|etik\b|etik sorun|sorumlu", r"güvenlik|etik|sorumlu|secur|safe|safety|ethic|responsib|trust|privacy|risk"),
    ("pil/depolama/donanım", "orta", r"batarya|\bpil\b|depolama|bellek\b|işlemci|\bçip\b|yonga", r"batarya|pil|depolama|bellek|işlemci|çip|yonga|battery|storage|memory|processor|\bchip|silicon|cpu|gpu|nvme|ssd"),
    ("içerik iddiası", "orta", r"göstergelerin değerlendirmesi|bildiri(nin)? içeri|ayr[ıi]nt[ıi]l[ıi] (veri|bilgi)", r"statement|minutes|report|data|indicator|release|filing|8-k|10-k|10-q"),
]

TERMS = [  # sözlük (glossary) terimleri: Türkçe karşılığı yalnızca KAYNAKTA İngilizce terimi geçiyorsa kullanılabilir
    ("çapraz işlem", "orta", r"çapraz işlem", r"çapraz|cross.?trad"),
    ("menkul kıymet", "orta", r"menkul k[ıi]ymet", r"menkul|securit"),
    ("icra işlemi", "orta", r"icra işlem", r"icra|enforcement"),
    ("şüpheli faaliyet", "orta", r"şüpheli faaliyet", r"şüpheli|suspicious"),
    ("kayıtlı fon", "orta", r"kay[ıi]tl[ıi] fon", r"kayıtlı fon|registered fund|registered"),
    ("yatırım danışmanı", "orta", r"yat[ıi]r[ıi]m danışman", r"danışman|advis"),
    ("saklama (custody)", "orta", r"\bsaklama|\bemanet", r"\bsaklama|custod"),  # M10.53: 'yasaklama' saklama değil (#617)
]

CONCEPTS = RISK + FEATURE + TERMS


PROCESS_CONCEPTS = {"tutuklama", "suçlama", "soruşturma", "dava", "yaptırım", "ihlal", "iflas", "kara para"}  # hukuki/düzenleyici SÜREÇ kavramları


def process_concepts_in(statement: str) -> list[tuple[str, str]]:
    """İfadede geçen hukuki/düzenleyici süreç kavramları: [(ad, kaynak kalıbı)] (M3.8 süreç-etkisi denetimi için)."""
    s = fold(statement)
    return [(e[0], e[3]) for e in RISK if e[0] in PROCESS_CONCEPTS and re.search(e[2], s)]


def ungrounded_concepts(statement: str, source_text: str, table=None) -> list[tuple[str, str]]:
    """Metinde geçen ama kaynak metinde karşılığı olmayan kavramlar: [(kavram, ağırlık)]. Hem metin hem kaynak `fold`lanır."""
    s, src = fold(statement), fold(source_text)
    out = []
    for entry in (table or CONCEPTS):
        name, weight, tr, source_pat = entry[:4]
        exempt = entry[4] if len(entry) > 4 else None
        text = re.sub(exempt, " ", s) if exempt else s  # bağlama göre başka anlam taşıyan öbek (ör. 'fon performansı') kavram sayılmaz
        if re.search(tr, text) and not re.search(source_pat, src):
            out.append((name, weight))
    return out
