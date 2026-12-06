"""M10.24: resmî düzenleyici duyurularının (SEC, Fed) TÜRÜ — başlıktan, açıklanabilir kurallarla.

Neden: M3.2'den beri düzenleyici duyurularının önem girdileri yalnız KONUYA bakıyordu (`legal_regulatory` → düzenleyici etki 0.5,
yayılım 0.3). Gerçek veride (2026-12-05) "yaptırımın SONA ERDİRİLMESİ" yeni bir yaptırımla, bir bankanın ESKİ ÇALIŞANINA verilen
yaptırım American Express'e verilenle, FOMC KARARI iskonto oranı toplantı TUTANAĞIYLA aynı puandaydı.

Tür yalnız üç girdiyi ayarlar: düzenleyici etki, piyasa yayılımı, yenilik. Finansal büyüklük (başlıktaki tutar) ve varlık önemi
(izleme listesi) DEĞİŞMEZ. Kurallar sırayla denenir; ilk eşleşen kazanır (ör. "termination of enforcement action" yaptırım
kuralından ÖNCE). Eşleşme yoksa girdiler değişmez. Değerler sezgiseldir ve kalibre edilmemiştir; amaç sıralamayı düzeltmek.
"""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RegulatorKind:
    key: str
    label: str  # kullanıcıya gösterilir (classification_note)
    regulatory_impact: float
    market_spread: float
    novelty: float


_RULES: list[tuple[re.Pattern, RegulatorKind]] = [
    (re.compile(r"\btermination of (?:an? |the )?enforcement action", re.I),
     RegulatorKind("enforcement_terminated", "Yaptırımın sona erdirilmesi", 0.15, 0.1, 0.3)),
    # "former employee …" veya "Former <Şirket> Co-CIO/CEO/…" (M10.24b, #13). "X and (Its) Former CEO" şirketi de kapsar → yaptırım kuralına kalır.
    (re.compile(r"\bformer (?:employee|officer|director|executive|institution-affiliated)|"
                r"(?<!\band )(?<!\band its )\bformer\b[^,;:]{0,40}?\b(?:co-)?(?:ceo|cfo|cio|coo|cto|chief \w+ officer|president|chairman|"
                r"portfolio manager|trader|broker|banker|adviser|advisor|managing director|partner)\b", re.I),
     RegulatorKind("enforcement_individual", "Bir kişiye yönelik yaptırım", 0.2, 0.1, 0.4)),
    (re.compile(r"^\s*minutes of\b", re.I),
     RegulatorKind("minutes", "Toplantı tutanağı (karar daha önce açıklandı)", 0.2, 0.4, 0.3)),
    (re.compile(r"\bFOMC statement\b|\beconomic projections\b|\b(?:raises|lowers|cuts|maintains|holds)\b[^.]*\b(?:rate|target range)\b", re.I),
     RegulatorKind("monetary_decision", "Para politikası kararı / projeksiyonu", 0.4, 0.9, 0.9)),
    # Bilinçlendirme/etkinlik duyurusu "fraud" gibi yaptırım sözcükleri içerebilir ("… to Raise Fraud Awareness"): yaptırımdan ÖNCE
    (re.compile(r"\bawareness\b|\boutreach\b|\bcoordinates with\b|\binvestor (?:week|education)\b|\bto host\b|\bvirtual meeting\b", re.I),
     RegulatorKind("guidance_or_event", "Rehber / bilgilendirme / etkinlik", 0.15, 0.1, 0.4)),
    (re.compile(r"\bcharges?\b|\bcharged\b|\benforcement actions?\b|\bsettles?\b|\bfraud\b|\bpenalt|\bfined?\b|cease[- ]and[- ]desist|"
                r"\bsteal|\bponzi\b|\bscheme\b|\bviolations?\b|\bfinal judgment\b", re.I),
     RegulatorKind("enforcement", "Kurum veya şirkete yönelik yaptırım / suçlama", 0.7, 0.3, 0.6)),
    (re.compile(r"\bpropos(?:es|ed|al)\b|\badopts?\b|\bfinal rules?\b|\brule amendments?\b|\breforms?\b|\brestructure\b", re.I),
     RegulatorKind("rulemaking", "Kural önerisi / kabulü", 0.6, 0.4, 0.6)),
    (re.compile(r"\bguidance\b|\bcoordinates\b|\bawareness\b|\bstatement on\b|\bremarks\b|\bspeech\b|\btestimony\b|\bseminar\b|"
                r"\bconference\b|\broundtable\b|\bwebinar\b|\bagenda\b|\bappoint", re.I),
     RegulatorKind("guidance_or_event", "Rehber / bilgilendirme / etkinlik", 0.15, 0.1, 0.4)),
]


def regulator_kind(title: str) -> RegulatorKind | None:
    for rx, kind in _RULES:
        if rx.search(title or ""):
            return kind
    return None


def apply_kind(inputs: dict, kind: RegulatorKind | None) -> dict:
    """Türe göre düzenleyici etki / yayılım / yenilik; diğer girdiler (finansal büyüklük, varlık önemi) aynen kalır."""
    if kind is None or not inputs:
        return dict(inputs)
    return {**inputs, "regulatory_impact": kind.regulatory_impact, "market_spread": kind.market_spread, "novelty": kind.novelty}


def note_for(kind: RegulatorKind | None) -> str:
    return f"Duyuru türü: {kind.label} (önem girdileri türe göre ayarlandı)." if kind else ""
