"""M10.3: Alpaca'nın kısa yayıncı özeti (≤280 karakter) YALNIZ yerel modele verilir. Ağsız; veriler kurgusaldır."""
import json

import pytest
from sqlalchemy import select

from app.analysis import prompts, service
from app.analysis.mock import MockProvider
from app.analysis.permissions import PERMISSIONS, local_excerpt_key
from app.analysis.schema import SourceRef
from app.models import Event, EventAnalysisRow, RawRecord, SourceArticle

from .test_analysis import T, mk

EXCERPT = "New export rules require licenses for AI chip sales to data center operators in Brazil, impacting Acme regional sales."


def mk_alpaca(db, excerpt=EXCERPT, ext_id="a-1", with_raw=True, extra_source=False):
    eid = mk(db, slug=f"alp-{ext_id}", title="Acme Faces New U.S. Export Controls", provider="alpaca", stype="news_aggregated")
    s = db.scalar(select(SourceArticle).where(SourceArticle.event_id == eid))
    s.external_id = ext_id
    if with_raw:
        db.add(RawRecord(provider="alpaca", provider_id=ext_id, fetched_at=T, payload={"headline": s.title, "summary_excerpt": excerpt}))
    if extra_source:  # özeti olmayan başka sağlayıcı kaynağı
        event = db.get(Event, eid)  # M10.40: keep a strong reference (the session holds it weakly; GC made this flaky)
        event.sources.append(SourceArticle(url="https://x.example/other", title="Acme export curbs", publisher="Other", published_at=T,
                                                        ingested_at=T, source_type="news", provider="official_rss", external_id="a-1"))
    db.commit()
    return eid


def test_only_alpaca_has_an_excerpt_key_and_never_for_external_providers():
    assert {p for p, perm in PERMISSIONS.items() if perm.local_excerpt_key} == {"alpaca"}
    assert local_excerpt_key("alpaca", external=False) == "summary_excerpt"
    assert local_excerpt_key("alpaca", external=True) is None
    assert local_excerpt_key("finnhub", external=False) is None and local_excerpt_key(None, external=False) is None


def test_prepare_attaches_excerpt_for_local_model_only_to_its_own_source(session_factory):
    with session_factory() as db:
        eid = mk_alpaca(db, extra_source=True)  # diğer kaynağın external_id'si aynı ama sağlayıcısı farklı
        data, *_ = service.prepare(db.get(Event, eid), external=False)
        by_pub = {s.publisher: s.excerpt for s in data.sources}
        assert by_pub == {"Pub0": EXCERPT, "Other": None}


def test_excerpt_is_whitespace_normalised_and_capped(session_factory):
    with session_factory() as db:
        eid = mk_alpaca(db, excerpt="  Line one\n\n  line   two " + "x" * 400)
        (s,) = service.prepare(db.get(Event, eid))[0].sources
        assert s.excerpt.startswith("Line one line two x") and len(s.excerpt) == service.EXCERPT_MAX


@pytest.mark.parametrize("raw", [None, "", "   ", 42])
def test_missing_or_bad_excerpt_leaves_source_title_only(session_factory, raw):
    with session_factory() as db:
        eid = mk_alpaca(db, excerpt=raw)
        (s,) = service.prepare(db.get(Event, eid))[0].sources
        assert s.excerpt is None


def test_no_raw_record_leaves_source_title_only(session_factory):
    with session_factory() as db:
        eid = mk_alpaca(db, with_raw=False)
        (s,) = service.prepare(db.get(Event, eid))[0].sources
        assert s.excerpt is None


def test_excerpt_goes_into_both_model_messages_labelled_and_into_the_guard_corpus(session_factory):
    with session_factory() as db:
        data, *_ = service.prepare(db.get(Event, mk_alpaca(db)))
    for msg in (prompts.build_user_message(data), prompts.build_prediction_message(data)):
        assert f'"summary_excerpt": {json.dumps(EXCERPT)}' in msg
    assert "summary_excerpt" in prompts.SYSTEM and "summary_excerpt" in prompts.PREDICTION_SYSTEM
    corpus = service.build_corpus(data)
    assert "brazil" in corpus.words and "data center operators" in corpus.ref_texts["S1"]
    from app.analysis.guards import ungrounded_terms
    assert ungrounded_terms("Kısıtlama Brezilya pazarındaki satışları etkiler.", corpus) == []  # özette geçen ülke artık dayanaklı


def test_excerpt_changes_the_cache_key_but_titles_only_keys_are_unchanged(session_factory):
    with session_factory() as db:
        data, *_ = service.prepare(db.get(Event, mk_alpaca(db)))
    p = MockProvider()
    no_excerpt = data.__class__(**{**data.__dict__, "sources": tuple(s.model_copy(update={"excerpt": None}) for s in data.sources)})
    assert service.input_hash(data, p) != service.input_hash(no_excerpt, p)
    # özetsiz girdinin anahtarı M10.3 öncesi kodun hesapladığıyla aynıdır (özetsiz kayıtlar gereksiz yere "güncel değil" olmaz)
    import hashlib
    blob = {"event": [no_excerpt.title, no_excerpt.event_type, sorted(no_excerpt.companies), list(no_excerpt.sectors), list(no_excerpt.countries),
                      no_excerpt.topic_label, no_excerpt.verification_status, no_excerpt.event_date, no_excerpt.support_level],
            "sources": [[s.ref, s.url, s.title, s.publisher, s.source_type, s.published_at, s.contradicts] for s in no_excerpt.sources],
            "notes": sorted(no_excerpt.source_notes.items()), "pub_claims": sorted(no_excerpt.publisher_claims.items()),
            "v": [service.SCHEMA_VERSION, p.name, p.model, p.prompt_version]}
    assert service.input_hash(no_excerpt, p) == hashlib.sha256(json.dumps(blob, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def test_saved_analysis_exposes_excerpt_and_flag_and_old_payloads_still_load(session_factory):
    with session_factory() as db:
        eid = mk_alpaca(db)
        a = service.generate(db, eid, MockProvider())
        assert a.meta.excerpt_available is True and a.sources[0].excerpt == EXCERPT
        row = db.scalar(select(EventAnalysisRow).where(EventAnalysisRow.event_id == eid))
        old = dict(row.payload)
        old["sources"] = [{k: v for k, v in s.items() if k != "excerpt"} for s in old["sources"]]
        row.payload = old
        db.commit()
        again = service.latest(db, eid, MockProvider())
        assert again.meta.excerpt_available is False and again.sources[0].excerpt is None


def test_source_ref_excerpt_defaults_to_none():
    assert SourceRef(ref="S1", source_id=1, url="u", publisher="p", source_type="news").excerpt is None


@pytest.mark.parametrize("tr,en", [("İsrail", "Israel"), ("İtalya", "Italy"), ("İspanya", "Spain")])
def test_dotted_capital_i_exonyms_now_match(session_factory, tr, en):
    """M10.3: 'İ'.casefold() birleşik nokta üretiyordu; İ ile başlayan ülke çevirileri hiç eşleşmiyordu (önceden var olan hata)."""
    from app.analysis.guards import ungrounded_terms

    from .test_ollama_provider import inp
    corpus = service.build_corpus(inp(title=f"Acme builds AI factories in {en}", countries=()))
    assert ungrounded_terms(f"Acme yeni tesisleri {tr} pazarında kurar.", corpus) == []
    assert ungrounded_terms("Acme yeni tesisleri İzlanda pazarında kurar.", corpus) == ["İzlanda"]
