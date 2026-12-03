"""Claim-level verification (M10.18): a verification status for EACH fact / source claim of an analysis.

The event already has one status from all of its sources (`verification.verify`). A single analysis statement may rest on
only some of them, so its status is computed with the SAME rules, but only from the sources that statement cites.

What this does NOT do:
  * It does not read article bodies. That a cited source really supports the wording rests on the model's citation plus
    the existing code guards (valid refs, grounded numbers/names). The reason text says so.
  * It never upgrades a statement above what its cited sources allow, and a statement without a resolvable citation is
    `unverified`.
  * Nothing is stored: the status is computed when the analysis is read, from the event's CURRENT sources, so it follows
    merges and new sources without regenerating the analysis.
"""
from dataclasses import dataclass
from types import SimpleNamespace

from .verification import verify

CAVEAT = ("Atfın doğruluğu yapay zekânın kaynak göstermesine ve kod denetimine dayanır; kaynak metni ayrıca okunmadı.")


@dataclass(frozen=True)
class ClaimStatus:
    status: str
    reason: str
    cited: int  # cited sources that could be resolved
    independent_sources: int
    scope: str  # "document" | "claim" (same meaning as the event-level status)


def resolve_sources(analysis_sources, event_sources) -> dict[str, object]:
    """Map "S1"… to source rows. Prefer the event's live SourceArticle (it has wire_origin / attached_by_rule); fall back to
    the analysis' own snapshot when the source is no longer attached (e.g. moved by a merge)."""
    live = {s.id: s for s in event_sources}
    out = {}
    for ref in analysis_sources:
        s = live.get(ref.source_id)
        out[ref.ref] = s if s is not None else SimpleNamespace(
            publisher=ref.publisher, source_type=ref.source_type, wire_origin=None, contradicts=ref.contradicts,
            title=ref.title, attached_by_rule=False)
    return out


def claim_status(refs: list[str], by_ref: dict[str, object], event_has_contradiction: bool) -> ClaimStatus:
    cited = [by_ref[r] for r in dict.fromkeys(refs) if r in by_ref]
    if not cited:
        return ClaimStatus("unverified", "Bu ifade çözülebilen bir kaynağa atıf yapmıyor; doğrulanmış sayılmaz.", 0, 0, "claim")
    v = verify(cited)
    n = len(cited)
    reason = f"Yalnız bu ifadenin atıf yaptığı {n} kaynağa göre: {v.reason}"
    if event_has_contradiction and not any(getattr(s, "contradicts", False) for s in cited):
        reason += " Olayda, bu ifadenin atıf yapmadığı ve ana anlatımla çelişen başka bir kaynak var."
    return ClaimStatus(v.status, f"{reason} {CAVEAT}", n, v.independent_sources, v.scope)
