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
"""
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

DATE_WINDOW_DAYS = 2
TITLE_SIM_SUPPORT = 0.5

Decision = Literal["merge", "separate", "uncertain"]

_STOPWORDS = {
    "ve", "ile", "bir", "bu", "için", "icin", "de", "da", "the", "a", "of", "to", "in", "on",
    "demo", "hakkında", "hakkinda", "açıldı", "acildi", "bildirildi",
}
_NUMBER_RE = re.compile(r"\d[\d.,]*")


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
    event_date: datetime | None = None  # bilinmiyorsa published_at kullanılır
    wire_origin: str | None = None
    claim: str | None = None
    summary: str | None = None  # varsa sayısal bilgi çıkarımına dahil edilir
    is_demo: bool = False


@dataclass(frozen=True)
class EventProfile:
    """Bir olayın gruplama için gereken özeti."""

    key: int | str
    title: str
    event_type: str
    event_date: datetime
    companies: tuple[str, ...]
    text: str = ""  # başlık + özet (sayı çıkarımı için)


@dataclass
class MatchResult:
    decision: Decision
    reasons: list[str] = field(default_factory=list)


def canonical_url(url: str) -> str:
    """Aynı sayfanın küçük varyantlarını (www, sorgu, fragment, sondaki /) eşitler."""
    p = urlsplit(url.strip())
    host = p.netloc.lower().removeprefix("www.")
    return f"{host}{p.path.rstrip('/')}".lower()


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


def numbers_in(text: str) -> set[str]:
    out = set()
    for raw in _NUMBER_RE.findall(text):
        cleaned = raw.strip(".,").replace(",", "").replace(".", "")
        if cleaned:
            out.add(cleaned)
    return out


def match(article: ArticleCandidate, event: EventProfile) -> MatchResult:
    reasons: list[str] = []

    # 1) Zorunlu: ortak varlık
    a_cos = {_norm_company(c) for c in article.companies if c.strip()}
    e_cos = {_norm_company(c) for c in event.companies if c.strip()}
    shared = a_cos & e_cos
    if not shared:
        return MatchResult("separate", ["Ortak şirket/varlık yok."])
    reasons.append(f"Ortak varlık: {', '.join(sorted(shared))}.")

    # 2) Zorunlu: aynı olay türü
    if article.event_type != event.event_type:
        return MatchResult(
            "separate",
            reasons + [f"Olay türü farklı ({article.event_type or '?'} ≠ {event.event_type})."],
        )
    reasons.append(f"Olay türü aynı ({event.event_type}).")

    # 3) Zorunlu: tarih penceresi
    a_date = article.event_date or article.published_at
    gap = abs((a_date - event.event_date).total_seconds()) / 86400
    if gap > DATE_WINDOW_DAYS:
        return MatchResult(
            "separate",
            reasons + [f"Olay tarihleri {gap:.1f} gün arayla (pencere: {DATE_WINDOW_DAYS} gün)."],
        )
    reasons.append(f"Olay tarihleri {gap:.1f} gün arayla.")

    # Destek sinyalleri
    a_nums = numbers_in(f"{article.title} {article.summary or ''} {article.claim or ''}")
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

    if support:
        return MatchResult("merge", reasons)
    return MatchResult(
        "uncertain",
        reasons + ["Zorunlu koşullar sağlandı ama destekleyen sinyal yok; otomatik birleştirilmedi."],
    )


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
) -> GroupingOutcome:
    """Tek makale için eylem seçer: tekrar, mevcut olaya ekle, yeni olay (belirsizse işaretli)."""
    if canonical_url(article.url) in known_urls:
        return GroupingOutcome("duplicate", None, ["Aynı URL zaten kayıtlı; tekrar eklenmedi."])

    results = [(ev, match(article, ev)) for ev in events]
    merges = [(ev, r) for ev, r in results if r.decision == "merge"]
    uncertain = [(ev, r) for ev, r in results if r.decision == "uncertain"]

    if len(merges) == 1 and not uncertain:
        ev, r = merges[0]
        return GroupingOutcome("attached", ev.key, r.reasons)

    if merges or uncertain:
        keys = [ev.key for ev, _ in merges + uncertain]
        why = ["Birleştirme belirsiz; makale ayrı olay olarak tutuldu."]
        if len(merges) + len(uncertain) > 1:
            why.append("Birden fazla olası olay var (belirsiz/çakışan eşleşme).")
        for ev, r in merges + uncertain:
            why.append(f"[{ev.key}] " + " ".join(r.reasons))
        return GroupingOutcome("new_event_uncertain", None, why, keys)

    return GroupingOutcome("new_event", None, ["Mevcut hiçbir olayla eşleşmedi."])
