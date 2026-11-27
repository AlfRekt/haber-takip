"""M3.2: genişletilmiş sınıflandırma (yanlış pozitif azaltma), puan≠kategori, kaynak ailesi önerileri, bağımsızlık."""
from datetime import datetime, timedelta
from types import SimpleNamespace as S

import pytest
from sqlalchemy import select

from app.grouping import ArticleCandidate, EventProfile, match, source_family
from app.grouping_service import apply_grouping, generate_suggestions
from app.ingestion.classify import TOPIC_LABELS, classify_title, topic_for
from app.ingestion.watchlist import amount_usd, magnitude_from_amount, provisional_inputs_for_title
from app.models import Event, MergeSuggestion
from app.scoring import score
from app.verification import verify

# ---- GERÇEK başlıklar (2026-10-13 canlı akışlardan) ve beklenen sonuçlar ----
REAL = [
    ("SEC Proposes Expanding Securities Eligible for Cross Trading by Registered Funds", "legal_regulatory", "event"),
    ("SEC Seeks Final Judgment Against Former Western Asset Co-CIO Ken Leech in Cherry Picking Case", "legal_regulatory", "event"),
    ("SEC to Host Virtual National Compliance Outreach Seminar for Investment Companies and Investment Advisers", "scheduled_event", "document"),
    ("SEC Coordinates with Global Financial Regulators to Raise Fraud Awareness During World Investor Week", "", "event"),
    ("SEC Proposal Would Address How Investment Advisers and Funds Can Custody Crypto Assets Under the Federal Securities Laws", "legal_regulatory", "event"),
    ("Federal Reserve Board announces enforcement action against American Express Company to address, among other things", "legal_regulatory", "event"),
    ("Federal Reserve Board issues enforcement action with Ontario Bancorporation, Inc.", "legal_regulatory", "event"),
    ("Federal Reserve Board announces termination of enforcement action with SNB Bancshares and Bank of Eu", "legal_regulatory", "event"),
    ("Minutes of the Federal Open Market Committee, September 15-16, 2026", "macro_policy", "event"),
    ("Federal Reserve issues FOMC statement", "macro_policy", "event"),
    ("Federal Reserve Board and Federal Open Market Committee release economic projections from the September meeting", "macro_policy", "event"),
    ("AMD to Acquire World Labs to Advance the Future of AI Compute", "m_and_a", "event"),
    ("AMD to Report Fiscal Third Quarter 2026 Financial Results", "scheduled_event", "document"),
    ("Introducing AMD Helion, Agentic AI Compute at Rack Scale", "product_tech", "event"),
    ("Apple unveils the new Apple TV 4K, supercharged by Siri AI", "product_tech", "event"),
    ("Introducing Apple Home Collection, a new lineup of smart home accessories", "product_tech", "event"),
    ("Apple announces the next generation of HomePod mini", "product_tech", "event"),
    ("Meet Apple HomeView, a new way to enjoy entertainment and manage the home", "", "event"),
    ("App Store Indie Games Week kicks off today", "", "event"),
    ("Gemini 4 Argon comes to the Gemini app.", "", "event"),
    ("Gemini 4 Argon is now available for developers.", "product_tech", "event"),
    ("Developing Gemini 4 Argon responsibly and safely", "", "event"),
    ("New on Google Play: More ways to create, discover, and play", "", "event"),
    ("Introducing Microsoft’s latest custom chip: Maia 300", "product_tech", "event"),
    ("Microsoft to expand Maia chip for the AI era", "", "event"),
    ("Simulating student learning for better AI tutoring", "", "event"),
    ("NVIDIA and Cisco Introduce New Pluggable Optics Form Factor to Scale AI", "product_tech", "event"),
    ("NVIDIA Lands in Europe for GTC Berlin", "", "event"),
    ("OCP Global Summit: Amid Ecosystem Adoption, NVIDIA Opens Vera Rubin Architecture", "", "event"),
    ("From Earth to Orbit, France’s Ecosystem Delivers Agentic Computing at Scale With NVIDIA", "", "event"),
    ("All Systems Go: Global PC App Ecosystem Ready for NVIDIA RTX Spark", "", "event"),
]


@pytest.mark.parametrize("title,etype,kind", REAL)
def test_real_titles_classified_conservatively(title, etype, kind):
    c = classify_title(title)
    assert (c.event_type, c.kind) == (etype, kind), c


def test_every_result_has_a_recorded_reason_including_unclassified():
    for title, etype, _ in REAL:
        c = classify_title(title)
        assert c.reason and c.rule and ": " in c.note
        if not etype:
            assert c.rule == "unclassified" and ("genel kelime" in c.reason or "hiçbir kural" in c.reason or "belirsiz" in c.reason)


# ---- yanlış pozitif azaltma ----
@pytest.mark.parametrize("title", [
    "Company X announces new partnership",        # tek genel sinyal: fiil + 'partnership' var ama ayrıca 'new' -> ortaklık kuralı İKİ sinyal ister (fiil+isim) → atanır; aşağıda test edilir
])
def test_partnership_requires_verb_and_noun_pair(title):
    assert classify_title(title).event_type == "partnership_deal"


@pytest.mark.parametrize("title", [
    "Partnership opportunities in Europe",              # yalnızca isim
    "The new platform is great",                        # yalnızca genel isim
    "Company X announces update",                       # yalnızca genel fiil
    "Charges for EV fast chargers rise",                # 'charges' tek başına dava değil (otorite yok)
    "How to launch a podcast",                          # fiil var ama ürün/teknoloji adı yok
    "Layoff-proof careers guide",                       # 'layoff' kalıbı özgül değil (layoffs/lays off)
    "Interest in our new app grows",                    # 'interest' tek başına makro değil
])
def test_single_generic_words_never_assign_an_important_category(title):
    c = classify_title(title)
    assert c.event_type == "" and c.rule == "unclassified"


def test_overlapping_categories_stay_unclassified_with_candidates_in_reason():
    c = classify_title("Company X acquires Y and announces partnership with Z")  # m_and_a + partnership_deal
    assert c.event_type == "" and set(c.candidates) == {"m_and_a", "partnership_deal"} and "çakışıyor" in c.reason


def test_generic_announces_needs_a_specific_product_name():
    assert classify_title("Company X announces partnership with Y to build data centers").event_type == "partnership_deal"
    assert classify_title("Company X announces new platform for cloud services").event_type == ""
    assert classify_title("Apple announces the next generation of HomePod mini").event_type == "product_tech"


def test_routine_notices_are_documents_not_events_and_win_over_content():
    for t in ["AMD to Report Fiscal Third Quarter 2026 Financial Results", "Company X to host conference call on acquisition",
              "Join our webcast on the new chip", "Federal Reserve Board announces open meeting on capital rules"]:
        c = classify_title(t)
        assert (c.event_type, c.kind) == ("scheduled_event", "document"), t
    assert topic_for("scheduled_event") == "routine_calendar"


def test_open_market_committee_is_not_mistaken_for_an_open_meeting():
    assert classify_title("Federal Open Market Committee releases projections from the meeting").event_type == "macro_policy"


def test_all_requested_categories_exist_with_turkish_labels():
    assert {"financial_results", "product_tech", "m_and_a_investment", "partnership_deal", "legal_regulatory",
            "restructuring_ops", "macro_policy", "routine_calendar", "unclassified"} <= set(TOPIC_LABELS)
    assert TOPIC_LABELS["financial_results"] == "Finansal sonuçlar" and TOPIC_LABELS["unclassified"] == "Sınıflandırılmamış"
    assert topic_for("") == "unclassified" and topic_for("other_8k") == "unclassified" and topic_for("earnings") == "financial_results"
    assert topic_for("investment") == "m_and_a_investment" and topic_for("restructuring") == "restructuring_ops"


@pytest.mark.parametrize("title,etype", [
    ("Company X reports third quarter fiscal 2027 financial results", "earnings"),
    ("Company X invests $2 billion in Y", "investment"),
    ("Company X lays off 500 employees", "restructuring"),
    ("Company X recalls 10,000 vehicles", "restructuring"),
    ("Company X appoints Jane Doe as chief executive officer", "management_change"),
    ("Company X declares quarterly dividend", "dividend"),
    ("SEC charges Company X with fraud", "legal_regulatory"),
    ("Company X settles antitrust case", "legal_regulatory"),
])
def test_other_categories_have_specific_rules(title, etype):
    assert classify_title(title).event_type == etype


# ---- önem puanı KATEGORİYE eşit değil ----
def _score(event_type, watched, title):
    return score(provisional_inputs_for_title(event_type, watched, title))[0]


def test_amount_is_parsed_only_when_explicit_and_never_invented():
    assert amount_usd("invests $2 billion") == 2e9 and amount_usd("deal worth 500 million") == 5e8
    assert amount_usd("invests heavily") is None and magnitude_from_amount(None) == 0.2
    assert amount_usd("$1,200 million and $3 billion") == 3e9


def test_same_category_different_amount_or_company_gives_different_scores():
    small = _score("investment", True, "Company X invests $50 million in Y")
    big = _score("investment", True, "Company X invests $15 billion in Y")
    none = _score("investment", True, "Company X invests in Y")
    unwatched = _score("investment", False, "Company X invests $15 billion in Y")
    assert big > small > none and big > unwatched  # kategori aynı, puanlar farklı
    assert _score("m_and_a", True, "A to acquire B") != _score("m_and_a", True, "A to acquire B for $20 billion")


def test_score_is_not_a_function_of_category_alone():
    cats = ["earnings", "m_and_a", "partnership_deal", "management_change", "restructuring"]
    same_title = "Company X announcement"
    scores = {c: _score(c, True, same_title) for c in cats}
    # düzenleyici/yayılım ön değeri olmayan kategoriler aynı başlık+varlıkla AYNI puanı alır: kategori puanı belirlemez
    assert len(set(scores.values())) == 1
    # ön değeri olan kategoriler (ürün, hukuk, makro) yalnızca KÜÇÜK fark alır; bir tutar bilgisi bundan çok daha fazlasını değiştirir
    prior_gap = max(_score(c, True, same_title) for c in ("product_tech", "legal_regulatory", "macro_policy")) - scores["earnings"]
    amount_gap = _score("earnings", True, "Company X announcement $20 billion") - scores["earnings"]
    assert 0 < prior_gap < amount_gap


def test_routine_announcements_get_no_importance_score_in_the_pipeline(db):
    from app.ingestion.official_rss import FEEDS, OfficialRssAdapter
    import httpx
    from tests.ingestion.helpers import NOW, client
    feed = next(f for f in FEEDS if f.key == "amd_ir")
    xml = ('<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'
           '<item><title>AMD to Report Fiscal Third Quarter 2026 Financial Results</title><link>https://ir.amd.com/n/1300</link>'
           '<pubDate>Tue, 06 Oct 26 16:15:00 -0400</pubDate><guid>1300</guid></item>'
           '<item><title>AMD to Acquire World Labs for $2 billion</title><link>https://ir.amd.com/n/1299</link>'
           '<pubDate>Mon, 28 Sep 26 16:05:00 -0400</pubDate><guid>1299</guid></item></channel></rss>')
    a = OfficialRssAdapter(True, {"generic": client(lambda r: httpx.Response(200, text=xml), max_retries=0)[0]}, feeds=[feed], now=lambda: NOW)
    from app.ingestion.base import Window
    cands = {r.payload["guid"]: a.normalize(r) for r in a.fetch(Window(NOW - timedelta(days=60), NOW))}
    routine, deal = cands["1300"], cands["1299"]
    assert routine.kind == "document" and routine.score_inputs == {} and routine.event_type == "scheduled_event"
    assert deal.kind == "event" and deal.event_type == "m_and_a" and score(deal.score_inputs)[0] > 0
    assert deal.classification_note.startswith("content.m_and_a:") and routine.classification_note.startswith("routine.")


# ---- kaynak ailesi: öneri, otomatik birleştirme YOK ----
T0 = datetime(2026, 10, 13, 12, 0)


def _event(**kw):
    base = dict(key=1, title="AMD to Acquire World Labs to Advance the Future of AI Compute", event_type="m_and_a", event_date=T0,
                companies=("Advanced Micro Devices, Inc.",), text="x", source_types=("company_pr",))
    base.update(kw)
    return EventProfile(**base)


def _news(**kw):
    base = dict(url="https://n.example/amd", publisher="Haber Sitesi", title="AMD to acquire World Labs to advance AI compute",
                published_at=T0 + timedelta(hours=3), source_type="news", event_type="m_and_a", companies=("Advanced Micro Devices, Inc.",))
    base.update(kw)
    return ArticleCandidate(**base)


def test_families():
    assert {source_family(s) for s in ("company_pr",)} == {"company"}
    assert source_family("news") == source_family("news_aggregated") == source_family("wire") == "news"
    assert source_family("regulator") == source_family("primary_filing") == "official"


def test_company_release_and_independent_news_get_a_suggestion_never_a_merge():
    r = match(_news(), _event())
    assert r.decision == "uncertain" and any("ÖNERİSİ" in x for x in r.reasons)  # aynı tür, aynı şirket, aynı tarih, özdeş başlık bile BİRLEŞMEDİ


def test_cross_family_without_similarity_or_in_other_window_is_separate():
    assert match(_news(title="Completely different headline about X"), _event()).decision == "separate"
    assert match(_news(published_at=T0 + timedelta(days=9)), _event()).decision == "separate"
    assert match(_news(companies=("Başka Şirket",)), _event()).decision == "separate"


def test_same_family_behavior_is_unchanged():
    same = _news(source_type="company_pr")
    assert match(same, _event()).decision == "merge"


def test_unknown_type_news_still_gets_suggestion_when_cross_family():
    r = match(_news(event_type=""), _event())
    assert r.decision == "uncertain"


def test_pipeline_creates_separate_records_and_a_suggestion_and_keeps_everything(db):
    base = dict(title="AMD to Acquire World Labs to Advance the Future of AI Compute", published_at=T0,
                companies=("Advanced Micro Devices, Inc.",), event_type="m_and_a", category="us_tech")
    apply_grouping(db, [ArticleCandidate(url="https://ir.amd.com/n/1", publisher="AMD IR", source_type="company_pr", **base)])
    ((_, out),) = apply_grouping(db, [ArticleCandidate(url="https://news.example/amd", publisher="Haber", source_type="news",
                                                      **{**base, "published_at": T0 + timedelta(hours=2)})])
    assert out.action == "new_event_uncertain"
    evs = [e for e in db.scalars(select(Event)) if "Advanced Micro Devices, Inc." in e.companies]
    assert len(evs) == 2 and all(len(e.sources) == 1 for e in evs)  # iki kaynak kaydı da AYRI olay olarak korundu
    assert {e.sources[0].source_type for e in evs} == {"company_pr", "news"}
    assert len(db.scalars(select(MergeSuggestion)).all()) == 1


def test_generate_suggestions_over_existing_events_is_idempotent_and_changes_nothing_else(db):
    base = dict(published_at=T0, companies=("Advanced Micro Devices, Inc.",), event_type="m_and_a", category="us_tech")
    # öneri üretmeyen yol: iki olayı doğrudan oluştur (gruplamayı atla), sonra geriye dönük öneri üret
    from app.models import SourceArticle
    for i, (stype, url) in enumerate([("company_pr", "https://ir.amd.com/1"), ("news", "https://n.example/1")]):
        e = Event(slug=f"x{i}", title="AMD to Acquire World Labs", summary="s", category="us_tech", event_type="m_and_a",
                  event_date=T0, published_at=T0, companies=["Advanced Micro Devices, Inc."], why_it_matters="", market_impact="")
        e.sources.append(SourceArticle(url=url, publisher="P", published_at=T0, ingested_at=T0, source_type=stype))
        db.add(e)
    db.commit()
    before = db.scalars(select(Event)).all()
    assert generate_suggestions(db) == 1 and generate_suggestions(db) == 0
    assert len(db.scalars(select(Event)).all()) == len(before) and len(db.scalars(select(MergeSuggestion)).all()) == 1


# ---- bağımsızlık: bilinmiyorsa bağımsız KABUL EDİLMEZ ----
def _src(stype, pub="P", wire=None):
    return S(publisher=pub, source_type=stype, wire_origin=wire, contradicts=False, attached_by_rule=False)


def test_company_statement_plus_one_news_is_not_corroborated():
    v = verify([_src("company_pr", "AMD IR"), _src("news", "Haber A")])
    assert v.status == "single_source" and v.independent_sources == 1 and "bağımsızlık bilinmiyor" in v.reason


def test_company_statement_plus_two_independent_news_is_corroborated_by_the_news_only():
    v = verify([_src("company_pr", "AMD IR"), _src("news", "Haber A"), _src("news", "Haber B")])
    assert v.status == "corroborated" and v.independent_sources == 2


def test_aggregated_news_counts_as_one_source_however_many_publishers():
    v = verify([_src("news_aggregated", "Yahoo"), _src("news_aggregated", "CNBC"), _src("news_aggregated", "Reuters")])
    assert v.status == "single_source" and v.independent_sources == 1 and "bağımsızlığı bilinmiyor" in v.reason
    mixed = verify([_src("news_aggregated", "Yahoo"), _src("news", "The Guardian")])
    assert mixed.status == "corroborated" and mixed.independent_sources == 2  # aggregator(1) + doğrudan yayıncı(1)


def test_primary_document_never_confirms_news_claims_even_with_company_statement():
    v = verify([_src("primary_filing", "SEC"), _src("company_pr", "NVIDIA")])
    assert v.status == "confirmed_by_primary_source" and v.scope == "document"  # kural eşleşmesi yok: belge olayı
    mixed = S(publisher="NVIDIA", source_type="company_pr", wire_origin=None, contradicts=False, attached_by_rule=True)
    v2 = verify([_src("primary_filing", "SEC"), mixed])
    assert v2.status == "single_source" and v2.has_primary_document  # belge, haberin iddialarını doğrulamaz


def test_api_exposes_topic_label_and_classification_note(db, api):
    apply_grouping(db, [ArticleCandidate(url="https://x.example/a", publisher="P", title="AMD to Acquire World Labs", published_at=T0,
                                         source_type="company_pr", event_type="m_and_a", companies=("Advanced Micro Devices, Inc.",),
                                         classification_note="content.m_and_a: özgül satın alma/birleşme ifadesi")])
    ev = [e for e in api.get("/api/events?demo=false").json()][0]
    assert ev["topic"] == "m_and_a_investment" and ev["topic_label"] == "Satın alma ve yatırım"
    d = api.get(f"/api/events/{ev['id']}").json()
    assert d["classification_note"].startswith("content.m_and_a:")
    demo = api.get("/api/events?demo=true").json()[0]
    assert demo["topic_label"] == "Sınıflandırılmamış"  # demo kayıtlar (olay türü bu taksonomide yok) uydurma kategori almaz
