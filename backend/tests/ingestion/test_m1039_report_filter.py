"""M10.39: rapor başını dolduran yorum/özet başlıkları ve tür belirsizken tutarın puana etkisi (kurul: "Fix report filter").

Başlıklar 2026-12 haftasında Finnhub (Yahoo) üzerinden gelen gerçek başlık kalıplarıdır; yalnız sınıflandırma denenir."""
import pytest

from app.ingestion.classify import classify_source, classify_title
from app.ingestion.watchlist import UNCLASSIFIED_MAGNITUDE_CAP, provisional_inputs_for_title

AGG = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("Opinion: Microsoft Is 19% Below Its High. 23x Fiscal 2028 Earnings Would Take It Back to $556", "commentary.opinion_label"),
    ("Billionaire David Booth’s Dimensional Fund Advisors Reported a $551 Billion 13F Portfolio, Led by Nvidia", "commentary.investor_portfolio"),
    ("Cathie Wood Just Bought $11 Million of Advanced Micro Devices Across 3 ARK Funds", "commentary.investor_portfolio"),
    ("Jim Cramer Says Sell Nvidia Stock and Calls AMD “Such a Buy Here”", "commentary.pundit"),
    ("Zacks Investment Ideas feature highlights: Nvidia", "commentary.pundit"),
    ("Steve Ballmer Borrowed to Buy $46 Million of Microsoft Stock in 1989. Those Shares Would Be Worth About $60 Billion Today", "commentary.personal_finance"),
    ("How Much Capital Gains Tax Will a 59-Year-Old Owe on $500,000 of Nvidia Stock She Inherits?", "commentary.personal_finance"),
    ("Price Prediction: Nvidia Stock Will Hit $200 on This Date", "commentary.price_talk"),
    ("Microsoft vs. Oracle: Which Technology Stock Is a Better Buy for 2027?", "commentary.price_talk"),
    ("Forget Microsoft: AMD Has More to Lose If OpenAI Can’t Pay for 6 Gigawatts", "commentary.price_talk"),
    ("SpaceX Is the Real Loser in Nvidia’s Rent-Not-Sell Plan. Here’s the $40 Billion Problem", "commentary.framing"),
    ("Bad News for Nvidia: Neoclouds Are Now Expected to Spend $515 Billion Less Through 2030", "commentary.framing"),
    ("A US government stake in Nvidia would cost more than $300 billion: Chart of the Day", "commentary.framing"),
    ("Stock Market Today: Dow Drops 1,000 Points On Inflation Data; Broadcom, Nvidia Are Key Movers (Live Coverage)", "roundup.market_wrap"),
    ("Dow Jones Futures Fall After Nvidia 10-Q Filing, Strong Broadcom Earnings; CPI Inflation Due", "roundup.market_wrap"),
    ("Asian stocks are mixed as the Nvidia inquiry widens in the US", "roundup.market_wrap"),
    # M10.58 (#778): two days of this daily bulletin were grouped into one event
    ("Nvidia filing uncertainty, Fed decision and oil prices - What’s moving markets", "roundup.market_wrap"),
    ("Nvidia 10-Q filing deadline; Fed decision ahead - what's moving markets", "roundup.market_wrap"),
    ("Global Document AI Market Report - 2026 Edition: Size, Share, Trends and Forecast to 2030 Featuring ABBYY", "routine.market_research"),
    ("Trends & Strategies Shaping the $5.68 Billion AI Image Recognition Market 2026-2031 Featuring Google", "routine.market_research"),
])
def test_commentary_and_wraps_leave_the_event_list(title, rule):
    c = classify_source(title, "Yahoo", AGG)
    assert (c.kind, c.rule) == ("document", rule), c.note


@pytest.mark.parametrize("title", [
    # gerçek gelişme + yorum kuyruğu: olay olarak kalmalı (kuru denemede bulundu)
    "Nvidia Is Reportedly Set To Miss Today's Deadline for a Key Financial Filing. Here's What That Means",
    "Nvidia Is Plunging on Expected Delay of 10-Q Filing. Experts Weigh in on Why.",
    # sıradan şirket haberleri
    "Three Defendants Charged by DOJ With Conspiring to Divert Nvidia Technology to China",
    "Amazon.com, Inc. Announces Pricing of $13 Billion 0.75% Convertible Senior Notes",
    "Megaspeed Made $13 Billion Worth of Deals With Nvidia for AI-Related Hardware: Report",
    "Nvidia to double Israeli workforce in run-up to 2030 ambition",
    "Stocks, Nvidia fall after Fed raises interest rates",
])
def test_real_developments_stay_events(title):
    assert classify_source(title, "Yahoo", AGG).kind == "event"


def test_commentary_rules_only_apply_to_aggregated_news():
    # şirket duyurusu/resmî kaynak hiçbir zaman commentary değildir
    assert classify_source("Opinion: Microsoft Is 19% Below Its High", "Microsoft", "company_pr").rule != "commentary.opinion_label"


def test_unclassified_amount_is_capped_and_explained():
    title = "Jensen Huang’s Nvidia Stake Has Lost $81 Billion Since October"
    c = classify_title(title)
    assert c.event_type == "" and "finansal büyüklük en çok 0.5" in c.note
    assert provisional_inputs_for_title("", True, title)["financial_magnitude"] == UNCLASSIFIED_MAGNITUDE_CAP
    # tür belirliyse tutar tam sayılır
    assert provisional_inputs_for_title("m_and_a", True, "Acme to acquire Widgetco for $20 billion")["financial_magnitude"] == 0.9
    # küçük tutar sınırın altında: not eklenmez
    assert "en çok" not in classify_title("Acme gets $5 million grant").note


@pytest.mark.parametrize("title,etype", [
    ("US indicts Megaspeed-linked executive in US$2.5 billion Nvidia chip-smuggling case", "legal_regulatory"),
    ("Nvidia Stock Slips as DOJ Expands $2.5 Billion Chip Diversion Case", "legal_regulatory"),
    ("Advanced Micro Devices (AMD) Lands $8.2 Billion AI Deal With Fei Fei Li Startup", "partnership_deal"),
])
def test_real_events_found_in_dry_run_get_a_type_so_amount_counts(title, etype):
    c = classify_title(title)
    assert c.event_type == etype, c.note
    assert provisional_inputs_for_title(c.event_type, True, title)["financial_magnitude"] > UNCLASSIFIED_MAGNITUDE_CAP


def test_deal_won_needs_an_amount():
    assert classify_title("Startup wins deal of the day").rule != "content.deal_won"
