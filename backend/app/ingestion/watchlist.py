"""İzleme listesi ve kural tabanlı (GEÇİCİ) önem girdileri.

`Company.name` tüm sağlayıcılarda aynı kanonik ad olarak kullanılır; böylece SEC bildirimi,
haber ve GDELT kaydı gruplama katmanında aynı varlığa bağlanabilir.
Önem girdileri kural tabanlı tahminlerdir (finansal büyüklük bilinmediği için düşük/orta
varsayılır); M3'te analiz katmanı ile değiştirilecektir. Bunlar kesin değerlendirme değildir.
"""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Company:
    ticker: str
    name: str
    category: str  # us_tech | china_tech | us_energy
    sector: str
    country: str
    aliases: tuple[str, ...]  # başlıkta aranacak küçük harfli adlar


WATCHLIST: dict[str, Company] = {
    c.ticker: c
    for c in [
        Company("NVDA", "NVIDIA Corp.", "us_tech", "Yarı iletken", "ABD", ("nvidia",)),
        Company("MSFT", "Microsoft Corp.", "us_tech", "Yazılım ve bulut", "ABD", ("microsoft",)),
        Company("XOM", "Exxon Mobil Corp.", "us_energy", "Petrol ve gaz", "ABD", ("exxon", "exxonmobil", "exxon mobil")),
        Company("CVX", "Chevron Corp.", "us_energy", "Petrol ve gaz", "ABD", ("chevron",)),
        Company("BABA", "Alibaba Group Holding Ltd.", "china_tech", "E-ticaret ve bulut", "Çin", ("alibaba",)),
        # M3.1: şirket IR/basın akışları. Takma adlar KASITLI olarak ayırt edici tutuldu: "apple" (meyve), "amazon" (nehir),
        # "amd" (başka kısaltma), "google" (genel marka) tek başına başlıkta şirket kanıtı sayılmaz. Şirket IR akışlarında
        # şirket, başlıktan değil AKIŞIN SAHİBİNDEN gelir.
        Company("AMD", "Advanced Micro Devices, Inc.", "us_tech", "Yarı iletken", "ABD", ("advanced micro devices",)),
        Company("GOOGL", "Alphabet Inc.", "us_tech", "İnternet ve bulut", "ABD", ("alphabet inc",)),
        Company("AMZN", "Amazon.com, Inc.", "us_tech", "E-ticaret ve bulut", "ABD", ("amazon.com",)),
        Company("AAPL", "Apple Inc.", "us_tech", "Tüketici elektroniği", "ABD", ("apple inc",)),
        # M10.37 (kurul: "Yes, add Tesla"): "tesla" ayırt edici bir marka adı; "Nikola Tesla"/"Tesla coil" gibi şirket
        # dışı anımlar dışlanır. Sağlayıcı sorgu listeleri (SEC, Finnhub, Alpaca, GNews) DEĞİŞMEDİ: yalnız başlık eşleşmesi.
        Company("TSLA", "Tesla, Inc.", "us_tech", "Elektrikli araç ve enerji depolama", "ABD", ("tesla",)),
    ]
}


def parse_tickers(csv: str) -> list[str]:
    return [t.strip().upper() for t in csv.split(",") if t.strip()]


# M10.37: takma adı içeren ama şirketi kastetmeyen sabit ifadeler eşleşmeden önce silinir.
_NON_COMPANY = re.compile(r"(?<!\w)nikola tesla(?!\w)|(?<!\w)tesla coils?(?!\w)")


def match_companies(text: str) -> list[Company]:
    """Takma adı metinde TAM KELİME olarak geçen şirketler ("exxon" evet, "exxonesque" hayır, "Nvidia's" evet).
    Yalnızca aday üretir; tek başına yeterli kanıt sayılmamalıdır (bkz. gdelt.py)."""
    low = _NON_COMPANY.sub(" ", text.casefold())
    return [c for c in WATCHLIST.values()
            if any(re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", low) for a in c.aliases)]


# olay_türü -> (finansal_büyüklük, düzenleyici_etki, piyasa_yayılımı, yenilik); varlık önemi sabit 0.7
_PROVISIONAL = {
    "earnings": (0.5, 0.1, 0.5, 0.6),
    "material_agreement": (0.5, 0.1, 0.4, 0.6),
    "m_and_a": (0.7, 0.4, 0.6, 0.7),
    "restructuring": (0.5, 0.1, 0.4, 0.7),
    "bankruptcy": (0.9, 0.5, 0.8, 0.9),
    "cyber_incident": (0.5, 0.4, 0.4, 0.8),
    "management_change": (0.2, 0.0, 0.2, 0.5),
    "impairment": (0.5, 0.1, 0.4, 0.6),
    "non_reliance": (0.7, 0.6, 0.5, 0.8),
    "auditor_change": (0.3, 0.3, 0.2, 0.5),
    "periodic_report": (0.3, 0.1, 0.3, 0.3),
    "other_8k": (0.2, 0.1, 0.2, 0.4),
    "foreign_issuer_report": (0.2, 0.1, 0.2, 0.4),
    "energy_data": (0.4, 0.0, 0.5, 0.5),
    "dividend": (0.3, 0.0, 0.3, 0.4),
    "product_or_partnership": (0.3, 0.0, 0.4, 0.6),
    "": (0.2, 0.0, 0.2, 0.5),  # sınıflandırılmamış haber
}


def provisional_inputs(event_type: str, watched: bool = True) -> dict:
    fin, reg, spread, novelty = _PROVISIONAL.get(event_type, _PROVISIONAL[""])
    return {
        "financial_magnitude": fin,
        "entity_importance": 0.7 if watched else 0.3,
        "regulatory_impact": reg,
        "market_spread": spread,
        "novelty": novelty,
    }


# ---------------------------------------------------------------------------------------------------------------
# M3.2: başlık tabanlı GEÇİCİ önem girdileri. Puan KATEGORİYE eşit DEĞİLDİR: finansal büyüklük başlıktaki TUTARDAN,
# varlık önemi şirketin izleme listesinde olup olmadığından gelir; kategori yalnızca düzenleyici etki/yayılım için
# küçük bir ön değer verir. Aynı kategorideki iki kayıt (farklı tutar/şirket) farklı puan alır.
# ---------------------------------------------------------------------------------------------------------------
_AMOUNT_RE = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)\s?(billion|bn|million|mn|b|m)?\b|\b(\d[\d,]*(?:\.\d+)?)\s?(billion|bn|million|mn)\b", re.I)
_SCALE = {"billion": 1e9, "bn": 1e9, "b": 1e9, "million": 1e6, "mn": 1e6, "m": 1e6}
# konu -> (düzenleyici_etki, piyasa_yayılımı) ön değerleri; diğer konular (0.1, 0.2)
_TOPIC_PRIORS = {"legal_regulatory": (0.5, 0.3), "us_china_tech": (0.5, 0.3),"macro_policy": (0.3, 0.8), "product_tech": (0.1, 0.3)}


def amount_usd(title: str) -> float | None:
    """Başlıktaki EN BÜYÜK dolar tutarı (yoksa None). Tutar uydurulmaz: yalnızca açıkça yazılıysa."""
    best = None
    for m in _AMOUNT_RE.finditer(title or ""):
        num, unit = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        try:
            value = float(num.replace(",", "")) * _SCALE.get((unit or "").lower(), 1.0)
        except ValueError:
            continue
        best = value if best is None else max(best, value)
    return best


_FORECAST_RE = re.compile(r"\bby 20\d\d\b|\bCAGR\b|\bforecast|\bprojected\b|\bexpected to reach\b", re.I)


def forecast_amount(title: str) -> bool:
    """M7.1: başlıktaki tutar bir TAHMİN/projeksiyon mu ("$16B by 2030", "24% CAGR")? Öyleyse finansal büyüklük sayılmaz."""
    return amount_usd(title) is not None and bool(_FORECAST_RE.search(title or ""))


def magnitude_from_amount(amount: float | None) -> float:
    if amount is None:
        return 0.2  # bilinmiyor: düşük/orta varsayım
    return 0.9 if amount >= 1e10 else 0.7 if amount >= 1e9 else 0.5 if amount >= 1e8 else 0.3


# M10.39: tür belirsizken (hiçbir içerik kuralı eşleşmedi) başlıktaki tutarın OLAYIN KENDİSİNE ait olduğu doğrulanamaz
# ("Jensen Huang's stake has lost $81 billion", "$551 billion 13F portfolio"). Bu başlıklarda tutar en çok bu değerde sayılır.
UNCLASSIFIED_MAGNITUDE_CAP = 0.5


def _magnitude_for(event_type: str, title: str) -> float:
    m = magnitude_from_amount(None if forecast_amount(title) else amount_usd(title))
    return m if event_type else min(m, UNCLASSIFIED_MAGNITUDE_CAP)


def provisional_inputs_for_title(event_type: str, watched: bool, title: str) -> dict:
    from .classify import topic_for  # döngüsel içe aktarmayı önler

    reg, spread = _TOPIC_PRIORS.get(topic_for(event_type), (0.1, 0.2))
    return {
        "financial_magnitude": _magnitude_for(event_type, title),
        "entity_importance": 0.7 if watched else 0.3,
        "regulatory_impact": reg,
        "market_spread": spread,
        "novelty": 0.5,  # kategoriye göre DEĞİŞMEZ
    }
