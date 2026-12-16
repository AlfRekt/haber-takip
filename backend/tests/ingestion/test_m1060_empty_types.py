"""M10.60: türü boş kalan canlı olaylar için ölçüme dayalı kurallar (docs/review/m1060_empty_types.md).

Olumlu örnekler gerçek DB'de türü boş kalan başlık kalıplarıdır; olumsuz örnekler kuralın dokunmaması gereken başlıklardır.
Yalnız sınıflandırma denenir."""
import pytest

from app.ingestion.classify import classify_source

AGG = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("Where Will Nvidia Stock Be in 5 Years?", "commentary.question_title"),
    ("Microsoft Is Down 8% in a Year. Is It Time to Sell, or Load Up?", "commentary.question_title"),
    ("Microsoft Stocks Fall 2.9% as OpenAI Revenue Report Clouds Its 27% Stake", "commentary.stock_price_move"),
    ("Indian IT stocks rally over 4% as Nvidia concerns trigger global fund rotation", "commentary.stock_price_move"),
    ("LMT Stock In Focus: Lockheed Martin CEO Says US Defense Needs A Tech Makeover", "commentary.stock_in_focus"),
    ("Nvidia Stock Faces Export Probe And AI Project Funding Risks", "commentary.stock_in_focus"),
    ("Nvidia: Evercore cuts price target on rising neocloud financing risks", "commentary.analyst_action"),
    ("JPMorgan adds Microsoft to focus list, calls selloff concerns overblown", "commentary.analyst_action"),
    ("Jensen Huang Is Nvidia's Biggest Weakness and Greatest Strength, Deepwater Analysts Say", "commentary.analyst_says"),
    ("Broadcom Is 'a Net Beneficiary' of Any Nvidia Trouble, per an Analyst.", "commentary.analyst_says"),
    ("S&P 500 Today: NVIDIA-Backed Data Center Delay Rattles Markets", "roundup.market_wrap"),
    ("Nebius Sinks 7% as Nvidia Flags Neocloud Financing Delays: Cramer Says 'The Winnowing Out Is Beginning'", "commentary.pundit"),
])
def test_empty_type_aggregated_titles_become_documents(title, rule):
    c = classify_source(title, "Yahoo", AGG)
    assert (c.kind, c.rule) == ("document", rule)


@pytest.mark.parametrize("title,event_type", [
    # içerik kuralı tür veriyorsa yedek yorum kuralları uygulanmaz: dolu tür değişmez
    ("TSMC Stocks Slide 2.62% as China Curbs and Nvidia Scrutiny Rattle Chips", "export_control"),
    ("Tigress Financial Raises Its Microsoft Target to $710. Is It Still Too Low?", "investment"),
])
def test_fallback_rules_never_override_a_content_type(title, event_type):
    c = classify_source(title, "Yahoo", AGG)
    assert (c.event_type, c.kind) == (event_type, "event")


@pytest.mark.parametrize("title,stype", [
    ("Can Jensen Huang survive as Nvidia CEO?", "news"),  # yedek kurallar yalnız news_aggregated
    ("Microsoft Defends AI Spending as Revenue Climbs 18% and Shareholders Reject Proposals", AGG),  # hisse sözcüğü yok
    ("Nvidia Board Sued Over Jensen Huang's Return as Investor Says CEO's 'Word Is Now in Question'", AGG),  # 'investor says' yetmez
    ("Microsoft restores Azure Storage after multi-region outage", AGG),
    # M7.2/M7.5 kararları: fiyat hareketini açıklayan why/how ve sektör hisse haberleri olay kalır (kurula soruldu)
    ("Why Nvidia Stock Just Dropped Again", AGG),
    ("Why Is Advanced Micro Devices Stock Rallying Today?", AGG),
    ("Nvidia, other AI stocks recover more of their losses", AGG),
    ("Will DEMO Acme buy Widgetco?", AGG),
    ("Is DEMO Acme under investigation?", AGG),
])
def test_fallback_rules_negative(title, stype):
    c = classify_source(title, "Yahoo", stype)
    assert c.kind == "event" and c.event_type == ""


@pytest.mark.parametrize("title,rule", [
    ("Jensen Huang left many questions unanswered when lawmakers queried Nvidia CEO", "content.congress_hearing"),
    ("US lawmakers say Nvidia's top lawyer contradicted Jensen Huang", "content.congress_hearing"),
    ("'I Have Nothing to Hide': Lutnick Fires Back at Senators Probing Nvidia Chip Exports", "content.congress_hearing"),
    ("Apple HomeView available today", "content.product_available"),
    ("NVIDIA RTX Spark Compact Desktops Out Now", "content.product_available"),
    ("Introducing Lyria 4 in Google Flow Music", "content.product_available"),
])
def test_new_content_rules(title, rule):
    c = classify_source(title, "Company", "company_pr")
    assert (c.kind, c.rule) == ("event", rule)


@pytest.mark.parametrize("title", [
    "Meet the 2026 App Store Award finalists",  # 'meet the new' değil
    "Gemini 4 Argon comes to the Gemini app.",  # M3.2 tablosu: 'comes to' tek başına yetmez
    "Trump comes to Davos with a message for investors",  # ürün yüzeyi yok
    "Lawmakers describe 'willful blindness' by Nvidia's Huang about national security",  # sorgu fiili yok
    "Probing the limits of AI reasoning with new benchmarks",  # Kongre yok
])
def test_new_content_rules_negative(title):
    c = classify_source(title, "Company", "company_pr")
    assert c.event_type == ""
