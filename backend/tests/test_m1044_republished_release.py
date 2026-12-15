"""M10.44: toplayıcıdaki aynen şirket bülteni kopyası başlık seçiminde tanınır; doğrulama/tür değişmez."""
from datetime import datetime, timedelta
from types import SimpleNamespace as S

from app.headline import REPUBLISHED_RELEASE_TIER, best_source, is_republished_release, tier
from app.verification import verify

D = datetime(2026, 12, 10, 9, 0)
NOKIA = "Nokia Oyj: Nokia and SK Telecom collaborate on RAN Digital Twin using NVIDIA technology to advance AI-native networks"
STOCK = "NOK Stock Eyes Third Straight Annual Gain: Will Its AI Push Sustain It?"


def src(title, publisher, stype="news_aggregated", h=0, id=0):
    return S(title=title, publisher=publisher, source_type=stype, published_at=D + timedelta(hours=h), id=id,
             contradicts=False, wire_origin=None, attached_by_rule=False)


def test_both_signals_required_real_titles():
    assert is_republished_release("news_aggregated", "FinanzNachrichten", NOKIA)  # #879
    # real false-positive candidates from the DB
    assert not is_republished_release("news_aggregated", "The Economic Times", "Gorilla Technology Group: Gorilla seeks $1.7 billion loan for Nvidia")
    assert not is_republished_release("news_aggregated", "FinanzNachrichten", "Alphabet Inc. (GOOG) Dips More Than Broader Market: What You Should Know")
    assert not is_republished_release("news_aggregated", "Yahoo", NOKIA)  # prefix alone is not enough
    assert not is_republished_release("news_aggregated", "FinanzNachrichten", STOCK)  # publisher alone is not enough
    assert not is_republished_release("news", "FinanzNachrichten", NOKIA)  # only aggregator records


def test_tier_between_official_and_news():
    assert tier("company_pr") < tier("news_aggregated", "FinanzNachrichten", NOKIA) == REPUBLISHED_RELEASE_TIER < tier("news")
    assert tier("news_aggregated", "FinanzNachrichten", STOCK) == 2


def test_879_headline_and_official_still_wins():
    stock, release = src(STOCK, "Yahoo", h=-3, id=1), src(NOKIA, "FinanzNachrichten", h=2, id=2)
    assert best_source([stock, release], STOCK) is release
    assert best_source([stock, release, src("Independent report", "Reuters", "news", h=-9, id=3)]) is release
    own = src("Nokia and SK Telecom collaborate on RAN Digital Twin", "Nokia", "company_pr", h=5, id=4)
    assert best_source([stock, release, own], NOKIA) is own


def test_verification_and_source_type_unchanged():
    stock, release = src(STOCK, "Yahoo", id=1), src(NOKIA, "FinanzNachrichten", id=2)
    v = verify([stock, release])
    assert release.source_type == "news_aggregated"
    assert v.status != "confirmed_by_primary_source" and not v.has_primary_document
    assert (v.status, v.independent_sources) == ((w := verify([stock, src("Other title", "FinanzNachrichten", id=2)])).status, w.independent_sources)
