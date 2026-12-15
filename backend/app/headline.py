"""M10.43: olay başlığını en güçlü kaynağın başlığından seçer (saf; DB'ye dokunmaz).

Öncelik (küçük olan kazanır):
  1. Kaynak seviyesi: 0 = birincil/resmî ya da şirketin kendi açıklaması (`PRIMARY_TYPES`, `company_pr`,
     `press_release_wire`), 0.5 = toplayıcıdaki aynen bülten kopyası (M10.44, aşağıda), 1 = bağımsız haber kuruluşu (`news`, `wire`), 2 = haber toplayıcı ve diğerleri.
  2. Aynı seviyede, `classify.py`'deki yorum (COMMENTARY) / derleme (ROUNDUP) kalıplarına uyan başlık geri plana düşer.
  3. En eski yayın zamanı, sonra en küçük kaynak kimliği (kararlı sonuç).
Mevcut başlık yalnız 1–2'de KESİN olarak daha güçlü bir kaynak varsa değişir. Gerekçe (M10.43 kuru çalıştırması): yalnız
"daha erken" diye aynı seviyedeki toplayıcı başlıkları arasında geçiş yapmak 24 olaydan ~20'sinde yatay/kötü değişim üretti
("Update: Market Chatter: …", "GLOBAL MARKETS-…").
Başlık metni değiştirilmez: seçilen değer bir kaynağın başlığıdır, aynen. Çelişen (`contradicts`) kaynaklar ve boş
başlıklar aday olmaz.
"""
import re
from datetime import datetime

from .ingestion.classify import COMMENTARY, ROUNDUP, _matches, straighten_quotes
from .verification import COMPANY_STATEMENT, PRESS_WIRE, PRIMARY_TYPES

OFFICIAL_TYPES = PRIMARY_TYPES | {COMPANY_STATEMENT, PRESS_WIRE}
NEWS_TYPES = {"news", "wire"}

# M10.44: toplayıcının şirket bültenini aynen yeniden yayını. İKİ sinyal birlikte gerekir:
#  1. yayıncı, bültenleri "<Yasal ad>: <bülten başlığı>" biçiminde yeniden yayımlayan bir site (gerçek veride görülen:
#     FinanzNachrichten, #879 Nokia). Liste yalnız gerçek veriyle genişletilir.
#  2. başlık önekinin SONU bir yasal şirket biçimi ("Nokia Oyj: "). Gerçek verideki yanlış pozitifler bu yüzden elenir:
#     "Gorilla Technology Group: …" (Economic Times/Bloomberg haberi; "Group" yasal biçim değil, yayıncı listede değil),
#     "Alphabet Inc. (GOOG) Dips …: …" (önek yasal biçimle bitmiyor).
# Yalnız başlık seviyesini etkiler; source_type/doğrulama/puan/gruplama değişmez (kopya, birincil doğrulama sayılmaz).
RELEASE_REPUBLISHERS = {"FinanzNachrichten"}
_RELEASE_PREFIX = re.compile(r"^[^:]{1,80}?,?\s(?:Oyj|Inc|Corp|Corporation|AG|SE|plc|PLC|Ltd|Limited|N\.V|S\.A|ASA|AB|SpA)\.?:\s")
REPUBLISHED_RELEASE_TIER = 0.5  # şirketin kendi sözü ama üçüncü taraf kopyası: doğrudan şirket kaynağı > bu > bağımsız haber


def is_republished_release(source_type: str | None, publisher: str | None, title: str | None) -> bool:
    return source_type == "news_aggregated" and publisher in RELEASE_REPUBLISHERS and bool(_RELEASE_PREFIX.match(title or ""))


def tier(source_type: str | None, publisher: str | None = None, title: str | None = None) -> float:
    if source_type in OFFICIAL_TYPES:
        return 0
    if is_republished_release(source_type, publisher, title):
        return REPUBLISHED_RELEASE_TIER
    return 1 if source_type in NEWS_TYPES else 2


def is_commentary(title: str) -> bool:
    t = straighten_quotes(title)
    return any(_matches(r, t) for r in ROUNDUP + COMMENTARY)


def _strength(s) -> tuple[float, bool]:
    return tier(s.source_type, getattr(s, "publisher", None), s.title), is_commentary(s.title)


def best_source(sources, current_title: str | None = None):
    """En güçlü başlığa sahip kaynak; aday yoksa None. Mevcut başlık bir kaynağın başlığıysa ve seçilen kaynak ondan
    seviye/yorum bakımından KESİN olarak güçlü değilse mevcut başlığın kaynağı döner (yatay değişim yok)."""
    cands = [s for s in sources if (s.title or "").strip() and not getattr(s, "contradicts", False)]
    best = min(cands, default=None, key=lambda s: (*_strength(s), s.published_at or datetime.max, getattr(s, "id", None) or 0))
    cur = next((s for s in cands if s.title == current_title), None)
    return cur if cur is not None and best is not None and _strength(best) >= _strength(cur) else best


def retitle(event) -> bool:
    """Olay başlığını en güçlü kaynağın başlığına çeker. Özet başlığın birebir tekrarıysa onu da günceller (gerçek
    özete dokunmaz). Değişiklik olduysa True. Puan/doğrulama/tür/gruplama alanlarına dokunmaz."""
    best = best_source(event.sources, event.title)
    if best is None or best.title == event.title:
        return False
    if (event.summary or "").strip() == (event.title or "").strip():
        event.summary = best.title
    event.title = best.title
    return True
