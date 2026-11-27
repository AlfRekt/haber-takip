"""Kaynaklardan doğrulama durumu ve gerekçesi üretir.

İKİ AYRI KAVRAM:
  1) BELGE doğrulaması: resmî bir belgenin/verinin kaynağında gerçekten bulunması
     (ör. SEC'te 8-K var). Belgedeki beyanlar yine de şirketin/kurumun kendi açıklamasıdır.
  2) İDDİA doğrulaması: bir haberin öne sürdüğü ayrıntıların doğru olması.
Belge varlığı, haber iddialarını DOĞRULAMAZ.

Kural eşleşmesiyle (şirket/tür/tarih) sonradan eklenen kaynaklar (`attached_by_rule`) karışık bir olayda "resmî
belge" etiketini yükseltmez: durum yalnızca haber kaynaklarına göre hesaplanır.

BAĞIMSIZLIK (M3.2): bilinmiyorsa kaynaklar bağımsız KABUL EDİLMEZ.
  * `company_pr` (şirketin kendi açıklaması) bağımsızlık SAYILMAZ: haber, açıklamaya dayanıyor olabilir.
  * `news_aggregated` (haber toplayıcı üzerinden gelen kayıtlar; özgün yayıncı/ajans kopyası olup olmadığı bilinmiyor)
    TOPLAMDA yalnızca BİR bağımsız kaynak sayılır, kaç yayıncıdan gelirse gelsin.
  * Aynı ajans haberini (wire_origin aynı) kopyalayan siteler tek kaynaktır.
  * `press_release_wire` (PR Newswire, Business Wire vb. ücretli bülten dağıtıcıları): içerik şirketin kendi bültenidir,
    editoryal teyit DEĞİLDİR → `company_pr` gibi bağımsızlık SAYILMAZ. Toplayıcı üzerinden geldiği için şirketin kendi
    kanalı da doğrulanmadı → birincil kaynak muamelesi de görmez.
"""
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlsplit

# NOT: "company_pr" burada YOK: şirketin kendi iddiasıdır, resmî kurum belgesi değildir ve bağımsız teyit sağlamaz.
PRIMARY_TYPES = {"primary_filing", "regulator", "official_data"}
COMPANY_STATEMENT = "company_pr"
AGGREGATED = "news_aggregated"
PRESS_WIRE = "press_release_wire"
NOT_INDEPENDENT = {COMPANY_STATEMENT, PRESS_WIRE}  # şirket açıklaması (doğrudan veya dağıtıcı üzerinden)
PRESS_WIRE_HOSTS = ("prnewswire.com", "businesswire.com", "globenewswire.com", "accesswire.com", "newsfilecorp.com")
# Yayıncı sitesinde yeniden yayımlanan bülten (gözlenen: themanilatimes.net/…/tmt-newswire/pr-newswire/…): tam yol segmenti
PRESS_WIRE_PATH_SEGMENTS = {"pr-newswire", "prnewswire", "business-wire", "businesswire", "globenewswire", "accesswire", "newsfile"}


def aggregated_source_type(url: str) -> str:
    """Toplayıcı kaydının türü: bülten dağıtıcısı URL'si → `press_release_wire`, aksi halde `news_aggregated`."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if any(host == h or host.endswith("." + h) for h in PRESS_WIRE_HOSTS):
        return PRESS_WIRE
    return PRESS_WIRE if PRESS_WIRE_PATH_SEGMENTS & set(parts.path.lower().split("/")) else AGGREGATED


class SourceLike(Protocol):
    publisher: str
    source_type: str
    wire_origin: str | None
    contradicts: bool


@dataclass
class Verification:
    status: str
    reason: str
    independent_sources: int
    scope: str = "claim"  # "document": kayıt resmî belgenin kendisi | "claim": haber iddiaları
    has_primary_document: bool = False


def independent_origin(s: SourceLike) -> str:
    if s.source_type == AGGREGATED:
        return "aggregator"  # toplayıcıdan gelen tüm kayıtlar tek köken: bağımsızlık bilinmiyor
    return (s.wire_origin or s.publisher).strip().lower()


def _by_rule(s) -> bool:
    return bool(getattr(s, "attached_by_rule", False))


def verify(sources: list[SourceLike]) -> Verification:
    if not sources:
        return Verification("unverified", "Olaya bağlı hiçbir kaynak yok.", 0)

    primary = [s for s in sources if s.source_type in PRIMARY_TYPES]
    has_primary = bool(primary)
    origins = {independent_origin(s) for s in sources if not s.contradicts and s.source_type not in NOT_INDEPENDENT}
    n = len(origins)

    if any(s.contradicts for s in sources):
        return Verification(
            "disputed",
            "Kaynaklardan en az biri olayın ana anlatımıyla çelişiyor; çelişki çözülene kadar tartışmalı kabul edilir.",
            n, "claim", has_primary,
        )

    news = [s for s in sources if s.source_type not in PRIMARY_TYPES]
    mixed_by_rule = has_primary and bool(news) and any(_by_rule(s) for s in sources)

    if has_primary and not mixed_by_rule:
        return Verification(
            "confirmed_by_primary_source",
            "Resmî belge/veri kaynağında bulundu. Bu, belgenin VARLIĞINI gösterir; belgedeki beyanlar "
            "şirketin veya kurumun kendi açıklamasıdır ve bağımsız olarak doğrulanmamıştır.",
            n, "document", True,
        )

    # Karışık (belge + kural eşleşmeli haber) ya da yalnızca haber/şirket açıklaması: haber kaynaklarından türet.
    claim_sources = news if mixed_by_rule else sources
    company = [s for s in claim_sources if s.source_type in NOT_INDEPENDENT]
    independent = [s for s in claim_sources if s.source_type not in NOT_INDEPENDENT]
    c_origins = {independent_origin(s) for s in independent}
    cn = len(c_origins)
    note = ""
    if mixed_by_rule:
        note += (" Olayla ilişkilendirilmiş bir resmî belge var, ancak şirket/tür/tarih eşleşmesi haber "
                 "iddialarının ayrıntılarını doğrulamaz; durum yalnızca haber kaynaklarına göre belirlendi.")
    if company and independent:
        note += " Şirketin kendi açıklaması bağımsız teyit SAYILMADI (haber ona dayanıyor olabilir; bağımsızlık bilinmiyor)."
    if any(s.source_type == PRESS_WIRE for s in company):
        note += " Basın bülteni dağıtıcısı (PR Newswire vb.) kaydı şirketin kendi bültenidir; editoryal teyit sayılmadı."
    if any(s.source_type == AGGREGATED for s in independent):
        note += " Haber toplayıcı üzerinden gelen kayıtların bağımsızlığı bilinmiyor: toplamda tek kaynak sayıldı."

    if cn >= 2:
        return Verification(
            "corroborated",
            f"{cn} bağımsız orijinal kaynak aynı olayı bildiriyor (ajans kopyaları ve toplayıcı kayıtları tek sayıldı)." + note,
            cn, "claim", has_primary,
        )
    if not independent and company:
        return Verification(
            "single_source",
            "Şirketin KENDİ açıklaması (şirket kanalı veya bülten dağıtıcısı); bağımsız editoryal teyit yok. Şirketin iddiasını doğrulamaz." + note,
            0, "claim", has_primary,
        )
    if len(independent) > 1:
        return Verification(
            "single_source",
            "Birden fazla yayın var ancak bağımsız oldukları doğrulanmadı (aynı ajans/toplayıcı kaynağı olabilir); "
            "bağımsız teyit sayılmaz." + note,
            cn, "claim", has_primary,
        )
    return Verification("single_source", "Yalnızca tek bir bağımsız kaynak var." + note, cn, "claim", has_primary)
