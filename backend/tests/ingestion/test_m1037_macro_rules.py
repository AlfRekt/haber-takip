"""M10.37: şirket anmayan makro/enerji başlık kuralları (kurul: "evet makro başlıklar için de kural yazalım"). Ağsız.

Başlıklar elle yazılmış örneklerdir; gerçek haber değildir (DB'deki gerçek başlıklarla kuru deneme PROJECT_STATUS'ta)."""
import pytest

from app.ingestion.classify import classify_title, topic_for
from app.ingestion.npr_rss import FEEDS, NprRssAdapter
from app.ingestion.base import RawRecord
from datetime import datetime


@pytest.mark.parametrize("title,rule", [
    ("Fed raises interest rates as inflation stays high", "content.macro_rates"),
    ("Federal Reserve holds rates steady for a third meeting", "content.macro_rates"),
    ("ECB cuts rates by a quarter point", "content.macro_rates"),
    ("Trump demands giant Fed rate cuts as Warsh faces another hike", "content.macro_rates"),
    ("Inflation cooled to 2.4% in November", "content.macro_data"),
    ("Consumer prices rose more than expected last month", "content.macro_data"),
    ("U.S. economy added 150,000 jobs in November", "content.macro_data"),
    ("New Jobless Claims Fall to 1969 Levels", "content.macro_data"),
    ("China's economy grew 4.8% in the third quarter", "content.macro_data"),
    ("Oil prices jump after OPEC cuts output", "content.energy_market"),
    ("OPEC+ agrees to boost output in January", "content.energy_market"),
    ("Gas prices fell for a fifth straight week", "content.energy_market"),
])
def test_macro_event_headlines_are_classified(title, rule):
    c = classify_title(title)
    assert (c.event_type, c.kind, c.rule) == ("macro_policy", "event", rule), c.note
    assert topic_for(c.event_type) == "macro_policy"


@pytest.mark.parametrize("title", [
    # soru / açıklayıcı
    "Why is inflation still rising?",
    "How the Fed's rate cut affects your mortgage",
    "Economists say U.S. population loss threatens prosperity. Why is the White House celebrating?",
    # önizleme / beklenti / piyasa özeti / yorum (DB'deki gerçek başlık kalıpları)
    "Fed's Rate Decision In Focus Following Weak Jobs Data",
    "Stock Market Today: Dow Rises, Nasdaq Tumbles; Jobs Report Due (Live Coverage)",
    "The Fed Is All but Guaranteed to Hike Rates in December. Here's the Good News for Investors.",
    "Buckle Up! Here's How Many Federal Reserve Rate Hikes Are Forecast for 2027.",
    "Nasdaq Futures Struggle To Rebound After Tech Rout On AI Jitters, Fed Rate Hike Concerns",
    "Friday rundown: Weak jobs report and tech sector getting hit",
    "Fed expected to cut rates next week",
    # tek sinyal: yalnız özne ya da yalnız hareket
    "Powell speaks at Jackson Hole",
    "Inflation and the American dream",
    "Oil and gas workers rally in Texas",
    "Prices jump at the grocery store",
])
def test_non_event_or_single_signal_headlines_stay_unclassified(title):
    c = classify_title(title)
    assert c.event_type != "macro_policy" or c.rule == "content.macro_policy", c.note


def test_layoff_rule_and_macro_rule_do_not_collide_on_fed_job_cuts():
    # 'cuts … jobs' + 'fed' → layoff kuralı makro bağlamı dışlar; makro veri kuralı da hareket+gösterge ister
    c = classify_title("Fed cuts rates as payrolls shrink")
    assert c.event_type == "macro_policy"


def test_npr_macro_headline_without_company_becomes_event():
    feed = next(f for f in FEEDS if f.key == "npr_economy")
    a = NprRssAdapter(True, None, feeds=[feed])
    raw = RawRecord("npr", "g1", datetime(2026, 12, 8), {
        "feed": feed.key, "title": "Fed raises interest rates as inflation stays high",
        "link": "https://www.npr.org/2026/12/08/1/fed-rates", "guid": "g1",
        "pub_date": "Mon, 08 Dec 2026 15:00:00 -0500", "creator": "Scott Horsley"})
    c = a.normalize(raw)
    assert c is not None and c.event_type == "macro_policy" and c.companies == ()
    assert c.classification_note.startswith("content.macro_rates")


@pytest.mark.parametrize("title", [
    "The merger between Tesla and SpaceX has been called off",
    "Tesla and SpaceX call off a merger \u2014 at least for now",
    "Chipmaker scraps $5 billion acquisition after regulator pushback",
])
def test_called_off_merger_is_m_and_a(title):
    c = classify_title(title)
    assert (c.event_type, c.rule) == ("m_and_a", "content.m_and_a_terminated"), c.note


def test_merger_without_cancel_verb_is_not_terminated_rule():
    assert classify_title("Merger talk heats up in the chip industry").rule != "content.m_and_a_terminated"


def test_ends_only_counts_with_merger_talks():
    assert classify_title("Tesla, SpaceX End Merger Talks").rule == "content.m_and_a_terminated"
    assert classify_title("Tesla-SpaceX Merger Talks End").rule == "content.m_and_a_terminated"
    # gerçek DB başlığı (M10.37 kuru deneme): 'Ends' kasımı anlatıyor, birleşmeyi değil
    assert classify_title("Tech Rebound Rolls On and the Musk Merger Talk Heats Up, but November Still Ends in the Red").rule \
        != "content.m_and_a_terminated"
