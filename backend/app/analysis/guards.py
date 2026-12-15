"""Model çıktısı için sayı ve özel isim korumaları (M3.5).

Yerel/harici bir dil modeli yalnızca başlık ve üst veri görür; yine de eğitim verisinden "bildiği" tutarları, kişileri veya
şirket geçmişini yazabilir. Bu modül, çıktıdaki sayıları ve özel isimleri GİRDİDE gerçekten geçenlerle karşılaştırır:

  * olgu ve kaynak iddiası: kaynakta olmayan sayı VEYA özel isim içeriyorsa İFADE ÇIKARILIR (olgu gibi sunulmaz);
  * yorum ve karşı argüman: kaynakta olmayan SAYI içeriyorsa çıkarılır; kaynakta olmayan özel isim içeriyorsa ifade kalır
    ama `ungrounded_terms` ile işaretlenir (modelin kendi bilgisi, kaynaktan doğrulanmamış).

Sezgiseldir, kusursuz değildir: sayı yazıyla ("üç milyar") yazılırsa veya özel isim küçük harfle yazılırsa yakalanmaz.
Koruma halüsinasyon riskini AZALTIR, ortadan kaldırmaz.
"""
import re
from dataclasses import dataclass, field

NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
REF_RE = re.compile(r"\bS\d+\b")
CURRENCY = "$€£₺%"  # sayıdan ÖNCE gelirse anlamlı (%7, $3)
# Sayıdan SONRA gelirse anlamlı: büyüklük/para/yüzde birimi ("5 milyar", "3 dolar", "%"), küçük rakam olsa bile
UNIT_AFTER = re.compile(r"\s?(?:%|milyar|milyon|trilyon|bin\b|billion|million|trillion|dolar|euro|lira|tl\b|usd|eur|yüzde|percent|bps|puan|baz)", re.I)
UNIT_BEFORE = re.compile(r"(?:yüzde|percent)\s?$", re.I)
# Saat bilgisi (T12:56:00, 12:56) girdide geçse de "12" gibi sayıları aklamasın: tarih saatinin saat/dakika/saniye kısmı atılır
TIME_RE = re.compile(r"[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?")
LETTER = r"[^\W\d_]"
# Cümle başı olmayan, büyük harfle başlayan sözcük (apostrofa kadar: "NVIDIA'nın" -> "NVIDIA")
TOKEN_RE = re.compile(rf"{LETTER}[\w\-&]*")

def _fold_tr(s: str) -> str:
    """casefold + Türkçe büyük I düzeltmesi (M10.3): büyük noktalı I casefold ile i + U+0307 olur ve sözcüklerle eşleşmez."""
    return s.casefold().replace("i\u0307", "i")


# Büyük harfle yazılsa da "özel isim" sayılmayan genel sözcükler (Türkçe/İngilizce ay-gün adları, sık kullanılan kalıplar)
COMMON = {_fold_tr(s) for s in """
Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık
January February March April May June July August September October November December
Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar Monday Tuesday Wednesday Thursday Friday Saturday Sunday
Başlığa Başlık Kaynak Kaynaklar Yayıncı Haber Şirket Olay Bilgi Not Türkçe Ancak Ayrıca Bununla Dolayısıyla
""".split()}


# Girdide aynen geçen tarih/saat damgaları ve saat-dakika değerleri: modelin bunları OLDUĞU GİBİ yinelemesi serbesttir
# (ör. "2026-09-28T20:05:00 tarihinde"); aksi hâlde saatteki "20" geçerli olguyu yanlışlıkla çıkarırdı.
STAMP_RE = re.compile(r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?")
CLOCK_RE = re.compile(r"(?<!\d)\d{2}:\d{2}(?::\d{2})?(?!\d)")


def _stamp_variants(s: str) -> set[str]:
    v = {s, s.replace("T", " ")}
    for x in list(v):
        v.add(re.sub(r"(?:Z|[+-]\d{2}:?\d{2})$", "", x))
        v.add(re.sub(r"\.\d+", "", x))
        v.add(re.sub(r":\d{2}(?=(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?$)", "", x) if x.count(":") == 2 else x)
    return {x for x in v if x}


@dataclass(frozen=True)
class Corpus:
    numbers: frozenset[str]  # girdide geçen sayıların yalnızca-rakam biçimi
    words: frozenset[str]  # girdide geçen sözcükler (casefold)
    stamps: frozenset[str] = frozenset()  # girdide geçen tam tarih/saat damgaları ve saat:dakika değerleri (+ yaygın yazım biçimleri)
    ref_texts: dict = field(default_factory=dict)  # M3.7: kaynak takma adı -> `fold`lanmış başlık+yayıncı iddiası+sistem notu (alıntı doğrulaması)
    concept_text: str = ""  # M3.7: kavram dayanağı için kaynak/olay metni (başlıklar, notlar, olay başlığı, şirket/sektör/ülke)
    names: tuple = ()  # M3.8: olayın şirket adları; kavram denetiminden önce ifadeden ÇIKARILIR ('Örnek Bulut Ltd.' 'bulut' kavramı sayılmaz)

    @staticmethod
    def build(texts: list[str]) -> "Corpus":
        nums, words, stamps = set(), set(), set()
        for t in texts:
            if not t:
                continue
            for m in STAMP_RE.finditer(t):
                stamps |= _stamp_variants(m.group())
            for m in CLOCK_RE.finditer(t):  # damganın içindeki "T20:05:00" dahil (rakamla bitişik olmayan saat:dakika)
                stamps.add(m.group())
                stamps.add(m.group()[:5])  # "20:05:00" → "20:05"
            for m in NUM_RE.finditer(TIME_RE.sub(" ", t)):
                nums.add(re.sub(r"\D", "", m.group()))
            for w in TOKEN_RE.findall(t):
                words.add(_fold_tr(w))
        return Corpus(frozenset(nums), frozenset(words), frozenset(stamps))


def _significant_numbers(text: str) -> list[str]:
    """Anlamlı sayılar: >10, ondalıklı, yüzde/para/büyüklük birimli ("5 milyar", "%7", "$3"). Birimsiz küçük sayılar ("2 kaynak") serbest."""
    text = REF_RE.sub(" ", text)
    out = []
    for m in NUM_RE.finditer(text):
        tok, digits = m.group(), re.sub(r"\D", "", m.group())
        before1 = text[max(0, m.start() - 1):m.start()]
        before = text[max(0, m.start() - 10):m.start()]
        after = text[m.end():m.end() + 14]
        if (int(digits or 0) > 10 or "." in tok or "," in tok or (before1 and before1 in CURRENCY)
                or UNIT_BEFORE.search(before) or UNIT_AFTER.match(after)):
            out.append(digits)
    return out


def ungrounded_numbers(text: str, corpus: Corpus) -> list[str]:
    # Girdideki tam damgaları (uzun olandan başlayarak) metinden çıkar: yinelenmeleri uydurma sayı sayılmaz
    for s in sorted(corpus.stamps, key=len, reverse=True):
        text = text.replace(s, " ")
    return [d for d in dict.fromkeys(_significant_numbers(text)) if d not in corpus.numbers]


def _proper_tokens(text: str) -> list[str]:
    """Cümle/bölüm başında olmayan, büyük harfle başlayan sözcükler. '«»' içindeki alıntı da taranır."""
    text = REF_RE.sub(" ", text)
    out = []
    for seg in re.split(r"(?<=[.!?:;])\s+|[«»()\[\]\"“”]", text):
        words = seg.split()
        for i, w in enumerate(words):
            if i == 0:
                continue  # bölüm başı: büyük harf cümle başı olabilir
            core = re.split(r"['’]", w.strip(".,;:!?-–—"))[0]
            m = TOKEN_RE.fullmatch(core) if core else None
            camel = len(core) >= 4 and core[0].islower() and any(ch.isupper() for ch in core[1:])  # iPhone, eBay
            if m and (core[0].isupper() or camel) and len(core) >= 3:
                out.append(core)
    return out


# Çekincesiz kesin yargı: gelecek/niyet/sonuç kipi (-acaktır, -ecektir, -maktadır, -mektedir) olup aynı cümlede çekince sözcüğü YOKSA.
# Sezgiseldir: "Apple ... amaçlamaktadır." (niyet iddiası) yakalanır; "... etkileyebilir." geçer. Türkçeye özgüdür.
DEFINITIVE_RE = re.compile(r"\w*(?:acaktır|ecektir|maktadır|mektedir|acak|ecek)\b", re.I)
# M10.0: DEFINITIVE_RE/HEDGE_RE yalnızca yorum katmanına uygulanır; `prediction` bölümü bilerek kesin yön yazar (service._ground_prediction).
HEDGE_RE = re.compile(r"olabil|olası|olasılık|muhtemel|mümkün|görünebil|belki|ihtimal|bilir\b|bilecek|gibi görün|varsayım", re.I)  # "potansiyel"/"tahmin" isim olarak da geçer: çekince sayılmaz


def unhedged_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if DEFINITIVE_RE.search(s) and not HEDGE_RE.search(s)]


# Türkçe ülke/bölge adı -> kaynaktaki İngilizce karşılığı (ör. 'Fransa' <- 'France'). Ülke adı çevirisi uydurma sayılmaz.
# ŞİRKET/kişi/ürün adı çevirileri (ör. 'Alfabe' <- 'Alphabet') kasıtlı olarak YOK: bu adlar olduğu gibi yazılmalıdır.
EXONYMS = {
    "fransa": ("france", "french"), "almanya": ("germany", "german"), "çin": ("china", "chinese"), "japonya": ("japan", "japanese"),
    "rusya": ("russia", "russian"), "hindistan": ("india", "indian"), "brezilya": ("brazil",), "meksika": ("mexico",),
    "kanada": ("canada", "canadian"), "avustralya": ("australia",), "ingiltere": ("england", "britain", "uk"), "birleşik": ("united",),
    "krallık": ("kingdom", "uk"), "suudi": ("saudi",), "arabistan": ("arabia",), "güney": ("south",), "kore": ("korea", "korean"),
    "tayvan": ("taiwan",), "hollanda": ("netherlands", "dutch"), "isviçre": ("switzerland", "swiss"), "italya": ("italy", "italian"),
    "ispanya": ("spain", "spanish"), "avrupa": ("europe", "european"), "birliği": ("union",), "ukrayna": ("ukraine",),
    "israil": ("israel",), "iran": ("iran",), "irak": ("iraq",), "türkiye": ("turkey", "türkiye"), "singapur": ("singapore",),
    "polonya": ("poland",), "isveç": ("sweden",), "norveç": ("norway",), "avusturya": ("austria",), "belçika": ("belgium",),
    "yunanistan": ("greece",), "mısır": ("egypt",), "endonezya": ("indonesia",), "tayland": ("thailand",), "malezya": ("malaysia",),
    "katar": ("qatar",), "kuveyt": ("kuwait",),
    # M10.2: kurum adlarının yerleşik Türkçe karşılıkları (yalnız İngilizcesi girdide varsa geçer)
    "senato": ("senate",), "kongre": ("congress", "congressional"),  # M10.21: "ABD Kongresi" <- "US Congress" (#151)
    "güneydoğu": ("southeast",), "asya": ("asia", "asian"), "abd": ("u.s.", "us", "united", "america", "american"),
}


def _exonym_sources(c: str) -> tuple[str, ...]:
    """Tam eşleşme yoksa Türkçe eki tolere et: 'çinli', 'kongresi', 'senato'nun' → en uzun önek anahtarı (≥3 harf)."""
    if c in EXONYMS:
        return EXONYMS[c]
    keys = [k for k in EXONYMS if len(k) >= 3 and c.startswith(k)]
    return EXONYMS[max(keys, key=len)] if keys else ()


# M10.53: aynı kurumun kaynakta görülen kısa adı ↔ tam adı (kanıt: #1021 "Fed raises interest rates" → model "Federal Reserve").
# Yalnız gerçek veride görülen çiftler eklenir; tahminle genişletilmez.
ALIASES = {"fed": "federal reserve"}


def ungrounded_terms(text: str, corpus: Corpus) -> list[str]:
    found = []
    for short, full in ALIASES.items():
        if short in corpus.words:  # kaynak kısa adı kullanıyor: metindeki tam ad yerinde sayılır
            text = re.sub(rf"\b{full}\b", short, text, flags=re.I)
    for tok in _proper_tokens(text):
        c = _fold_tr(tok)
        if c in COMMON or c in corpus.words:
            continue
        if c in ALIASES and set(ALIASES[c].split()) <= corpus.words:  # kaynak tam adı, metin kısa adı kullanıyor
            continue
        if any(en in corpus.words for en in _exonym_sources(c)):
            continue
        # Türkçe ek/çoğul toleransı: girdideki bir sözcükle (>=4 harf) öneki paylaşıyorsa yerinde say
        if len(c) >= 4 and any(len(w) >= 4 and (c.startswith(w) or w.startswith(c)) for w in corpus.words):
            continue
        found.append(tok)
    return list(dict.fromkeys(found))
