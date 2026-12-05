"""M10.19: iddia düzeyi metin kontrolü — ifadedeki sayı ve adlar YALNIZ atıf yapılan kaynağın saklanan metninde
(başlık / izinli kısa özet / yayıncı / yayıncı iddiası) aranır. Ağsız."""
from datetime import datetime
from types import SimpleNamespace as NS

from app.analysis import service
from app.analysis.mock import MockProvider
from app.claim_verification import CAVEAT_TEXT, claim_status, source_texts
from app.models import Event, SourceArticle

T = datetime(2026, 10, 10, 12, 0)


def ref(r, title, publisher, excerpt=None, sid=0):
    return NS(ref=r, source_id=sid, title=title, publisher=publisher, excerpt=excerpt, published_at="2026-10-10T12:00:00",
              source_type="news", contradicts=False)


def src(publisher):
    return NS(publisher=publisher, source_type="news", wire_origin=None, contradicts=False, title=f"{publisher} h",
              attached_by_rule=False, claim=None)


REFS = [ref("S1", "Micron to invest $15 billion in Idaho plant", "Reuters"),
        ref("S2", "Chip stocks rally", "AP", excerpt="Shares of Nvidia rose 4.5% on Tuesday.")]
BY_REF = {"S1": src("Reuters"), "S2": src("AP")}
TEXTS = source_texts(REFS, BY_REF)


def check(text, refs):
    return claim_status(refs, BY_REF, False, text, TEXTS, ("Micron Technology",))


def test_numbers_and_names_in_cited_title_are_consistent_but_not_proof():
    c = check("Reuters'a göre Micron, Idaho'da 15 milyar dolarlık yatırım yapacak.", ["S1"])
    assert c.text_check == "consistent" and c.status == "single_source" and c.text_basis == "title"
    assert c.reason.endswith(CAVEAT_TEXT) and "kanıtlamaz" in c.reason


def test_number_only_in_another_source_downgrades_to_unverified():
    c = check("Nvidia hisseleri %4,5 yükseldi.", ["S1"])  # %4,5 yalnız S2'nin özetinde; ifade S1'e atıf yapıyor
    assert c.text_check == "numbers_missing" and c.status == "unverified" and "45" in c.missing
    assert "Kaynak kuralına göre durum: single_source" in c.reason
    ok = check("Nvidia hisseleri %4,5 yükseldi.", ["S2"])  # doğru atıf: özette geçiyor
    assert ok.text_check == "consistent" and ok.status == "single_source" and ok.text_basis == "title_excerpt"


def test_missing_name_is_a_warning_only():
    c = check("Kaynağa göre Samsung da yatırım yapıyor.", ["S1"])
    assert c.text_check == "names_missing" and c.status == "single_source" and "Samsung" in c.missing and "Uyarı" in c.reason


def test_event_metadata_names_and_exonyms_are_not_flagged():
    c = check("Yatırım Micron Technology tarafından ABD'de yapılıyor.", ["S1"])
    assert c.missing == ["ABD"]  # şirket adı olay üst verisi: işaretlenmez; başlıkta ABD/US geçmediği için ABD uyarıdır
    refs = [ref("S1", "Micron to build plant in the United States", "Reuters")]
    ok = claim_status(["S1"], BY_REF, False, "Micron ABD'de fabrika kuracak.", source_texts(refs, BY_REF))
    assert ok.text_check == "consistent"  # Türkçe ülke adı İngilizce karşılığıyla eşleşir


def test_no_stored_text_and_no_text_given():
    empty = {"S1": ([], False)}
    c = claim_status(["S1"], BY_REF, False, "Herhangi bir ifade 99 milyar.", empty)
    assert c.text_check == "no_text" and c.status == "single_source" and "yapılamadı" in c.reason
    assert claim_status(["S1"], BY_REF, False).text_check == "not_run"  # metin verilmezse kontrol çalışmaz (M10.18 davranışı)


def test_live_publisher_claim_counts_as_cited_text():
    by_ref = {"S1": NS(**{**vars(src("Reuters")), "claim": "Deal valued at 3.2 billion dollars"})}
    texts = source_texts([ref("S1", "Deal announced", "Reuters")], by_ref)
    assert claim_status(["S1"], by_ref, False, "Anlaşma 3,2 milyar dolar.", texts).text_check == "consistent"


def test_service_attaches_text_check_to_mock_analysis(session_factory):
    with session_factory() as db:
        e = Event(slug="tc1", title="NVIDIA unveils new RTX chip", summary="x", category="us_tech", event_type="product_tech",
                  event_date=T, published_at=T, companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="",
                  market_impact="", kind="event", verification_status="single_source")
        e.sources.append(SourceArticle(url="https://x.example/tc", title="NVIDIA unveils new RTX chip", publisher="NVIDIA Newsroom",
                                       published_at=T, ingested_at=T, source_type="company_pr", provider="official_rss"))
        db.add(e)
        db.commit()
        a = service.generate(db, e.id, MockProvider())
    items = [*a.content.facts, *a.content.source_claims]
    assert items and all(i.verification.text_check in {"consistent", "names_missing", "numbers_missing"} for i in items)
    # mock yalnız başlık ve yayıncıdan yazar: uyumsuz sayı yoktur
    assert all(i.verification.text_check != "numbers_missing" for i in items)


def test_m1021_kongre_matches_congress_in_sources():
    """M10.21: #151 tahmini 'ABD Kongresi' yüzünden düşmüştü; kaynaklarda 'US Congress' geçiyordu."""
    from app.analysis.guards import Corpus, ungrounded_terms
    assert ungrounded_terms("Şirket yöneticisi ABD Kongresi önünde ifade verecek.", Corpus.build(["Nvidia boss faces US Congress grilling"])) == []
    assert ungrounded_terms("Şirket Kongre'nin sorularını yanıtlayacak.", Corpus.build(["Strengthens Export Controls Before Congressional Grilling"])) == []
    assert ungrounded_terms("Bu, Kongre'nin incelemesi demek.", Corpus.build(["Lawmakers question Nvidia"])) == ["Kongre"]  # kaynakta yoksa yine işaretlenir
