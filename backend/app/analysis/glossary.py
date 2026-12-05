"""Finansal terim sözlüğü ve dil denetimi (M3.7 / P3).

Amaç: modelin finans terimlerini gelişigüzel çevirmesini önlemek. Sözlük (1) isteme eklenir; (2) bilinen YANLIŞ çevirileri içeren
ifadeler çıkarılır; (3) Türkçe yerine İngilizce yazılmış ifadeler çıkarılır. Sözlük kapsamlı değildir: yalnızca gözlenen/yaygın
terimleri içerir; sözlükte olmayan terimlerde modele "çevirme, özgün terimi koru" denir.
"""
import re

# (İngilizce terim, tercih edilen Türkçe karşılık veya özgün terimin korunması)
GLOSSARY: list[tuple[str, str]] = [
    ("cross trading", "çapraz işlem"),
    ("securities", "menkul kıymetler"),
    ("securities laws", "menkul kıymet mevzuatı"),
    ("enforcement action", "yaptırım / icra işlemi"),
    ("money laundering", "kara para aklama"),
    ("suspicious activity", "şüpheli faaliyet"),
    ("minutes (of a meeting)", "tutanak"),
    ("statement", "bildiri"),
    ("custody (of assets)", "saklama (custody)"),
    ("registered fund", "kayıtlı fon"),
    ("investment adviser", "yatırım danışmanı"),
    ("press release", "basın bülteni"),
    ("final judgment", "nihai karar (final judgment)"),
    ("cherry picking", "cherry picking (özgün terim korunur)"),
    ("acquire / acquisition", "satın almak / satın alma"),
    ("lawsuit", "dava"),
    ("export controls", "ihracat kısıtlamaları"),
    ("rate hike / cut", "faiz artışı / indirimi"),
    ("earnings / financial results", "finansal sonuçlar"),
    ("filing (SEC)", "bildirim (SEC filing)"),
    ("form 8-K", "8-K formu (özgün ad korunur)"),
    ("regulator", "düzenleyici kurum"),
    ("supply chain", "tedarik zinciri"),
    ("layoffs", "işten çıkarmalar"),
]

# Bilinen YANLIŞ / uygunsuz Türkçe karşılıklar (M3.6 gözlemi + yaygın hatalar). Eşleşen ifade çıkarılır.
BAD_TERMS: list[tuple[str, str]] = [
    (r"(?:abilir|ebilir|abilecek|ebilecek|abilirler|ebilirler)\s+(?:olabilir|olabilecek|olas[ıi]\b)", "çekince yığma ('…abilir olabilir/olası') bozuk Türkçe"),
    (r"\bolas[ıi]\s+(?:olabilir|olabilecek)", "çekince yığma ('olası olabilir') bozuk Türkçe"),
    (r"olabilir\s+olabilir|olas[ıi]\s+olas[ıi]", "tekrarlanan çekince bozuk Türkçe"),
    (r"sorumlulukl[uü]", "'sorumluluklu' sözcüğü yok"),
    # --- M3.8: dil bilgisi ve çeviri kalıpları (gözlenen hatalar; her biri guard_cases üzerinde TP/FP olarak ölçülür) ---
    (r"muhtemelen\s+(?:olabilir|olabilecek|olas[ıi]\b)", "çekince yığma ('muhtemelen olabilir') bozuk Türkçe"),
    (r"olas[ıi]\s+etki\s+ed", "'olası etki edebilir' çekince yığma/bozuk Türkçe"),
    (r"\bbir durum olabilir", "'… bir durum olabilir' anlamsız dolgu/çekince yığma"),
    (r"\w*(?:len|lan|ıl|il|ul|ül|ın|in|un|ün|ş|laş|leş)(?:ir|ır|ur|ür)\s+olabilir", "geniş zaman + 'olabilir' ('etkilenir olabilir') bozuk Türkçe"),
    (r"\w*(?:nd[ıiuü]|ld[ıiuü]|şt[ıiuü]|ft[ıiuü]|kt[ıiuü]|yd[ıiuü])\s+olabilir", "geçmiş zaman + 'olabilir' ('açıklandı olabilir') bozuk Türkçe"),
    (r"(?:mak|mek)\s+olas[ıi]d[ıi]r", "'… artırmak olasıdır' bozuk Türkçe (doğrusu: '… artırması olasıdır')"),
    (r"olas[ıi]\s*[.!?]?\s*$", "cümle 'olası' ile bitiyor (yüklemsiz) bozuk Türkçe"),
    (r"(?:s[ıi]na|sine)\s+etkile", "'etkilemek' belirtme hâli ister ('…masına etkileyebilir' bozuk Türkçe)"),
    (r"çapraz\s+(?:ticaret|alışveriş|alım|takas)|haç\s+ticaret", "cross trading ≠ 'çapraz ticaret' (doğrusu: çapraz işlem; emin değilseniz 'cross trading' yazın)"),
    (r"k[ıi]raz\s+(?:topla|seç)", "cherry picking çevrilmez (özgün terim korunur)"),
    (r"\bkörük", "fraud ≠ 'körük' (doğrusu: dolandırıcılık)"),
    (r"kors\s*k[âa]r", "cross trading ≠ 'kors kâr' (doğrusu: çapraz işlem)"),
    (r"sek[üu]riteler|sek[üu]rite\b", "securities ≠ 'seküriteler' (doğrusu: menkul kıymetler)"),
    (r"k[ıi]ymetli evrak", "securities ≠ 'kıymetli evrak' (doğrusu: menkul kıymetler)"),
    (r"para soyul", "money laundering ≠ 'para soyulması' (doğrusu: kara para aklama)"),
    (r"para y[ıi]kama", "money laundering: 'para yıkama' yerine 'kara para aklama'"),
    # --- M10.2: canlı tahmin denemesinde gözlenen (#327) ---
    (r"\bolas[ıi]\s+olarak\b", "'olası olarak' bozuk Türkçe (doğrusu: 'olasılıkla' ya da çekincesiz)"),
    (r"kompansasyon|kompensasyon", "'kompensasyon' yerine Türkçe 'telafi'"),
    # --- M10.22/M10.23: ollama-13 ölçümünde gözlenen (#225) cümle ORTASINDA çift çekince: "… olabilir bu durumdan … azalabilir".
    # Virgül/noktalı virgül veya bağlaç ('ve', 'veya', 'ya da', 'ama', 'ancak', 'fakat') ile ayrılan iki yan cümle geçerlidir.
    (r"\bolabilir\s+(?!(?:ve|veya|ya|ama|ancak|fakat|yahut)\b)[^.!?;,]*?\w(?:abil|ebil)(?:ir|ecek)\b",
     "cümle ortasında çift çekince ('… olabilir … -abilir') bozuk Türkçe"),
]

# Türkçe metinde sızan İngilizce işlev sözcükleri (iki veya daha fazlası = İngilizce cümle)
ENGLISH_STOP = {"the", "and", "of", "for", "with", "that", "this", "from", "which", "will", "could", "would", "may", "might",
                "is", "are", "was", "were", "has", "have", "been", "their", "its", "by", "on", "an", "as", "not", "but"}
_WORD = re.compile(r"[A-Za-z']+")


# Sözlük terimi -> kaynak metninde aranacak İngilizce kalıp (yalnızca KAYNAKTA geçen terimler isteme eklenir; sızıntıyı önler)
GLOSSARY_SOURCE_PATTERNS = {
    "cross trading": r"cross.?trad", "securities": r"securit", "securities laws": r"securities law",
    "enforcement action": r"enforcement", "money laundering": r"money.?launder", "suspicious activity": r"suspicious",
    "minutes (of a meeting)": r"\bminutes\b", "statement": r"\bstatement\b", "custody (of assets)": r"\bcustod",
    "registered fund": r"registered fund", "investment adviser": r"investment advis", "press release": r"press release",
    "final judgment": r"final judgment", "cherry picking": r"cherry.?pick", "acquire / acquisition": r"\bacqui",
    "lawsuit": r"lawsuit|\bsues?\b", "export controls": r"export (control|restrict)", "rate hike / cut": r"rate (hike|cut)",
    "earnings / financial results": r"earnings|financial results", "filing (SEC)": r"\bfiling\b", "form 8-K": r"8-k",
    "regulator": r"regulator", "supply chain": r"supply chain", "layoffs": r"layoff|lays? off|job cuts",
}


def glossary_for_prompt() -> str:
    """(eski) tüm sözlük — yalnızca belgeleme/test için; istem artık `glossary_for_text` kullanır."""
    return "\n".join(f"- {en} → {tr}" for en, tr in GLOSSARY)


def glossary_for_text(source_text: str) -> str:
    """Yalnızca verilen kaynak metninde İngilizce terimi GEÇEN sözlük girdileri (boşsa boş metin)."""
    low = source_text.lower()
    return "\n".join(f"- {en} → {tr}" for en, tr in GLOSSARY if re.search(GLOSSARY_SOURCE_PATTERNS.get(en, r"(?!)"), low))


def bad_term(text: str) -> str | None:
    low = text.casefold()
    for pat, why in BAD_TERMS:
        if re.search(pat, low):
            return why
    return None


# M10.23: İngilizce iyelik eki ("Nvidia's", "chips' ban"): Türkçede ad + kesme işareti + Türkçe ek kullanılır ("Nvidia'nın").
_EN_POSSESSIVE = re.compile(r"\b[A-Za-z][A-Za-z]*(?:'s\b|s'(?=\s|$))")
_QUOTED = re.compile(r"«[^»]*»|\"[^\"]*\"|“[^”]*”")


def english_fragment(text: str, names=()) -> str | None:
    """Türkçe cümlede çevrilmemiş İngilizce parça: İngilizce ülke/bölge adı ('Southeast Asian') veya İngilizce iyelik eki.
    « » / tırnak içindeki alıntılar ve olayın kendi adları (ör. "McDonald's") hariç."""
    from .predcheck import english_place_names  # predcheck -> guards; döngüsel içe aktarma yok
    body = _QUOTED.sub(" ", text)
    for n in sorted((n for n in names if n), key=len, reverse=True):
        body = re.sub(re.escape(n), " ", body, flags=re.I)
    if places := english_place_names(body):
        return f"Türkçe metinde İngilizce ülke/bölge adı ({', '.join(places[:3])}); Türkçe karşılığı yazılmalıydı"
    if m := _EN_POSSESSIVE.search(body.replace("’", "'")):
        return f"Türkçe metinde İngilizce iyelik eki ({m.group()}); doğrusu ad + kesme işareti + Türkçe ek (ör. Nvidia'nın)"
    return None


def language_problem(text: str, names=()) -> str | None:
    """Dil denetiminin tek girişi: bilinen yanlış kalıplar, İngilizce cümle, Türkçe cümlede İngilizce parça (M10.23)."""
    return (bad_term(text) or ("metin Türkçe değil (İngilizce sızıntı)" if english_leak(text) else None)
            or english_fragment(text, names))


def english_leak(text: str) -> bool:
    """Metin ağırlıkla İngilizce mi? (≥2 İngilizce işlev sözcüğü ve Türkçe karakter/ek oranı düşük)"""
    words = [w.lower() for w in _WORD.findall(text)]
    hits = sum(1 for w in words if w in ENGLISH_STOP)
    return hits >= 2 and hits / max(len(words), 1) > 0.12
