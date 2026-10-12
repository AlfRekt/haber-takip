"""Kaynaklardan doğrulama durumu ve gerekçesi üretir.

Bağımsızlık = farklı *orijinal* kaynak. Aynı ajans haberini (wire_origin aynı)
kopyalayan siteler tek bağımsız kaynak sayılır.
"""
from dataclasses import dataclass
from typing import Protocol

PRIMARY_TYPES = {"primary_filing", "company_pr", "regulator"}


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


def independent_origin(s: SourceLike) -> str:
    return (s.wire_origin or s.publisher).strip().lower()


def verify(sources: list[SourceLike]) -> Verification:
    if not sources:
        return Verification("unverified", "Olaya bağlı hiçbir kaynak yok.", 0)

    origins = {independent_origin(s) for s in sources if not s.contradicts}
    n = len(origins)

    if any(s.contradicts for s in sources):
        return Verification(
            "disputed",
            "Kaynaklardan en az biri olayın ana anlatımıyla çelişiyor; çelişki çözülene kadar tartışmalı kabul edilir.",
            n,
        )
    if any(s.source_type in PRIMARY_TYPES for s in sources):
        return Verification(
            "confirmed_by_primary_source",
            "Olay, resmî/birincil bir kaynakla (bildirim, şirket açıklaması veya düzenleyici duyuru) doğrulandı.",
            n,
        )
    if n >= 2:
        return Verification(
            "corroborated",
            f"{n} bağımsız orijinal kaynak aynı olayı bildiriyor (ajans kopyaları tek sayıldı); birincil belge yok.",
            n,
        )
    if len(sources) > 1:
        return Verification(
            "single_source",
            "Birden fazla yayın var ancak hepsi aynı orijinal kaynağa dayanıyor (ör. aynı ajans haberi); bağımsız teyit sayılmaz.",
            n,
        )
    return Verification("single_source", "Yalnızca tek bir kaynak var.", n)
