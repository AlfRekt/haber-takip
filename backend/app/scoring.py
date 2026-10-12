"""Açıklanabilir önem puanı: ağırlıklı faktör toplamı (0-100).

Girdiler 0..1 aralığındadır; her faktörün katkısı ayrı döndürülür.
Prototipte girdiler demo verisinde elle verilir; canlı sürümde ayrı bir
çıkarım katmanı bunları üretecek.
"""

WEIGHTS = {
    "financial_magnitude": (0.30, "Finansal büyüklük"),
    "entity_importance": (0.25, "Etkilenen şirketlerin önemi"),
    "regulatory_impact": (0.20, "Düzenleyici etki"),
    "market_spread": (0.15, "Olası piyasa yayılımı"),
    "novelty": (0.10, "Olayın yeniliği"),
}


def score(inputs: dict) -> tuple[float, list[dict]]:
    factors = []
    total = 0.0
    for key, (weight, label) in WEIGHTS.items():
        value = min(max(float(inputs.get(key, 0.0)), 0.0), 1.0)
        points = round(weight * value * 100, 1)
        total += points
        factors.append({"key": key, "label": label, "weight": weight, "value": value, "points": points})
    return round(total, 1), factors
