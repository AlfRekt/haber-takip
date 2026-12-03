"""Claim-level verification (M10.18–M10.19): a verification status for EACH fact / source claim of an analysis.

The event already has one status from all of its sources (`verification.verify`). A single analysis statement may rest on
only some of them, so its status is computed with the SAME rules, but only from the sources that statement cites.

M10.19 adds a text check against the CITED sources only (title + permitted short excerpt + publisher + stored publisher
claim): the existing guards already compare numbers / proper names with ALL sources; here a statement whose significant
number does not appear in the source it cites is downgraded to `unverified` (the citation does not support it), and a
proper name that does not appear there is shown as a warning only (translations / suffixes can cause false alarms).
Finding the numbers and names in the cited text is NOT proof that the statement is right: it only means no mismatch was
found.

What this does NOT do:
  * It does not read article bodies; only the stored title / short excerpt are available.
  * It never upgrades a statement above what its cited sources allow, and a statement without a resolvable citation is
    `unverified`.
  * Nothing is stored: the status is computed when the analysis is read, from the event's CURRENT sources, so it follows
    merges and new sources without regenerating the analysis.
"""
from dataclasses import dataclass, field
from types import SimpleNamespace

from .analysis.guards import Corpus, ungrounded_numbers, ungrounded_terms
from .verification import verify

CAVEAT = ("Atfın doğruluğu yapay zekânın kaynak göstermesine ve kod denetimine dayanır; kaynak metni ayrıca okunmadı.")
CAVEAT_TEXT = ("Kontrol yalnız saklanan başlık/kısa özet üzerinde yapıldı; tam metin okunmadı. Sayı ve adların kaynakta geçmesi "
               "ifadenin doğru olduğunu kanıtlamaz, yalnız uyumsuzluk bulunmadığını gösterir.")


@dataclass(frozen=True)
class ClaimStatus:
    status: str
    reason: str
    cited: int  # cited sources that could be resolved
    independent_sources: int
    scope: str  # "document" | "claim" (same meaning as the event-level status)
    text_check: str = "not_run"  # consistent | names_missing | numbers_missing | no_text | not_run
    missing: list[str] = field(default_factory=list)  # numbers / names not found in the cited text
    text_basis: str = ""  # "title" | "title_excerpt"


def resolve_sources(analysis_sources, event_sources) -> dict[str, object]:
    """Map "S1"… to source rows. Prefer the event's live SourceArticle (it has wire_origin / attached_by_rule); fall back to
    the analysis' own snapshot when the source is no longer attached (e.g. moved by a merge)."""
    live = {s.id: s for s in event_sources}
    out = {}
    for ref in analysis_sources:
        s = live.get(ref.source_id)
        out[ref.ref] = s if s is not None else SimpleNamespace(
            publisher=ref.publisher, source_type=ref.source_type, wire_origin=None, contradicts=ref.contradicts,
            title=ref.title, attached_by_rule=False, claim=None)
    return out


def source_texts(analysis_sources, by_ref: dict[str, object]) -> dict[str, tuple[list[str], bool]]:
    """"S1" -> (texts the model saw for that source, has_excerpt). Uses the analysis' snapshot (title/excerpt as sent to the
    model) plus the live publisher claim when available."""
    out = {}
    for ref in analysis_sources:
        live = by_ref.get(ref.ref)
        texts = [ref.title or "", ref.excerpt or "", ref.publisher or "", ref.published_at or "", getattr(live, "claim", None) or ""]
        out[ref.ref] = ([t for t in texts if t], bool(ref.excerpt))
    return out


def _text_check(text: str, refs: list[str], texts: dict, names: tuple) -> tuple[str, list[str], list[str], str]:
    """-> (kind, missing_numbers, missing_names, basis)."""
    chunks, excerpt = [], False
    for r in refs:
        t, has_ex = texts.get(r, ([], False))
        chunks += t
        excerpt = excerpt or has_ex
    basis = "title_excerpt" if excerpt else "title"
    if not any(c.strip() for c in chunks):
        return "no_text", [], [], ""
    corpus = Corpus.build([*chunks, *names])  # event companies / sectors / countries are the event's own metadata
    nums = ungrounded_numbers(text, corpus)
    terms = ungrounded_terms(text, corpus)
    kind = "numbers_missing" if nums else "names_missing" if terms else "consistent"
    return kind, nums, terms, basis


def claim_status(refs: list[str], by_ref: dict[str, object], event_has_contradiction: bool, text: str | None = None,
                 texts: dict | None = None, names: tuple = ()) -> ClaimStatus:
    cited_refs = [r for r in dict.fromkeys(refs) if r in by_ref]
    cited = [by_ref[r] for r in cited_refs]
    if not cited:
        return ClaimStatus("unverified", "Bu ifade çözülebilen bir kaynağa atıf yapmıyor; doğrulanmış sayılmaz.", 0, 0, "claim")
    v = verify(cited)
    n = len(cited)
    status = v.status
    reason = f"Yalnız bu ifadenin atıf yaptığı {n} kaynağa göre: {v.reason}"
    if event_has_contradiction and not any(getattr(s, "contradicts", False) for s in cited):
        reason += " Olayda, bu ifadenin atıf yapmadığı ve ana anlatımla çelişen başka bir kaynak var."
    if text is None or texts is None:
        return ClaimStatus(status, f"{reason} {CAVEAT}", n, v.independent_sources, v.scope)

    kind, nums, terms, basis = _text_check(text, cited_refs, texts, names)
    where = "başlığında" if basis == "title" else "başlığında ve kısa özetinde"
    if kind == "numbers_missing":
        status = "unverified"
        reason = (f"Metin kontrolü: bu ifadedeki sayı(lar) ({', '.join(nums)}) atıf yapılan kaynağın {where} geçmiyor; atıf ifadeyi "
                  f"desteklemiyor olabilir, bu yüzden doğrulanmış sayılmadı. Kaynak kuralına göre durum: {v.status}. {reason}")
    elif kind == "names_missing":
        reason += f" Uyarı: bu ifadedeki ad(lar) ({', '.join(terms)}) atıf yapılan kaynağın {where} geçmiyor (çeviri olabilir)."
    elif kind == "consistent":
        reason += f" Metin kontrolü: ifadedeki sayı ve adlar atıf yapılan kaynağın {where} geçiyor."
    else:
        reason += " Metin kontrolü yapılamadı: atıf yapılan kaynağın saklanan metni yok."
    return ClaimStatus(status, f"{reason} {CAVEAT_TEXT}", n, v.independent_sources, v.scope, kind, [*nums, *terms], basis)
