"""Katı yorum denetimleri (M3.7 / P0 + P3). `service.ground_detailed` içinde gerçek (mock olmayan) sağlayıcı çıktısına uygulanır.

Bir model yorumu şu ADIMLARIN HEPSİNDEN geçmedikçe gösterilmez; başarısız olan ifade çıkarılır ve "dayanak bulunamadı / çıkarıldı"
kaydıyla bilinmeyenlere yazılır:
  1. kaynak takma adı geçerli                          (ref)
  2. KELİMESİ KELİMESİNE alıntı, gösterilen kaynakta var (evidence)  ← "sırf isim/sayı içermiyor diye geçmesin" kuralı
  3. kaynakta olmayan sayı / özel isim yok               (number / name)
  4. yüksek riskli / olgusal kavramın kaynakta karşılığı var (concept)
  5. niyet / açıklayıcı neden-sonuç ifadesi varsa ALINTININ KENDİSİNDE dayanak işareti var (intent / cause)
  6. her cümle çekinceli, atıflı veya "bilgi yok" türü; kesin/genelleyici ifade yok (unhedged)
  7. bilinen yanlış çeviri ve İngilizce sızıntı yok       (language)
Hepsi sezgiseldir; geçmesi doğruluk anlamına GELMEZ (rapor: kaçırılanlar).
M10.0: 2, 5 ve 6 (alıntı, niyet/neden, 'unhedged') ve kesin çıkarım fiili `prediction` bölümüne UYGULANMAZ (kesin yön istenen davranış);
3, 4, gövde iddiası ve 7 tahmine de uygulanır (service._ground_prediction).
"""
import re

from .concepts import fold
from .guards import DEFINITIVE_RE

# --- çekince / atıf / kesinlik ---
HEDGE = re.compile(
    r"\w*(?:a|e)bil(?:ir|ece|ecek|ece[gğ]|iyor)\w*|olas[ıi]|olas[ıi]l[ıi]k|muhtemel|mümkün|belki|ihtimal|\be[gğ]er\b|görünebil|varsay[ıi]m|"
    r"olursa|olmazsa|kal[ıi]rsa|uygulan[ıi]rsa|durumunda|halinde|\w+(?:[ıi]rsa|irse|ursa|ürse|arsa|erse)\b", re.I)
# M3.8: ÖNERME ("Eğer S1 doğruysa …") çekince DEĞİLDİR: yalnızca kaynağın doğru olduğunu varsayar, ardından gelen etkiyi ihtiyatlı yapmaz.
PREMISE = re.compile(r"\be[gğ]er\s+s\d+(?:\s*(?:,|ve|veya)\s*s\d+)*\s+do[gğ]ruysa\b")
# yüklemi gerçekten ihtiyatlı yapan kipler/sözcükler (koşul sözcükleri bunlara DAHİL DEĞİL)
MODAL = re.compile(r"\w*(?:a|e)bil(?:ir|ece|ecek|ece[gğ]|iyor)\w*|olas[ıi]|muhtemel|mümkün|belki|ihtimal|görünebil|varsay[ıi]m", re.I)
ATTRIB = re.compile(r"ba[sş]l[ıi][gğ]a göre|\bgöre\b|bildirildi|bildirdi|öne sürül|belirtildi|belirtti|iddia|aç[ıi]klad[ıi]|duyurdu|aktar|söyledi|ifade edil", re.I)
EPISTEMIC = re.compile(r"belirsiz|bilgi (?:yok|yetersiz|bulunmuyor|verilmemi[sş])|bilinmiyor|yeterli (?:bilgi|veri)|kan[ıi]t (?:yok|bulunmuyor)|(?:kesin|garanti) değil", re.I)
ASSERTIVE = re.compile(
    r"\bmevcuttur|\bvard[ıi]r\b|bulunmaktad[ıi]r|görülmektedir|bilinmektedir|kabul edilmektedir|\byayg[ıi]nd[ıi]r|\bgenellikle|çoğunlukla|"
    r"her zaman|\bdaima|kesinlikle|[sş]üphesiz|aç[ıi]kça|mutlaka|kuşkusuz", re.I)

# --- niyet / açıklayıcı neden-sonuç ---
INTENT = re.compile(r"amaç|amac[ıi]|hedef|niyet|planla|\bplan\b|strateji|kasıt|çaba|gayret|istiyor|talep ed|(?:mak|mek)\s+için|doğrultusunda|"
                    r"(?:ma|me)\w{0,3}\s+yönelik|maksad[ıi]yla|(?:mak|mek)\s+(?:olabilir|olabilecek|olas[ıi])", re.I)
# M3.8: 'sonucunda' ÇIKARILDI — "X sonucunda … etkilenebilir" çoğu kez etki yönündedir, açıklayıcı neden değil (v3'te 3 yanlış pozitif / 1 doğru engelleme)
CAUSAL = re.compile(r"nedeniyle|yüzünden|çünkü|\w+[dt][ıiuü][ğg][ıiuü]\s+için|dolay[ıi]s[ıi]yla|bu yüzden|bu nedenle|sayesinde|kaynaklan|dolay[ıi]\b|etkisiyle|tetikle", re.I)
INTENT_MARK = re.compile(r"\bto\s+(?:advance|scale|address|raise|enable|accelerate|expand|improve|support|help|bring|drive|build|strengthen|deliver|power|unlock|protect|reduce|increase|boost|create|simplify|ensure|prevent|combat|promote)\b|\baims?\b|\bplans?\b|\bintend|\bseeks?\b|strategy|\bgoal|mission|purpose|designed|in order|so that|vows?|pledge|committed|amaç|hedef|plan|strateji")
# M3.8: 'sonrası/after' gibi BAĞLAMA GÖRE değişen sözcükler otomatik nedensellik kanıtı DEĞİLDİR (zamansal sıra ≠ neden).
CAUSE_STRONG = re.compile(r"because|due to|as a result|owing|in response|response to|triggered|sparked|\bcaus(?:e|ed|es|ing)\b|\bleads? to\b|sonucunda|nedeniyle|yüzünden|çünkü")
CAUSE_WEAK = re.compile(r"\bafter\b|\bamid\b|following|\bover\b|\bgiven\b|hence|ardından|sonras[ıi]|\bsonra\b")
CAUSE_MARK = re.compile(CAUSE_STRONG.pattern + "|" + CAUSE_WEAK.pattern)  # geriye dönük uyumluluk (M3.7 testleri)
REPORTED = re.compile(r"bildirildi|bildirdi|belirtildi|belirtti|öne sürül|iddia|aktar|söyledi|aç[ıi]klad[ıi]|duyurdu|ba[sş]l[ıi][gğ]a göre|ifade edil")

# M3.8: kesin çıkarım fiilleri — 'X, Y'yi gösterir/kanıtlar/doğrular' çekinceli bir ön ekle ('olası olarak') bile kesin bir yargıdır
INFER_DEF = re.compile(
    r"\b(?:göster(?:ir|iyor|ecek|mektedir)|kanıtl(?:ar|ıyor|ayacak)|doğrul(?:ar|uyor|ayacak)|ima ed(?:er|iyor|ecek)|"
    r"işaret ed(?:er|iyor|ecek|mektedir)|anlamına gel(?:ir|iyor|ecek|mektedir)|yol aç(?:ar|ıyor|acak)|neden ol(?:ur|uyor|acak)|"
    r"sebep ol(?:ur|uyor|acak)|sonuçlan(?:ır|acak)|ortaya koy(?:ar|uyor|acak)|teyit ed(?:er|iyor|ecek)|açığa çıkar(?:ır|ıyor|acak))\b(?!\s+olabil(?:ir|ece[kğ]\w*))", re.I)  # 'gösteriyor olabilir': fiilin kendisi 'olabilir' ile çekincelenmiş (ön ek çekince hâlâ yetmez)
# M3.8: haber/belge GÖVDESİ bilgisi — uygulama yalnızca başlık gördüğü için 'metin/rapor şunu içeriyor/ayrıntılandırıyor' yazılamaz
CONTENT_CLAIM = re.compile(
    r"(?:makale|haber|rapor|belge|bildiri|duyuru|bülten|metin|yaz[ıi]|açıklama)\w*\s+(?:\w+\s+){0,2}"
    r"(?:ayr[ıi]nt[ıi]|detay|içer(?:ir|mekte|diğ|iyor)|yer al|ele al|inceli|vurgula|tart[ıi]ş|ortaya koy|paylaş)\w*"
    r"|(?:ayr[ıi]nt[ıi]|detay)\w*\s+(?:ver|sun|içer|açıkla|paylaş)\w*|içeri[gğ]in(?:de|e|i|den)\b|gövde\w*|metnin\w*", re.I)
# M3.8: etki fiilleri (hedef: hukuki/düzenleyici SÜREÇ sonucu hakkında somut etki iddiası)
EFFECT_VERB = re.compile(
    r"artır|azalt|zorlaştır|kolaylaştır|hızlandır|yavaşlat|etkile|ilerlet|güçlendir|zayıflat|geciktir|engelle|tetikle|baskıla|"
    r"yükselt|düşür|sınırla|kısıtla|etki ed|sonuçlan|belirle|değiştir", re.I)


def sentences(text: str) -> list[str]:
    # Bölme yalnızca BÜYÜK harfle başlayan sonraki cümlede: "A.Ş. ve", "Inc. ile" gibi kısaltmalar cümle sonu sayılmaz
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ«\"“\[(])", text.strip()) if s.strip()]


FUTURE_MODIFIER = re.compile(r"\b\w*(?:acak|ecek)\s+(?:olan|olduğu|olanlar)\w*|\bgelecek\b")
ATTRIB_FWD = re.compile(r"\bgöre\b")  # "Başlığa göre …", "X'e göre …": atıf ÖNDE; aynı bölümün sonraki (ve/veya ile bağlı) yan tümcelerini de kapsar
HARD_SPLIT = re.compile(r";|\s(?:ama|fakat|ancak|oysa)\s")  # bağımsız bölüm sınırı: atıf kapsamı burada biter
COORD_SPLIT = re.compile(r"\s(?:ve|veya|ya da)\s")  # eşgüdüm: aynı bölüm içindeki yan tümceler


# Yüklem farkındalığı (düzenli ifade + küçük sözcük sınıfları): bağlaçtan ÖNCEKİ sözcük sonlu bir fiil çekimiyse ('yükselir ve …', 'açıkladı ve …') bağlaç yan tümceleri
# ayırır; değilse ('faiz oranları ve sermaye akımları etkilenebilir') ortak yüklemli özne/nesne listesidir ve bölünmez.
#  - '-abil-' yalnızca ÇEKİM sonekiyle biten sözcükte fiildir ('etkilenebilir', 'düşebilecek'); 'kabiliyet' gibi iç içe geçen dizi fiil değildir.
#  - Geniş zaman: Türkçede tek heceli gövdeler -ar/-er alır (düş-er, art-ar), çok heceli gövdeler -ir/-ır/-ur/-ür alır (yüksel-ir, azal-ır). Bu yüzden -er/-ar yalnızca
#    TEK ÜNLÜLÜ gövdede, -ir/-ır/-ur/-ür yalnızca ÇOK ÜNLÜLÜ gövdede (veya tek heceli istisna fiillerde: olur, alır, kalır…) fiil sayılır.
#    Fiil gibi görünen yaygın adlar açıkça listelenir (AORIST_NOUNS); liste dardır ve yalnızca bu alanda ad olarak geçen sözcükleri içerir.
VOWELS = "aeıioöuü"
SHORT_STEM_IR = {"olur", "alır", "kalır", "verir", "bilir", "görür", "bulur", "durur", "varır", "sanır", "ölür", "vurur"}
AORIST_NOUNS = {"haber", "pazar", "zarar", "kader", "bakır"}  # her bağlamda ad: 'zarar ve gelir', 'haber ve …'
# AD/FİİL EŞSESLİLERİ: sözcük başına koşulsuz karar verilemez. Yalnızca BİR ÖNCEKİ sözcük bağlam ipucu verirse fiil sayılır:
#   'object'  : önceki sözcük belirtme hâlinde (-ı/-i/-u/-ü, -yı…) bir nesne ise geçişli fiil ('piyasayı etkiler'); 'etkiler' ayrıca 'etki'nin çoğuludur ('olumlu etkiler').
#   'subject' : önceki sözcük belirleyici/sıfat değilse ('sorun gider' fiil; 'yüksek gider', 'bu gider' ad).
# Sınırlar: 'piyasa etkiler ve …' (nesnesiz) ve 'sermaye gider ve …' (ad tamlaması) yanlış okunabilir; bkz. test_known_limits_of_context_cues.
CONTEXT_VERBS = {"etkiler": "object", "gider": "subject"}
DETERMINERS = {"bu", "şu", "o", "her", "bazı", "tüm", "bütün", "yeni", "ilk", "son", "ek", "toplam", "genel", "yüksek", "düşük", "büyük", "küçük", "olumlu", "olumsuz",
               "olası", "diğer", "başka", "aynı", "bir", "iki", "birçok", "çeşitli", "dolaylı", "doğrudan", "ana", "temel", "ortalama", "net", "brüt"}
# Önceki sözcüğün YÜZEY ipuçları (morfoloji çözümlemesi değil): ACCUSATIVE belirtme hâli kalıpları (piyasa-yı, karar-ın-ı, hisse-ler-i, faiz-i); ADJECTIVAL sıfat/ad türeten ekler
# (-li/-lı/-lu/-lü, -lık, -sız, -ki: önemli, güçlü, yıllık, bugünkü). Yalnızca '-ı/-i/-u/-ü' ile bitmek belirtme hâli kanıtı DEĞİLDİR: 'önemli', 'güçlü' sıfattır.
ACCUSATIVE_STRONG = re.compile(r"(?:y[ıiuü]|n[ıiuü]|l[ae]r[ıi])$")  # tamponlu/iyelikli/çoğul belirtme: piyasa-yı, karar-ın-ı, hisse-ler-i (tek başına yeterli ipucu)
# Çıplak ünsüz+ünlü (yatırım-ı, karar-ı, faiz-i): belirtme hâli OLABİLİR ama sıfatlar ve yalın adlar da böyle biter (ciddi, sıkı, geçici, yeni, kredi, enerji).
# Bu yüzden ZAYIF ipucudur ve yalnızca ÖZNE bulunduğunda (nesneden önce belirleyici olmayan bir sözcük daha) fiil kanıtı sayılır.
ACCUSATIVE_WEAK = re.compile(r"[bcçdfgğhjklmnprsştvyz][ıiuü]$")
ADJECTIVAL = re.compile(r"(?:l[ıiuü]k?|s[ıi]z|s[uü]z|ki)$")
FINITE_TAIL = re.compile(
    r"(?:[ae]bil(?:ir|ece[kğ]|iyor)\w{0,5}|(?:acak|ecek|[ıiuü]yor|makta|mekte)\w{0,5}|m[ıiuü]ş\w{0,4}|"
    r"(?:[ln]d[ıiuü]|[rz]d[ıiuü]|ad[ıi]|yd[ıi]|[şçkpt]t[ıiuü]|l[ae]d[ıi])(?:lar|ler)?)$")  # 'l[ae]d[ıi]': etkile-di, hedefle-di (vowel-final -le/-la fiilleri)


# Zaman/ardıllık öbekleri ('düzenleme sonrası', 'veri öncesi', 'karar sırasında'): öbek bir zarf tümleci olarak nesne öbeğinin önüne gelir; içindeki isim özne DEĞİLDİR.
TEMPORAL_HEADS = {"sonrası", "sonrasında", "öncesi", "öncesinde", "sırasında", "esnasında", "ardından"}


# 'X-den sonra/önce' (ayrılma hâli + sonra/önce) ve 'V-dıktan sonra' (zaman tümcesi): ayrılma hâli eki olmadan 'sonra/önce' zaman öbeği sayılmaz.
# '-ınca/-ince/-unca/-ünce' (zarf-fiil, 'yayımlanınca', 'olunca'): kısa sözcükleri ('ince', 'pince', 'bence') dışlamak için en az 6 harf aranır (en kısa zaman fiili 'olunca'/'alınca' = 6). 'ile birlikte' gibi yapılar KAPSAM DIŞI.
# Zarf-fiil gibi biten ama ağırlıkla AD olan sözcükler ('çekince' = reservation). Koşulsuz dışlanmaz: yalnızca başta veya bir sıfat/belirleyiciden sonra gelirse ad öbeğinin başıdır
# ('önceki çekince'); önünde aday bir özne varsa ('şirket çekince') zaman fiili sayılmaya devam eder. Sıfat + 'olunca' ('büyük olunca') bu kümede DEĞİLDİR, zaman tümcesi kalır.
NOUN_HOMOGRAPHS = {"çekince"}


def is_modifier(w: str) -> bool:
    return w in DETERMINERS or bool(ADJECTIVAL.search(w))


CONVERB_WHEN = re.compile(r"(?:ınca|ince|unca|ünce)$")
TEMPORAL_ADVERBS = {"sonra", "önce"}
ABLATIVE = re.compile(r"(?:d[ae]n|t[ae]n)$")
VERBAL_ABLATIVE = re.compile(r"[dt][ıiuü]k(?:tan|ten)$")


def has_subject(earlier) -> bool:
    """Nesne öbeğinin ÖNCESİNDE özne var mı? Atlananlar: nesnenin belirleyen/sıfat sözcükleri (DETERMINERS, ADJECTIVAL) ve zaman öbekleri (TEMPORAL_HEADS + hemen öncesindeki
    isim). Geriye kalan ilk sözcük özne sayılır. ('düzenleme yeni yatırımı' → 'yeni' atlanır, 'düzenleme' özne; 'bu ciddi etkiler' → özne kalmaz;
    'düzenleme sonrası ciddi etkiler' → zaman öbeği atlanır, özne kalmaz; 'düzenleme sonrası piyasa yeni yatırımı' → 'piyasa' gerçek özne.)"""
    tokens = [earlier] if isinstance(earlier, str) else list(earlier or ())
    skip = set()
    for i, w in enumerate(tokens):
        if w in TEMPORAL_HEADS:
            skip.update({i, i - 1} if i else {i})
        elif len(w) >= 6 and CONVERB_WHEN.search(w) and not (w in NOUN_HOMOGRAPHS and (not i or is_modifier(tokens[i - 1]))):  # 'veri yayımlanınca': zaman fiili + kendi öznesi ('veri') öbeğin parçası
            skip.update({i, i - 1} if i else {i})
        elif w in TEMPORAL_ADVERBS and i and ABLATIVE.search(tokens[i - 1]):  # 'düzenlemeden sonra', 'karardan önce'
            skip.update({i, i - 1})
            if VERBAL_ABLATIVE.search(tokens[i - 1]) and i > 1:  # 'veri yayımlandıktan sonra': zaman tümcesinin kendi öznesi ('veri') de öbeğin parçası
                skip.add(i - 2)
    return any(i not in skip and w not in DETERMINERS and not ADJECTIVAL.search(w) for i, w in enumerate(tokens))


def is_finite(word: str, prev: str | None = None, earlier=()) -> bool:
    if word in AORIST_NOUNS:
        return False
    if word in CONTEXT_VERBS:
        if not prev or prev in DETERMINERS or ADJECTIVAL.search(prev):
            return False  # başta/belirleyici/sıfat sonrası: ad öbeği ('önemli etkiler', 'yıllık gider')
        if CONTEXT_VERBS[word] == "subject" or ACCUSATIVE_STRONG.search(prev):
            return True
        return bool(ACCUSATIVE_WEAK.search(prev)) and has_subject(earlier)
    if FINITE_TAIL.search(word):
        return True
    if len(word) < 4 or word[-2:] not in {"er", "ar", "ir", "ır", "ur", "ür"}:
        return False
    stem_vowels = sum(ch in VOWELS for ch in word[:-2])
    if word[-2:] in {"er", "ar"}:
        return stem_vowels == 1
    return stem_vowels >= 2 or word in SHORT_STEM_IR


def predicate_clauses(block: str) -> list[str]:
    """`ve/veya/ya da` yalnızca solundaki sözcük sonlu fiil ise yan tümceyi ayırır (yüklem farkındalıklı bölme; eşsesliler için bir önceki sözcük bağlamı kullanılır)."""
    parts, last = [], 0
    for m in COORD_SPLIT.finditer(block):
        words = [w.strip(".,;:!?") for w in block[last:m.start()].split()]
        words = [w for w in words if any(c.isalpha() for c in w)]
        if words and is_finite(words[-1], words[-2] if len(words) > 1 else None, words[:-2]):
            parts.append(block[last:m.start()])
            last = m.end()
    parts.append(block[last:])
    return parts


def definitive_unqualified_clause(f: str) -> str | None:
    """Kesin gelecek/süreklilik kipi taşıyan ve ne kendi yan tümcesinde ihtimal kipi (MODAL) ne de kapsayan bir atıf bulunan yan tümceyi döner.
    Kapsam: (1) `;` ve ama/fakat/ancak/oysa bağımsız bölüm başlatır, atıf bölümler arasında GEÇMEZ; (2) önde atıf ('… göre') kendi bölümünün sonraki
    ve/veya yan tümcelerini kapsar; (3) fiil atıfı (açıkladı, bildirildi…) yalnızca kendi yan tümcesini kapsar; (4) ihtimal kipi yalnızca kendi yan tümcesini niteler.
    `f`: `fold`lanmış, önermesi ('Eğer S1 doğruysa') çıkarılmış cümle."""
    f = FUTURE_MODIFIER.sub(" ", f)  # yüklem değil: 'kararlar alacak olan bankalar', 'gelecek çeyrek'
    for block in HARD_SPLIT.split(f):
        covered = False
        for clause in predicate_clauses(block):
            covered = covered or bool(ATTRIB_FWD.search(clause))
            if DEFINITIVE_RE.search(clause) and not (covered or ATTRIB.search(clause) or MODAL.search(clause)):
                return clause.strip()
    return None


def unqualified_block(f: str) -> str | None:
    """Kendi içinde çekince (HEDGE), atıf (ATTRIB) veya 'bilgi yok' (EPISTEMIC) taşımayan yan tümceyi döner. Bağımsız bölümler `HARD_SPLIT` ile,
    bölüm içindeki ayrı yüklemli yan tümceler `predicate_clauses` ile ayrılır: bir yan tümcedeki çekince/atıf başkasını muaf tutmaz.
    Önde atıf ('… göre') kendi bölümünün sonraki yan tümcelerini kapsar. Ortak yüklemli isim listeleri bölünmez."""
    for block in HARD_SPLIT.split(f):
        covered = False
        for clause in predicate_clauses(block):
            covered = covered or bool(ATTRIB_FWD.search(clause))
            if re.search(r"\w", clause) and not (covered or HEDGE.search(clause) or ATTRIB.search(clause) or EPISTEMIC.search(clause)):
                return clause.strip()
    return None


def unqualified_sentences(text: str) -> list[str]:
    """Çekincesiz / genelleyici / kesin cümleler. Çekince (olabilir, olası, eğer…), atıf (başlığa göre, bildirildi…) veya
    'bilgi yok' ifadesi taşımayan HER cümle ve 'mevcuttur, genellikle, açıkça…' gibi kesinlik kalıbı taşıyan cümleler döner."""
    bad = []
    for s in sentences(text):
        f = PREMISE.sub(" ", fold(s))  # "Eğer S1 doğruysa" tek başına çekince sayılmaz
        if ASSERTIVE.search(f):
            bad.append(s)
        elif definitive_unqualified_clause(f):
            bad.append(s)  # kesin gelecek/süreklilik kipi ("düşecek", "bozacaktır"): koşul sözcüğü ('düşerse', 'eğer') veya BAŞKA bir yan tümcedeki ihtimal kipi etkiyi ihtiyatlı yapmaz
        elif unqualified_block(f):
            bad.append(s)  # her bağımsız bölümün KENDİ çekincesi/atfı/'bilgi yok'u olmalı; başka bölümdekiler muaf tutmaz
    return bad


def evidence_ref(evidence: str, refs: list[str], ref_texts: dict[str, str]) -> str | None:
    """Alıntı, gösterilen kaynaklardan birinin başlığında/yayıncı iddiasında/sistem notunda KELİMESİ KELİMESİNE geçiyor mu?
    (büyük/küçük harf, boşluk, uçtaki tırnak/noktalama toleranslı). En az 2 sözcük ve 8 karakter."""
    ev = fold(evidence).strip(" \"'«»“”.,;:!?-–—")
    if len(ev) < 8 or not (2 <= len(ev.split()) <= 14):  # çok uzun alıntı (tüm başlık) denetimi anlamsız kılar
        return None
    for r in refs:
        if ev in ref_texts.get(r, ""):
            return r
    return None


# M10.55: işaretli çıkarım ('inference' türü) kaynağa ATFEDİLEMEZ: kaynağın söylemediği bir niyet/neden "kaynak belirtiyor" diye sunulamaz.
SOURCE_ATTRIB = re.compile(r"\bgöre\b|belirt(?!isi)|bildir(?:il|iyor|di|ir\b)|öne sürül|ifade ed|iddia ed|aç[ıi]kland[ıi]|kaynak\w*[^.]{0,60}?(?:söyl|aktar|yaz)")


def intent_cause_problem(text: str, evidence: str, kind: str = "") -> str | None:
    f, ev = fold(text), fold(evidence)
    if kind == "inference":
        # Çıkarım türünde niyet/neden-sonuç serbesttir (çekince ayrıca `unqualified_sentences` ile zorunlu); yalnız kaynağa atfedilemez.
        m = SOURCE_ATTRIB.search(f)
        return f"çıkarım kaynağa atfedilmiş («{m.group()}»); kaynakta yazmayan çıkarım kaynak bilgisi gibi sunulamaz" if m else None
    if INTENT.search(f) and not INTENT_MARK.search(ev):
        return "niyet/amaç/strateji ifadesi var ama alıntıda amaç belirten bir dayanak yok"
    if CAUSAL.search(f) and not CAUSE_STRONG.search(ev):
        # Yalnızca zamansal sıra bildiren alıntı ('Arıza sonrası … durdu') açıkça KAYNAĞA ATFEDİLEN ('… bildirildi') bir ifadeyi destekler;
        # atıfsız/varsayımsal neden-sonuç kurmayı desteklemez.
        if CAUSE_WEAK.search(ev) and REPORTED.search(f):
            return None
        return "açıklayıcı neden-sonuç ifadesi var ama alıntıda neden belirten bir dayanak yok (zamansal sıra 'sonrası/after' neden sayılmaz)"
    return None


# M10.55: kaynakta olmayan KARAR/SONUÇ (dar). Gerçek örnekler: A11/#18 ve #916 "FOMC bildirisiyle faiz oranlarını sabit tutma kararı aldı",
# M10.54 #916 "faizlerin sabit kalacağı belirtilir" (kaynak yalnız "Federal Reserve issues FOMC statement"). Doğru olan: #1021 "faizleri artırarak"
# (kaynak "Fed raises interest rates"). Yalnız faiz kararı kapsanır; başka kurum/karar fiili gerçek veride uydurma olarak görülmedi.
RATE_DECISION = re.compile(r"\bfaiz\w*\s+(?:\w+\s+){0,2}?(sabit\s+(?:tut|kal|b[ıi]rak)|art[ıi]r|yükselt|indir|düşür)\w*")
RATE_CATEGORY = {"sabit": "hold", "artır": "up", "artir": "up", "yükselt": "up", "indir": "down", "düşür": "down"}
SRC_RATE = re.compile(r"\brates?\b|interest|fomc|\bfaiz")
SRC_DECISION = {
    "hold": re.compile(r"\b(?:holds?|held|keeps?|kept|leaves?|left|maintain\w*|unchanged|steady|pause[sd]?)\b|sabit"),
    "up": re.compile(r"\b(?:raise[sd]?|raising|hikes?|hiked|hiking|increase[sd]?)\b|art[ıi]r|yükselt"),
    "down": re.compile(r"\b(?:cuts?|cutting|lower\w*|reduce[sd]?|reducing)\b|indir|düşür"),
}
CLAUSE_SPLIT = re.compile(r"[.;,!?]|\s(?:ve|ama|fakat|ancak)\s")


def fabricated_outcome(text: str, source_text: str) -> str | None:
    """Yan tümcede çekincesiz/koşulsuz bir faiz kararı yazılmış ve atıf yapılan kaynak metninde aynı karar (faiz sözcüğü + aynı yön)
    yoksa nedeni döner. Çekinceli/koşullu yan tümce ('faizleri artırırsa', 'artırabilir') olgu iddiası sayılmaz."""
    src = fold(source_text)
    for clause in CLAUSE_SPLIT.split(fold(text)):
        m = RATE_DECISION.search(clause)
        if not m or HEDGE.search(clause):
            continue
        cat = next(c for k, c in RATE_CATEGORY.items() if m.group(1).startswith(k))
        if not (SRC_RATE.search(src) and SRC_DECISION[cat].search(src)):
            return f"kaynakta olmayan faiz kararı («{m.group()[:60]}»); kaynak böyle bir kararı yazmıyor"
    return None


def inference_problem(text: str) -> str | None:
    """Kesin çıkarım fiili ('gösterir', 'kanıtlar', 'yol açar'…): çekince ön ekte kalsa da yargı kesindir."""
    m = INFER_DEF.search(fold(text))
    return f"kesin çıkarım fiili ('{m.group()}'): kaynaklar bunu göstermiyor, yorum kesin bir yargıya dönüşüyor" if m else None


def content_claim_problem(text: str, evidence: str) -> str | None:
    """Uygulama haber/duyuru GÖVDESİNİ görmez; 'rapor ayrıntıları içeriyor/sunuyor' gibi içerik bilgisi alıntıda yoksa çıkarılır."""
    m = CONTENT_CLAIM.search(fold(text))
    if m and not CONTENT_CLAIM.search(fold(evidence)):
        return f"haber/belge içeriği hakkında bilgi veriyor («{m.group()[:50]}») ama yalnızca başlık incelendi (gövde yok)"
    return None


def process_effect_problem(text: str, evidence: str, risk_concepts: list[tuple[str, str]]) -> str | None:
    """Hukuki/düzenleyici SÜREÇ kavramı (dava, soruşturma, yaptırım, ihlal, suçlama, iflas…) hakkında somut etki iddiası, o kavram
    ALINTININ KENDİSİNDE yoksa dayanaksızdır (kavram kaynağın başka yerinde geçse bile): 'şirket reddetti → dava zorlaşır' sıçraması.
    `risk_concepts`: [(kavram adı, kaynak kalıbı)] — metinde geçen yüksek riskli süreç kavramları."""
    if not EFFECT_VERB.search(fold(text)):
        return None
    ev = fold(evidence)
    missing = [name for name, source_pat in risk_concepts if not re.search(source_pat, ev)]
    if missing:
        return (f"'{missing[0]}' sürecine ilişkin somut bir etki iddiası var ama dayanak alıntıda bu süreç geçmiyor; "
                "bir olgunun (ör. şirketin inkârı) sürecin gidişini etkilediği kaynaktan çıkmıyor")
    return None


# ---- M10.56: çıkarım/senaryo kalite korumaları (dar; yalnız 'inference' ve 'scenario_*' türlerine uygulanır) ----
# Gerçek örnek: analiz #41 (olay #1292) olumsuz senaryo "kısıtlamalar artarsa … pozitif etki". Yalnız AÇIK değerlendirme sözcükleri
# ve hedef için iyi/kötü olduğu açık isim+yön çiftleri aranır (tek başına "azalabilir" hedefe göre iyi de kötü de olabilir).
GOOD_WORDS = re.compile(r"\bolumlu|\bpozitif|de[gğ]er kazan|fayda")
BAD_WORDS = re.compile(r"\bolumsuz|\bnegatif|bask[ıi] alt[ıi]nda|zarar gör")
# Hedef için iyi/kötü olduğu açık (isim + yön) çiftleri. iter2 gerçek örnekleri: olumsuz senaryoda "maliyetleri azalabilir" (#668, #682).
_UP, _DOWN = r"(?:art|yüksel)", r"(?:azal|düş|gerile)"
_PLUS = r"(?:gelir|sat[ıi][sş]|kâr|kar(?:[ıi]\b|lar|l[ıi]l)|talep|yat[ıi]r[ıi]m|güven|de[gğ]er)\w*"
_MINUS = r"(?:maliyet|risk|zarar|kay[ıi]p|kayb)\w*"
GOOD_PAIR = re.compile(rf"{_PLUS}\s+(?:\w+\s+)?{_UP}|{_MINUS}\s+(?:\w+\s+)?{_DOWN}")
BAD_PAIR = re.compile(rf"{_PLUS}\s+(?:\w+\s+)?{_DOWN}|{_MINUS}\s+(?:\w+\s+)?{_UP}")

# Analiz #41 (olay #1292): olumlu senaryo "kısıtlamaları artarsa … pozitif etki", olumsuz senaryo "kısıtlamaları azalırsa … negatif etki".
# Etkilenen şirket için yük olan bir kısıtlamanın ARTMASI olumlu senaryonun, KALKMASI olumsuz senaryonun koşulu olamaz (koşul = ilk virgüle kadar).
_BURDEN = r"(?:k[ıi]s[ıi]tlama|yasak|yapt[ıi]r[ıi]m|tarife|gümrük vergi|soru[sş]turma|dava|ceza)\w*\s+(?:\w+\s+)?"
BURDEN_UP = re.compile(_BURDEN + r"(?:art|yüksel|geni[sş]le|s[ıi]k[ıi]la[sş]|uza)")
BURDEN_DOWN = re.compile(_BURDEN + r"(?:azal|kald[ıi]r[ıi]l|sona er|gev[sş]e|dü[sş])")


def scenario_polarity_problem(kind: str, text: str) -> str | None:
    """Senaryonun SONUÇ kısmı (ilk virgülden sonrası; yoksa tüm metin) etiketin tersi yönde açık bir değerlendirme ("olumlu", "olumsuz")
    ya da açık bir isim+yön çifti ("maliyetleri azalabilir", "gelirleri artabilir") içeriyor ve etiket yönünde hiçbir işaret yoksa."""
    if kind not in ("scenario_positive", "scenario_negative"):
        return None
    f = fold(text)
    result = f.split(",", 1)[1] if "," in f else f
    pos = kind == "scenario_positive"
    wrong = (BAD_WORDS.search(result) or BAD_PAIR.search(result)) if pos else (GOOD_WORDS.search(result) or GOOD_PAIR.search(result))
    right = (GOOD_WORDS.search(result) or GOOD_PAIR.search(result)) if pos else (BAD_WORDS.search(result) or BAD_PAIR.search(result))
    if wrong and not right:
        return f"{'olumlu' if pos else 'olumsuz'} senaryonun sonucu ters yönde («{wrong.group()}»): koşul ile etki yönü çelişiyor"
    m = (BURDEN_UP if pos else BURDEN_DOWN).search(f.split(",", 1)[0])
    if m:
        return f"{'olumlu' if pos else 'olumsuz'} senaryonun koşulu ters yönde («{m.group()}»): kısıtlama/yaptırım koşulu ile etki yönü çelişiyor"
    return None


STOP = {"eğer", "eger", "bu", "ve", "ile", "için", "icin", "bir", "daha", "olabilir", "olarak", "gibi", "çok", "cok", "de", "da"}


def _stems(text: str) -> set[str]:
    return {w[:5] for w in re.findall(r"\w+", fold(text)) if len(w) >= 3 and w not in STOP}


def near_duplicate(text: str, others: list[str], threshold: float = 0.6) -> str | None:
    """Sözcük köklerinin (ilk 5 harf) Jaccard benzerliği eşiği aşan önceki bir yorum varsa (çıkarım/senaryo yeni bir şey söylemiyor)."""
    a = _stems(text)
    for o in others:
        b = _stems(o)
        if a and b and len(a & b) / len(a | b) >= threshold:
            return f"önceki bir yorumla büyük ölçüde aynı («{o[:60]}»)"
    return None


# Yön bildirmeyen "etkileyebilir": kim/ne yönde belli değil (M10.56 iter1: "ABD ekonomik büyüme hızını etkileyebilir.").
VAGUE_EFFECT = re.compile(r"etkile\w*|etki (?:ed|yarat|yap)\w*")
DIRECTION = re.compile(r"art[ıia]|azal|düş|yüksel|kolaylaş|zorlaş|hızlan|yavaşla|genişle|daral|güçlen|zayıfla|kazan|kaybet|kayb|"
                       r"başla|dur(?:dur|ur|abil)|kesil|olumlu|olumsuz|iyileş|kötüleş|gerile|sınırla|kısıtla")


def vague_effect_problem(kind: str, text: str) -> str | None:
    """Çıkarım/senaryo yalnız 'etkileyebilir' diyor ve hiçbir yön (artma/azalma/kolaylaşma…) bildirmiyorsa: yeni bilgi yok."""
    if kind not in ("inference", "scenario_positive", "scenario_negative"):
        return None
    f = fold(text)
    if VAGUE_EFFECT.search(f) and not DIRECTION.search(VAGUE_EFFECT.sub("", f)):
        return "yalnız 'etkileyebilir' diyor; etkinin yönü (artma/azalma, kolaylaşma/zorlaşma…) yok"
    return None
