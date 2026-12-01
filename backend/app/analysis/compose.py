"""M3.9 — Kapalı kalıplı etki cümlesi (dar kapsam).

Modelin SERBEST yorum metni E6 (bozuk Türkçe) hatası verebilir ('faiz oranları üzerinde etkileyebilir', 'deneyimini artabilir'). Model artık
iki KONTROLLÜ alan da döndürür: `effect_target` (kimin/neyin etkilendiği) ve `effect_direction` (increase | decrease | change | unclear).
Bu modül, alanlar kodla DOĞRULANIRSA Türkçe cümleyi KOD kurar; doğrulanamazsa HİÇBİR ŞEY üretmez (çağıran, modelin mevcut metnini
mevcut korumalardan geçirmeye devam eder; eksik bilgi tahmin edilmez).

Doğrulama kuralları (hepsi gerekli):
  1. Yorum türü yalnızca `why_it_matters` veya `affected` (tek ve küçük grup; diğer yorum yolları değişmez).
  2. Hedef: kod tarafından DOĞRULANMIŞ kaynak alıntısının İÇİNDE (sözcük başından) geçmeli. Yalnızca olay üst verisinde (şirket/sektör/ülke)
     bulunan ad ile cümle KURULMAZ: üst veri alıntıdaki olgunun hedefi olduğunu göstermez ('ABD etkilenebilir' gibi bilgisiz cümle üretir).
  3. Yön: YALNIZCA `change` (yönsüz 'etkilenebilir') cümle üretir; yön iddiası taşımadığı için doğrulanacak bir yön yoktur.
     `increase`/`decrease` için cümle ÜRETİLMEZ: kod, yön fiili ile hedef arasında güvenilir bağ kuramaz ('Acme cuts costs and announces
     quarterly dividend' alıntısında 'cuts' maliyetlere aittir; hedef 'quarterly dividend' için azalış çıkarılamaz). Sözcük listesi/yakınlık
     sezgisi bu bağı GÜVENCEYE ALMAZ, bu yüzden kapatıldı. `unclear`/boş/tanınmayan yön → üretilmez.
  4. Kurulan cümle, mevcut katı denetimlerden (çıkarım fiili, neden-sonuç/niyet, gövde iddiası, süreç-etkisi, çekincesiz yargı) geçmelidir.
Sınır: doğrulanamayan her durumda MODELİN SERBEST METNİ OLDUĞU GİBİ kalır (mevcut korumalardan geçerse E6 dahil bozuk Türkçe olabilir)."""
import re

from .concepts import fold, process_concepts_in
from .strict import content_claim_problem, inference_problem, intent_cause_problem, process_effect_problem, unqualified_sentences

GROUP_KINDS = {"why_it_matters", "affected"}
# increase/decrease bilerek YOK: yön fiili–hedef bağı doğrulanamıyor. M10.0'da da AYNEN kaldı: bu modül YORUM cümlesi kurar ve
# kaynak alıntısına bir yön atfeder; kesin yön tahmini artık ayrı `prediction` bölümünde, modelin kendi gerekçesiyle verilir.
DIRECTIONS = {"change"}
MAX_TARGET = 60

TEMPLATES = {
    "change": "Kaynaktaki «{ev}» ifadesi dikkate alındığında, {target} etkilenebilir; etkinin yönü belirsiz.",
}


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip()).strip(" .,;:")


# Hedef GÖSTERİMİ için dar normalizasyon: sondaki nokta yalnızca anlamlı bir ad ekinin parçasıysa korunur ('Microsoft Corp.', 'Demo Çip A.Ş.').
# Genel metin/kanıt temizliği (`_clean`) etkilenmez: alıntı ve eşleştirme eskisi gibi uçtaki noktalama olmadan yapılır.
NAME_SUFFIX_DOT = re.compile(r"(?:^|\s)(?:corp|inc|ltd|co|llc|plc|a\.ş|a\.s|s\.a|n\.v|b\.v|l\.p)\.$", re.I)


def display_target(target: str) -> str:
    t = re.sub(r"\s+", " ", (target or "").strip()).strip(" ,;:")
    base = t.rstrip(".")
    if t.endswith(".") and NAME_SUFFIX_DOT.search(t):
        return base + "."
    return base


def target_in_quote(target: str, evidence: str) -> bool:
    """Hedef, doğrulanmış alıntının içinde (sözcük başından) geçiyor mu? Başka kaynaktan (üst veri vb.) hedef kabul edilmez."""
    t = fold(_clean(target))
    if not t or len(t) < 3 or len(t) > MAX_TARGET or re.search(r"[\d«»\"\[\]{}<>]", t):
        return False
    return bool(re.search(r"(?<!\w)" + re.escape(t), fold(evidence)))


def compose_effect(*, kind: str, target: str, direction: str, evidence: str) -> str | None:
    """Doğrulanmış alanlardan Türkçe cümle ya da None (üretme). `evidence`: kod tarafından kaynakta doğrulanmış alıntı."""
    if kind not in GROUP_KINDS or direction not in DIRECTIONS:
        return None
    if not target_in_quote(target, evidence):
        return None
    ev = _clean(evidence)
    text = TEMPLATES[direction].format(ev=ev, target=display_target(target))
    # Kurulan cümle de mevcut katı denetimlerden geçmeli (şablon + doğrulanmış parçalar güvenli kalmalı)
    if (inference_problem(text) or intent_cause_problem(text, evidence) or content_claim_problem(text, evidence)
            or process_effect_problem(text, evidence, process_concepts_in(text)) or unqualified_sentences(text)):
        return None
    return text
