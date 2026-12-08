"""M10.37: Tesla izleme listesinde (kurul: "Yes, add Tesla"). Ağsız."""
from app.congress_match import _BY_NAME
from app.ingestion.watchlist import WATCHLIST, match_companies


def _tickers(title: str) -> list[str]:
    return [c.ticker for c in match_companies(title)]


def test_tesla_is_watched_with_canonical_name():
    c = WATCHLIST["TSLA"]
    assert (c.name, c.category, c.country) == ("Tesla, Inc.", "us_tech", "ABD")
    assert _BY_NAME["Tesla, Inc."] == "TSLA"  # Kongre eşleşmesi kanonik adı tanır


def test_tesla_headlines_match_as_whole_word():
    assert _tickers("Tesla and SpaceX call off a merger — at least for now") == ["TSLA"]
    assert _tickers("The merger between Tesla and SpaceX has been called off") == ["TSLA"]
    assert _tickers("Tesla's robotaxi plans face scrutiny") == ["TSLA"]


def test_non_company_tesla_mentions_do_not_match():
    assert _tickers("A museum honors Nikola Tesla") == []
    assert _tickers("Hobbyists build Tesla coils at home") == []
    assert _tickers("Teslas line up at a charging station") == []  # tam kelime değil
    # Şirket aynı başlıkta ayrıca geçiyorsa yine eşleşir
    assert _tickers("Nikola Tesla's name, Tesla's brand: a history") == ["TSLA"]
