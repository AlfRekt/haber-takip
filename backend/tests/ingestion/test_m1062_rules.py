"""M10.62: türü boş olaylar için blog kanalı, piyasa özeti ve analist notu kuralları (docs/review/m1062_rules.md).
Olumlu örnekler M10.61 kör etiketinde `not_event` olan gerçek DB başlıklarıdır. Yalnız sınıflandırma denenir."""
import pytest

from app.ingestion.classify import classify_source

AGG, PR = "news_aggregated", "company_pr"


@pytest.mark.parametrize("title,url", [
    ("Look back at your year with YouTube Recap", "https://blog.google/products-and-platforms/products/youtube/recap/"),
    ("NVIDIA's Gilad Shainer: The Network Connects Racks of Servers Into 'One Computer'",
     "https://blogs.nvidia.com/blog/gtc-washington-shainer/"),
    ("As AI agents take on more work, Microsoft makes Windows more secure", "https://blogs.windows.com/windowsexperience/2026/x/"),
    ("AI safety can't wait. That's why today we're calling for action on five fronts", "https://www.linkedin.com/feed/update/urn:li:a"),
    ("A philosopher's take on AI: Responsibility must rest in human hands",
     "https://news.microsoft.com/source/emea/features/a-philosophers-take/"),
    ("Making AI smarter, more efficient and more reliable: New research from Microsoft",
     "https://www.microsoft.com/en-us/research/event/neurips-2026/"),
])
def test_company_blog_becomes_document(title, url):
    c = classify_source(title, "Google blog", PR, url)
    assert (c.event_type, c.kind, c.rule) == ("commentary", "document", "commentary.company_blog")


@pytest.mark.parametrize("title,url,stype", [
    # basın bülteni kanalları blog sayılmaz (türsüz kalsa bile olay kalır)
    ("NVIDIA Expands Commitments With Supply Chain Partners", "https://nvidianews.nvidia.com/news/nvidia-expands", PR),
    ("Microsoft announces quarterly dividend", "https://news.microsoft.com/source/2026/12/02/microsoft-announces/", PR),
    ("MAI Transcribe 2.5: Microsoft's new AI model turns speech into text", "https://microsoft.ai/news/mai-transcribe-2-5/", PR),
    ("Apple Music introduces Selfie Sing", "https://www.apple.com/newsroom/2026/12/apple-music/", PR),
    # blog kanalında bülten/ürün sözcüğü taşıyan başlık olay kalır
    ("NVIDIA Announces Model Risk Bench to Help Identify Safety Risks", "https://blogs.nvidia.com/blog/model-risk-bench/", PR),
    ("Nano Banana 3 comes to Google Pics, bringing layer-based editing", "https://blog.google/products-and-platforms/x/", PR),
    ("Today we are announcing our biggest bet yet on our own silicon.", "https://www.linkedin.com/feed/update/urn:li:b", PR),
    ("NVIDIA and AWS Bring Vera Rubin to General Availability on Amazon EC2", "https://blogs.nvidia.com/blog/aws-vera-rubin/", PR),
    ("Microsoft to expand Maia chip for the AI era", "https://blogs.microsoft.com/blog/2026/10/12/maia/", PR),
    # URL yoksa (birleşmiş olay) veya kaynak company_pr değilse kural uygulanmaz
    ("How the workday changed in a year of AI", None, PR),
    ("How the workday changed in a year of AI", "https://blogs.microsoft.com/blog/x/", "regulator"),
])
def test_company_blog_negative(title, url, stype):
    c = classify_source(title, "Microsoft Source", stype, url)
    assert (c.event_type, c.kind) == ("", "event")


@pytest.mark.parametrize("title,event_type", [
    # içerik kuralı tür veriyorsa blog kanalı türü değiştirmez (son 30 günün bültenleri)
    ("NVIDIA RTX Spark Compact Desktops Out Now", "product_tech"),
    ("Introducing Gemini 4 Live and Gemini 4 Live Translate", "product_tech"),
    ("NVIDIA Local AI Systems Give America Private, Secure Access to Open Source Models", "product_tech"),
])
def test_company_blog_never_overrides_content_type(title, event_type):
    c = classify_source(title, "NVIDIA Newsroom", PR, "https://blogs.nvidia.com/blog/x/")
    assert (c.event_type, c.kind) == (event_type, "event")


@pytest.mark.parametrize("title,rule", [
    ("MORNING BID EUROPE-Nvidia's China pullback clouds Oracle's AI cheer", "roundup.wire_column"),
    ("GLOBAL MARKETS-Stocks fall before Nvidia earnings, Fed meeting", "roundup.wire_column"),
    ("Asia stocks bounce, eyes on central banks and Nvidia", "roundup.wire_column"),
    ("US Equity Investors to Focus on Oracle, Micron Technology's Earnings", "roundup.wire_column"),
    ("Update: Nasdaq Snaps 3-Day Rally as Nvidia Retreats; Dow Extends Winning Streak", "roundup.multi_index"),
    ("Advanced Micro Devices (AMD): Why BofA Kept Its Buy After a Cut", "commentary.analyst_rating"),
    ("Bank of America aggressively revamps Nvidia stock target for 2027", "commentary.analyst_rating"),
    ("Why Goldman's tone on Nvidia just shifted after Jensen's hearing", "commentary.bank_view"),
])
def test_wrap_and_analyst_rules(title, rule):
    c = classify_source(title, "Yahoo", AGG)
    assert (c.kind, c.rule) == ("document", rule)


@pytest.mark.parametrize("title", [
    "Nasdaq to delist Acme after filing delay",  # tek endeks adı (iki kez değil)
    "Nasdaq-listed Acme moves to Nasdaq Global Select",  # aynı endeks iki kez
    "Goldman Sachs to cut 3,000 jobs",  # banka adı var, görüş/not sözcüğü yok -> layoff türü
    "Morgan Stanley fined by SEC over record keeping",  # banka + dava: olay
    "Why Advanced Micro Devices Stock Is Down Today",  # M7.2/M7.5: olay kalır
    "Nvidia, other AI stocks recover more of their losses",  # M7.5: sektör hisseleri olay kalır
    "Global markets regulator warns on AI trading",  # 'GLOBAL MARKETS-' köşe adı değil
])
def test_wrap_and_analyst_negative(title):
    c = classify_source(title, "Yahoo", AGG)
    assert c.kind == "event"


def test_official_rss_ingest_applies_blog_rule():
    """Toplama anında da aynı kural (yeniden sınıflandırma ile tutarlı): blog yazısı belge, bülten sözcüklü yazı olay."""
    from app.ingestion.official_rss import FEEDS, OfficialRssAdapter

    from .helpers import NOW, client
    from .test_official_rss import WINDOW, handler_for, item, rss
    feed = next(f for f in FEEDS if f.url == "https://blog.google/rss/")
    body = rss(item(title="6 tips to stay safe online", link="https://blog.google/products/ads-commerce/tips/")
               + item(title="Google announces new Pixel chip", link="https://blog.google/products/pixel/chip/"))
    a = OfficialRssAdapter(True, {"generic": client(handler_for({feed.url: body}), max_retries=0)[0]}, feeds=[feed], now=lambda: NOW)
    got = {c.title: (c.kind, c.event_type) for c in map(a.normalize, a.fetch(WINDOW))}
    assert got["6 tips to stay safe online"] == ("document", "commentary")
    assert got["Google announces new Pixel chip"] == ("event", "product_tech")


def test_board_kept_blog_urls_stay_events():
    """Kurul kararı (2026-12-17): 9 blog yazısı olay kalır; aynı kanalın başka yazısı yine belge olur."""
    from app.ingestion.classify import KEEP_AS_EVENT_URLS
    assert len(KEEP_AS_EVENT_URLS) == 9
    kept = "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/"
    c = classify_source("Gemini Decision 2: A frontier decision model", "Google blog", PR, kept)
    assert (c.event_type, c.kind) == ("", "event")
    c = classify_source("Gemini Decision 2: A frontier decision model", "Google blog", PR, kept + "other/")
    assert c.rule == "commentary.company_blog"


def test_reclassify_keeps_board_excluded_blog_event(session_factory):
    """`reclassify` sonraki çalıştırmalarda da hariç tutulan olayı belgeye çevirmez (URL tek kaynaktan gelir)."""
    from datetime import datetime

    from app.ingestion.reclassify import reclassify
    from app.models import Event, SourceArticle
    kept = "https://blogs.nvidia.com/blog/us-quantum-groq-3-lpx-error-correction/"
    T = datetime(2026, 12, 1)
    title = "NVIDIA Strengthens US Quantum Leadership With Groq 3 LPX Breakthrough"
    with session_factory() as db:
        for i, url in enumerate((kept, "https://blogs.nvidia.com/blog/other-feature/")):
            e = Event(slug=f"m1062-{i}", title=title, summary=title, category="us_tech", event_type="", event_date=T,
                      published_at=T, companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="",
                      market_impact="", kind="event", is_demo=False, verification_status="single_source")
            e.sources.append(SourceArticle(url=url, publisher="NVIDIA Newsroom", title=title, source_type=PR,
                                           provider="official_rss", published_at=T, ingested_at=T, is_demo=False))
            db.add(e)
        db.commit()
        changed = [(c.event_id, c.after) for c in reclassify(db, type_changes_only=True)]
        other = db.query(Event).filter_by(slug="m1062-1").one().id
        assert changed == [(other, ("commentary", "document"))]  # hariç tutulan URL'li olay listede yok


def test_new_rules_never_override_a_content_type():
    c = classify_source("Nvidia stock target cut at Citi on stricter U.S. export control", "Yahoo", AGG)
    assert (c.event_type, c.kind) == ("export_control", "event")
