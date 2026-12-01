"""M10.4: tahmin (prediction) öğesi için hafif kalite denetimi. Yalnız gerçek model çıktısına (corpus varken) uygulanır.

Neden: M10.2/M10.3 ölçümlerinde korumalardan geçen tahminlerde üç tekrar eden kusur görüldü:
  1. Yönle çelişen gerekçe: "Hukuki risk azalır, hisse baskı altında kalır." (yön: down)
  2. Türkçe metinde İngilizce ülke/bölge adı: "bazı Southeast Asian ve Brezilya ülkesindeki…"
  3. Tek mekanizma yerine liste: "Gelir, talep ve maliyet mekanizmaları etkileniyor."
Bu denetimler kelime kalıbına dayanır (anlam çıkarmaz); yalnız GEREKÇE (rationale) denetlenir — karşı argüman tanımı gereği
ters yönü anlatır. Yakalanan öğe gösterilmez; nedeni bilinmeyenlere yazılır.
"""
import re

from .guards import EXONYMS, TOKEN_RE, _fold_tr

# Gerekçenin vardığı yön. Yalnız açık "sonuç" kalıpları sayılır; 'gelir artar' gibi ifadeler rakip şirket için de yazılabileceği için
# yön işareti SAYILMAZ (yanlış pozitif riski).
UP_CUES = re.compile(r"değer\s+kazan|hisse\w*\s+(?:yüksel|art)|risk\w*\s+(?:azal|düş)", re.I)
DOWN_CUES = re.compile(r"baskı\s+altın|hisse\w*\s+(?:düş|geril|değer\s+kaybed)|risk\w*\s+(?:art|yüksel)", re.I)

# Türkçe karşılığı olan İngilizce ülke/bölge adları (EXONYMS değerleri). Türkçe ile aynı yazılan ya da İngilizce'de sık geçen
# kısa/genel sözcükler hariç tutulur.
_SAME_OR_GENERIC = {"iran", "türkiye", "us", "u.s.", "uk", "united", "america", "american", "union", "south", "kingdom", "arabia"}
ENGLISH_PLACE_WORDS = frozenset(v for vals in EXONYMS.values() for v in vals if v not in _SAME_OR_GENERIC) | {"southeast", "asian", "asia"}

MECHANISMS = {
    "gelir": re.compile(r"\bgelir", re.I), "talep": re.compile(r"\btalep", re.I), "maliyet": re.compile(r"\bmaliyet", re.I),
    "rekabet": re.compile(r"\brekabet", re.I), "hukuki risk": re.compile(r"\bhukuki\s+risk", re.I),
}


def contradiction(rationale: str, direction: str) -> str | None:
    up, down = bool(UP_CUES.search(rationale)), bool(DOWN_CUES.search(rationale))
    if direction == "down" and up:
        return "gerekçe yükseliş yönünde bir sonuç da söylüyor (ör. 'risk azalır' / 'değer kazanır'); tahmin yönü 'Düşüş' ile çelişiyor"
    if direction == "up" and down:
        return "gerekçe düşüş yönünde bir sonuç da söylüyor (ör. 'baskı altında kalır' / 'risk artar'); tahmin yönü 'Yükseliş' ile çelişiyor"
    return None


def english_place_names(rationale: str) -> list[str]:
    return list(dict.fromkeys(t for t in TOKEN_RE.findall(rationale) if _fold_tr(t) in ENGLISH_PLACE_WORDS))


_MECH = r"(?:gelir|talep|maliyet|rekabet|hukuki\s+risk)\w*"
# Kalıplaşmış sıralama: "Gelir, talep ve rekabet …" (virgül + 've'). "Rekabet artınca gelir ve talep düşer" gibi tek neden-sonuç
# zinciri liste SAYILMAZ (ölçüm: v1 kuralı 3 farklı sözcüğü saydığı için zincirleri de yakalıyordu).
ENUM_RE = re.compile(rf"\b{_MECH}\s*,\s*{_MECH}\s*(?:,\s*{_MECH}\s*)*(?:ve|ile)\s+{_MECH}", re.I)


def mechanism_list(rationale: str) -> list[str]:
    m = ENUM_RE.search(rationale)
    if not m:
        return []
    return [name for name, rx in MECHANISMS.items() if rx.search(m.group())]


def prediction_problem(rationale: str, direction: str) -> str | None:
    """None: sorun yok. Aksi hâlde kullanıcıya gösterilecek Türkçe neden."""
    if why := contradiction(rationale, direction):
        return why
    if names := english_place_names(rationale):
        return f"Türkçe gerekçede İngilizce ülke/bölge adı ({', '.join(names[:3])}); Türkçe karşılığı yazılmalıydı"
    if mechs := mechanism_list(rationale):
        return f"gerekçe tek mekanizma yerine bir liste sayıyor ({', '.join(mechs)}); hangi mekanizmanın belirleyici olduğu belli değil"
    return None
