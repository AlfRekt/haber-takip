"""M5.5/M5.6: which tickers an event refers to, for exact-ticker lookup of Congress disclosures.

M5.6: `Event.tickers` (written by adapters from structured data) is used first. When it is empty, the M5.5 rule A
fallback applies: events store company NAMES. Adapters write those names from the watchlist (`WATCHLIST[t].name`), so a name
that is exactly a canonical watchlist name maps back to its ticker. No alias, fuzzy or external lookup.
Board decision (HABA-33): only events whose company comes from a strong source count; regulator RSS and GDELT name the
company from a headline alias match, so events backed only by them get no ticker.
"""
from .ingestion.watchlist import WATCHLIST
from .models import Event

TICKER_BASIS = "watchlist_canonical_name"
STORED_BASIS = "event_tickers"
STRONG_PROVIDERS = {"sec_edgar", "finnhub", "gnews", "alpaca"}  # company from CIK / symbol query, not a headline alias
_BY_NAME = {c.name: c.ticker for c in WATCHLIST.values()}


def _strong(event: Event) -> bool:
    return any(s.provider in STRONG_PROVIDERS or s.source_type == "company_pr" for s in event.sources)


def event_tickers(event: Event) -> tuple[list[str], str, str | None]:
    """(tickers, basis = which path was used, reason-if-empty)."""
    stored = sorted({t["ticker"] for t in event.tickers or []})
    if stored:
        return stored, STORED_BASIS, None
    tickers, reason = canonical_name_tickers(event)
    return tickers, TICKER_BASIS, reason


def canonical_name_tickers(event: Event) -> tuple[list[str], str | None]:
    """M5.5 rule A: (tickers, reason-if-empty)."""
    tickers = sorted({_BY_NAME[n] for n in event.companies or [] if n in _BY_NAME})
    if not tickers:
        return [], "Olayın şirketi izleme listesindeki bir kanonik adla birebir eşleşmiyor; sembol yok."
    if not _strong(event):
        return [], ("Olayın şirketi yalnızca başlıktaki ada göre atanmış (düzenleyici duyurusu/GDELT); "
                    "sembol eşleştirmesi yapılmaz.")
    return tickers, None
