"""Olay gruplama: bir makalenin mevcut bir olayla AYNI GERÇEK OLAY olup olmadığına karar verir.

Bu modül saf fonksiyonlardır (veritabanı yok); karar her zaman gerekçe listesiyle döner.

Kural özeti
-----------
ZORUNLU koşullar (biri bile sağlanmazsa karar `separate`):
  1. En az bir ortak şirket/varlık,
  2. Aynı olay türü (lawsuit, layoff, ...),
  3. Olay tarihleri arasında en fazla DATE_WINDOW_DAYS gün fark.

Yalnızca zorunlu koşullar sağlanınca bakılan DESTEK sinyalleri:
  - Ortak sayısal bilgi (tutar, kişi sayısı vb.)  -> güçlü destek
  - Başlık benzerliği >= TITLE_SIM_SUPPORT       -> zayıf destek (tek başına yetmez)
Çelişen sayısal bilgi (iki tarafta da var, kesişim yok) -> `separate`.

Karar:
  - zorunlu koşullar tamam + en az bir destek sinyali -> `merge`
  - zorunlu koşullar tamam ama destek yok             -> `uncertain` (otomatik birleştirilmez)
Başlık benzerliği hiçbir zaman zorunlu koşulların yerine geçmez.

Dar istisna — "aynı haber kopyası" (M7.3, kurul kararı): başlık benzerliği >= COPY_TITLE_SIM + ortak şirket + AYNI kaynak
ailesi + <= DATE_WINDOW_DAYS gün. Tür bilinmese de birleşir; başka olaylarla yalnız düşük benzerlikli (< TITLE_SIM_SUPPORT)
`uncertain` eşleşmeler engellemez. Birden fazla kopya adayı veya kopya adayıyla sayı çelişkisi → birleştirme yok.
"""
import re
from dataclasses import dataclass, field
from functools import lru_cache
from datetime import datetime
from typing import Literal
from urllib.parse import parse_qsl, urlencode, urlsplit

DATE_WINDOW_DAYS = 2
TITLE_SIM_SUPPORT = 0.5
COPY_TITLE_SIM = 0.9  # M7.3: "same news copy" exception
CROSS_FAMILY_SUGGEST_SIM = 0.4  # farklı kaynak ailelerinde yalnızca ÖNERİ üretmek için asgari başlık benzerliği
# M10.40 (kurul: "Yes, fix grouping"): "aynı haber" sinyali — iki başlığın paylaştığı NADİR sözcükler. Aynı haberin farklı
# yayınlardaki başlıkları kelime kelime benzemez (Megaspeed iddianamesi: en yüksek Jaccard 0.47), ama haberin kendine özgü
# sözcüklerini paylaşır ("megaspeed", "indictment", "divert"). Kuru denemede 1–2 ortak sözcük gürültülüydü; 3 ve üstü isabetli.
STORY_MIN_SHARED = 3
STORY_MIN_LEN = 5
STORY_MAX_DF = 0.03  # sözcük başlıkların en çok %3'ünde geçiyorsa "nadir"
STORY_MIN_CORPUS = 100  # bundan az başlıkla nadirlik ölçülemez: sinyal kapalı
# M10.45: aynı haberin GEÇ yeniden yayını (ör. 8 Ara iddianamesi 13 Ara'da SCMP→The Star). Güçlü haber sinyali varsa pencere
# dışında bu kadar güne kadar yalnızca ÖNERİ (`uncertain`) üretilir; otomatik birleştirme yine yalnız DATE_WINDOW_DAYS içinde.
LATE_STORY_WINDOW_DAYS = 7
# Birbirinin yerine geçebilen türler: aynı haber bir yayında dava, diğerinde ihracat kontrolü olarak sınıflanabiliyor.
COMPATIBLE_TYPES = ({"legal_regulatory", "export_control"},)

# Kaynak ailesi: şirketin kendi açıklaması ↔ bağımsız haber ↔ resmî kurum belgesi. Aileler arası eşleşme ASLA otomatik
# birleştirilmez (bağımsızlık bilinmiyor; başlık benzerliği tek başına yetmez): yalnızca ilişkilendirme ÖNERİSİ.
_FAMILY = {"company_pr": "company", "press_release_wire": "company", "news": "news", "news_aggregated": "news", "wire": "news",
           "regulator": "official", "primary_filing": "official", "official_data": "official"}


def source_family(source_type: str) -> str:
    return _FAMILY.get(source_type, source_type)

Decision = Literal["merge", "separate", "uncertain"]

_STOPWORDS = {
    "ve", "ile", "bir", "bu", "için", "icin", "de", "da", "the", "a", "of", "to", "in", "on",
    "demo", "hakkında", "hakkinda", "açıldı", "acildi", "bildirildi",
}
_NUMBER_RE = re.compile(r"\d[\d.,]*")
# Nadir olabilen ama haberi ayırt etmeyen İngilizce sözcükler (kuru denemede gürültü yapanlar dahil)
_STORY_STOPWORDS = frozenset("""
about above after again against ahead along already also although among amid around because before behind being below
between beyond could would should might shall their there these those under where which while within without further
faces faced says saying comes coming going gets getting makes making takes taking gives given still other others every
first second third today tonight yesterday tomorrow week weeks month months years after-hours early later latest again
stock stocks shares share market markets investor investors report reports reported reportedly update updates news
billion million trillion price prices value worth amid since until while focus plans plan new-york their there what
where when which whose while just here heres more most much many some such than that this those very really since
""".split())


@dataclass(frozen=True)
class ArticleCandidate:
    url: str
    publisher: str
    title: str
    published_at: datetime
    source_type: str = "news"
    category: str = "us_tech"
    event_type: str = ""
    companies: tuple[str, ...] = ()
    # M5.6: (ticker, basis) pairs from the adapter's structured data only; empty when the source has none
    tickers: tuple[tuple[str, str], ...] = ()
    event_date: datetime | None = None  # bilinmiyorsa published_at kullanılır
    wire_origin: str | None = None
    claim: str | None = None
    summary: str | None = None  # varsa sayısal bilgi çıkarımına dahil edilir
    is_demo: bool = False
    classification_note: str | None = None  # M3.2: sınıflandırma gerekçesi
    # M2.6: kayıt türü. event: piyasa olayı adayı; document: rutin resmî belge (10-K/10-Q…); indicator: veri noktası (EIA)
    kind: str = "event"
    # M2.5: sağlayıcı izi ve yeni olay için ek alanlar
    provider: str | None = None
    external_id: str | None = None  # sağlayıcının kayıt kimliği (varsa tekrar kontrolü buna göre)
    url_is_identity: bool = True  # False: URL paylaşılan bir sayfadır, kimlik değildir (ör. EIA)
    published_at_estimated: bool = False  # published_at gerçek yayın zamanı değilse True
    sectors: tuple[str, ...] = ()
    countries: tuple[str, ...] = ()
    score_inputs: dict = field(default_factory=dict)  # geçici (kural tabanlı) önem girdileri

    @property
    def identity_key(self) -> str | None:
        return f"{self.provider}:{self.external_id}" if self.provider and self.external_id else None


@dataclass(frozen=True)
class EventProfile:
    """Bir olayın gruplama için gereken özeti."""

    key: int | str
    title: str
    event_type: str
    event_date: datetime
    companies: tuple[str, ...]
    text: str = ""  # başlık + özet (sayı çıkarımı için)
    source_types: tuple = ()  # M3.2: olaya bağlı kaynak türleri (kaynak AİLESİ kontrolü için)
    titles: tuple = ()  # M10.40: olaya bağlı kaynak başlıkları (haber sinyali olayın TÜM başlıklarına bakar)


@dataclass
class MatchResult:
    decision: Decision
    reasons: list[str] = field(default_factory=list)


# Yalnızca izleme/kampanya amaçlı olduğu bilinen parametreler güvenle silinir.
# Bilinmeyen parametreler (ör. id, p, article, v) belge kimliği olabilir: KORUNUR.
TRACKING_PARAMS = frozenset({
    "fbclid", "gclid", "dclid", "gbraid", "wbraid", "msclkid", "yclid", "twclid", "ttclid",
    "igshid", "mc_cid", "mc_eid", "_ga", "_gl", "mkt_tok", "li_fat_id", "ocid", "vero_id",
})


def _is_tracking(name: str) -> bool:
    n = name.lower()
    return n.startswith("utm_") or n in TRACKING_PARAMS


def canonical_url(url: str) -> str:
    """Aynı sayfanın zararsız varyantlarını (www, şema, fragment, sondaki /, izleme parametreleri,
    parametre sırası) eşitler. Bilinmeyen sorgu parametreleri KORUNUR: `?id=1` ≠ `?id=2`."""
    p = urlsplit(url.strip())
    host = p.netloc.lower().removeprefix("www.")
    query = sorted((k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not _is_tracking(k))
    q = f"?{urlencode(query)}" if query else ""
    return f"{host}{p.path.rstrip('/')}{q}"


def _norm_company(name: str) -> str:
    return re.sub(r"[^\w]+", " ", name.casefold()).strip()


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[^\W\d_]{3,}", text.casefold())
    return {w for w in words if w not in _STOPWORDS}


def title_similarity(a: str, b: str) -> float:
    """Jaccard benzerliği (0..1). Yalnızca destek sinyali; tek başına karar vermez."""
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


_SUFFIXES = ("ments", "ment", "ings", "ing", "edly", "ed", "es", "s")


def _stem(word: str) -> str:
    """Basit kök: "indicts/indicted/indictment" → "indict", "diverted/diverting" → "divert". Kök en az 4 harf kalır."""
    for suf in _SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 4:
            return word[: -len(suf)]
    return word


@lru_cache(maxsize=50_000)
def _story_tokens(title: str) -> frozenset[str]:
    return frozenset(_stem(w) for w in _tokens(title) if len(w) >= STORY_MIN_LEN and w not in _STORY_STOPWORDS)


@dataclass(frozen=True)
class TermStats:
    """M10.40: başlık sözcüklerinin belge sıklığı (nadirlik için). `n` küçükse sinyal kapalıdır."""
    df: dict
    n: int

    @classmethod
    def of(cls, titles) -> "TermStats":
        df: dict = {}
        n = 0
        for title in titles:
            n += 1
            for w in _story_tokens(title or ""):
                df[w] = df.get(w, 0) + 1
        return cls(df, n)

    def rare(self, word: str) -> bool:
        return self.df.get(word, 0) <= max(2, STORY_MAX_DF * self.n)


def shared_story_terms(a_title: str, b_titles, companies, stats: "TermStats | None") -> list[str]:
    """İki başlığın paylaştığı nadir sözcükler (şirket adları hariç); `b_titles` içinden en çok paylaşanı döner."""
    if stats is None or stats.n < STORY_MIN_CORPUS:
        return []
    company_words = {_stem(w) for c in companies for w in _tokens(c)}
    a = {w for w in _story_tokens(a_title or "") if w not in company_words and stats.rare(w)}
    best: set = set()
    for t in b_titles:
        shared = a & _story_tokens(t or "")
        if len(shared) > len(best):
            best = shared
    return sorted(best)


def types_compatible(a: str, b: str) -> bool:
    return a == b or any(a in g and b in g for g in COMPATIBLE_TYPES)


# ISO tarih/zaman damgaları (ör. 2026-10-13T12:58:10.680Z) rakam üretir ama haberin ayrıntısı değildir; sayısal
# destek sinyalinde SAYILMAZ (M3.1: iki farklı Apple duyurusu ortak zaman damgası rakamlarıyla yanlışlıkla birleşmişti).
_TIMESTAMP_RE = re.compile(r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?Z?)?")


def numbers_in(text: str) -> set[str]:
    out = set()
    for raw in _NUMBER_RE.findall(_TIMESTAMP_RE.sub(" ", text)):
        cleaned = raw.strip(".,").replace(",", "").replace(".", "")
        if cleaned:
            out.add(cleaned)
    return out


def match(article: ArticleCandidate, event: EventProfile, stats: "TermStats | None" = None) -> MatchResult:
    reasons: list[str] = []

    # 1) Zorunlu: ortak varlık
    a_cos = {_norm_company(c) for c in article.companies if c.strip()}
    e_cos = {_norm_company(c) for c in event.companies if c.strip()}
    shared = a_cos & e_cos
    if not shared:
        return MatchResult("separate", ["Ortak şirket/varlık yok."])
    reasons.append(f"Ortak varlık: {', '.join(sorted(shared))}.")

    # 1b) Kaynak AİLESİ farklıysa (şirket açıklaması ↔ bağımsız haber ↔ resmî belge): otomatik birleştirme YOK.
    event_families = {source_family(s) for s in event.source_types}
    if event_families and source_family(article.source_type) not in event_families:
        a_date = article.event_date or article.published_at
        gap = abs((a_date - event.event_date).total_seconds()) / 86400
        sim = title_similarity(article.title, event.title)
        if gap <= DATE_WINDOW_DAYS and sim >= CROSS_FAMILY_SUGGEST_SIM:
            return MatchResult("uncertain", reasons + [
                f"Farklı kaynak ailesi ({source_family(article.source_type)} ↔ {'/'.join(sorted(event_families))}): "
                f"başlık benzerliği {sim:.2f}, tarih farkı {gap:.1f} gün. Bağımsızlık bilinmiyor ve başlık benzerliği tek başına "
                "yetmez: otomatik birleştirilmedi, yalnızca ilişkilendirme ÖNERİSİ."])
        return MatchResult("separate", reasons + ["Farklı kaynak ailesi; başlık/tarih yeterince benzer değil (öneri üretilmedi)."])

    # M10.40: "aynı haber" sinyali (≥ STORY_MIN_SHARED ortak nadir sözcük, olayın tüm başlıklarına karşı)
    # Yalnız bağımsız HABER ailesinde: şirketin kendi blog/duyuruları aynı programla ilgili AYRI duyurulardır (kuru deneme:
    # iki NVIDIA "Genesis Mission" yazısı ortak sözcükle birleşiyordu).
    news_only = source_family(article.source_type) == "news" and {source_family(s) for s in event.source_types} <= {"news"}
    story = shared_story_terms(article.title, (event.title, *event.titles), set(article.companies) | set(event.companies),
                               stats if news_only else None)
    strong_story = len(story) >= STORY_MIN_SHARED

    # 2) Zorunlu: aynı ve BİLİNEN olay türü (bilinmeyen tür iki tarafta "aynı" sayılmaz).
    #    M10.40 istisnası: güçlü haber sinyali varsa tür bilinmese de ya da uyumlu türlerse (dava ↔ ihracat kontrolü) devam edilir.
    a_type, e_type = article.event_type, event.event_type
    if a_type and e_type and not types_compatible(a_type, e_type):
        return MatchResult("separate", reasons + [f"Olay türü farklı ({a_type} ≠ {e_type})."])
    if not (a_type and e_type and a_type == e_type):
        if not strong_story:
            why = "Olay türü bilinmiyor" if not (a_type and e_type) else f"Olay türleri yalnız uyumlu ({a_type} ~ {e_type})"
            return MatchResult("separate", reasons + [f"{why}; güçlü haber sinyali yok, otomatik birleştirilmedi."]
                               + ([f"Ortak nadir sözcükler: {', '.join(story)}."] if story else []))
        reasons.append(f"Olay türü {'uyumlu' if a_type and e_type else 'bilinmiyor'} ({a_type or '?'} / {e_type or '?'}); "
                       f"güçlü haber sinyaliyle devam edildi.")
    else:
        reasons.append(f"Olay türü aynı ({e_type}).")

    # 3) Zorunlu: tarih penceresi
    a_date = article.event_date or article.published_at
    gap = abs((a_date - event.event_date).total_seconds()) / 86400
    if gap > DATE_WINDOW_DAYS and strong_story and gap <= LATE_STORY_WINDOW_DAYS:
        return MatchResult("uncertain", reasons + [
            f"Olay tarihleri {gap:.1f} gün arayla (pencere: {DATE_WINDOW_DAYS} gün) ama ortak nadir sözcükler ({len(story)}): "
            f"{', '.join(story)}. Geç yeniden yayın olabilir: otomatik birleştirilmedi, yalnızca ÖNERİ."])
    if gap > DATE_WINDOW_DAYS:
        return MatchResult(
            "separate",
            reasons + [f"Olay tarihleri {gap:.1f} gün arayla (pencere: {DATE_WINDOW_DAYS} gün)."],
        )
    reasons.append(f"Olay tarihleri {gap:.1f} gün arayla.")

    # Destek sinyalleri
    # `claim` makine üretimli üst veridir (kalem kodları, zaman damgaları): sayısal destek sinyaline GİRMEZ.
    a_nums = numbers_in(f"{article.title} {article.summary or ''}")
    e_nums = numbers_in(event.text or event.title)
    if a_nums and e_nums:
        common = a_nums & e_nums
        if not common:
            return MatchResult(
                "separate",
                reasons + [f"Sayısal bilgiler çelişiyor ({sorted(a_nums)} / {sorted(e_nums)})."],
            )
        reasons.append(f"Ortak sayısal bilgi: {', '.join(sorted(common))}.")
        support = True
    else:
        support = False

    sim = title_similarity(article.title, event.title)
    if sim >= TITLE_SIM_SUPPORT:
        reasons.append(f"Başlık benzerliği {sim:.2f} (destek sinyali).")
        support = True
    else:
        reasons.append(f"Başlık benzerliği düşük ({sim:.2f}).")
    if strong_story:
        reasons.append(f"Ortak nadir sözcükler ({len(story)}): {', '.join(story)} (aynı haber sinyali).")
        support = True

    if support:
        return MatchResult("merge", reasons)
    return MatchResult(
        "uncertain",
        reasons + ["Zorunlu koşullar sağlandı ama destekleyen sinyal yok; otomatik birleştirilmedi."],
    )


def copy_similarity(article: ArticleCandidate, event: EventProfile) -> float | None:
    """M7.3: title similarity when `article` is a copy of the same news as `event`, else None. Known but different
    event types are still never merged; number conflicts are checked by the caller."""
    if not ({_norm_company(c) for c in article.companies if c.strip()} & {_norm_company(c) for c in event.companies if c.strip()}):
        return None
    families = {source_family(s) for s in event.source_types}
    if families and source_family(article.source_type) not in families:
        return None
    if article.event_type and event.event_type and article.event_type != event.event_type:
        return None
    gap = abs(((article.event_date or article.published_at) - event.event_date).total_seconds()) / 86400
    sim = title_similarity(article.title, event.title)
    return sim if gap <= DATE_WINDOW_DAYS and sim >= COPY_TITLE_SIM else None


def _numbers_conflict(article: ArticleCandidate, event: EventProfile) -> bool:
    a, e = numbers_in(f"{article.title} {article.summary or ''}"), numbers_in(event.text or event.title)
    return bool(a and e and not a & e)


@dataclass
class GroupingOutcome:
    action: Literal["duplicate", "attached", "new_event", "new_event_uncertain"]
    event_key: int | str | None
    reasons: list[str]
    suggested_keys: list[int | str] = field(default_factory=list)


def decide(
    article: ArticleCandidate,
    events: list[EventProfile],
    known_urls: set[str],
    known_ids: set[str] | frozenset[str] = frozenset(),
) -> GroupingOutcome:
    """Tek makale için eylem seçer: tekrar, mevcut olaya ekle, yeni olay (belirsizse işaretli)."""
    key = article.identity_key
    if key and key in known_ids:
        return GroupingOutcome("duplicate", None, [f"Aynı sağlayıcı kaydı ({key}) zaten kayıtlı; tekrar eklenmedi."])
    if article.url_is_identity and canonical_url(article.url) in known_urls:
        return GroupingOutcome("duplicate", None, ["Aynı URL zaten kayıtlı; tekrar eklenmedi."])

    stats = TermStats.of(t for ev in events for t in (ev.title, *ev.titles))
    results = [(ev, match(article, ev, stats)) for ev in events]
    merges = [(ev, r) for ev, r in results if r.decision == "merge"]
    uncertain = [(ev, r) for ev, r in results if r.decision == "uncertain"]
    copies = [(ev, sim) for ev in events if (sim := copy_similarity(article, ev)) is not None]

    if len(copies) > 1:  # several copy candidates: ambiguous, never merged
        return GroupingOutcome("new_event_uncertain", None, ["Birden fazla aynı haber kopyası adayı; otomatik birleştirilmedi."]
                               + [f"[{ev.key}] aynı haber kopyası adayı (benzerlik {sim:.2f})." for ev, sim in copies],
                               [ev.key for ev, _ in copies])

    if len(merges) == 1 and not uncertain:
        ev, r = merges[0]
        return GroupingOutcome("attached", ev.key, r.reasons)

    # M10.40: aynı haberin önceden ayrı kalmış parçaları birden çok güçlü aday üretir. Bir aday ötekilerden AÇIKÇA güçlüyse
    # (daha çok ortak nadir sözcük, eşitlikte daha yüksek başlık benzerliği) ona katılınır; tam eşitlikte eski kural geçerli:
    # belirsiz, öneri olarak kullanıcıya gider.
    if len(merges) > 1:
        companies = set(article.companies)

        def strength(item):
            e = item[0]
            terms = shared_story_terms(article.title, (e.title, *e.titles), companies | set(e.companies), stats)
            return (len(terms), round(title_similarity(article.title, e.title), 6))
        ranked = sorted(merges, key=strength, reverse=True)
        if strength(ranked[0]) > strength(ranked[1]) and (not copies or copies[0][0] is ranked[0][0]):
            best_ev, best_r = ranked[0]
            others = [e.key for e, _ in ranked[1:]]
            return GroupingOutcome("attached", best_ev.key, best_r.reasons + [
                f"Birden fazla güçlü aday vardı ({others}); en çok ortak nadir sözcüklü olan seçildi."])

    # M10.40: tek güçlü eşleşme varken belirsiz adaylar artık engel değildir. "Belirsiz" = zorunlu koşullar tutuyor ama hiçbir
    # destek sinyali yok (başlık benzerliği < TITLE_SIM_SUPPORT, ortak sayı yok, haber sinyali yok) — yani tanımı gereği zayıf.
    # Çok haber üreten şirkette (ör. Nvidia) aynı tür ve tarihteki onlarca ilgisiz olay her yeni haberi ayrı bırakıyordu.
    if len(merges) == 1 and (not copies or copies[0][0] is merges[0][0]):  # başka olayı gösteren kopya adayı varsa değil
        ev, r = merges[0]
        return GroupingOutcome("attached", ev.key, r.reasons + [
            f"Destek sinyali olmayan belirsiz adaylar engel sayılmadı: {[e.key for e, _ in uncertain]}."])

    if copies and not _numbers_conflict(article, copies[0][0]):
        ev, sim = copies[0]
        blockers = [e for e, r in merges + uncertain if e is not ev and (
            r.decision == "merge" or title_similarity(article.title, e.title) >= TITLE_SIM_SUPPORT)]
        if not blockers:
            ignored = [e.key for e, _ in uncertain if e is not ev]
            why = [f"aynı haber kopyası (benzerlik {sim:.2f})."]
            if ignored:
                why.append(f"Düşük benzerlikli belirsiz eşleşmeler engel sayılmadı: {ignored}.")
            return GroupingOutcome("attached", ev.key, why)

    if merges or uncertain:
        keys = [ev.key for ev, _ in merges + uncertain]
        why = ["Birleştirme belirsiz; makale ayrı olay olarak tutuldu."]
        if len(merges) + len(uncertain) > 1:
            why.append("Birden fazla olası olay var (belirsiz/çakışan eşleşme).")
        for ev, r in merges + uncertain:
            why.append(f"[{ev.key}] " + " ".join(r.reasons))
        return GroupingOutcome("new_event_uncertain", None, why, keys)

    return GroupingOutcome("new_event", None, ["Mevcut hiçbir olayla eşleşmedi."])
