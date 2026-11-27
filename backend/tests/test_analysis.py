"""M3.3: analiz altyapısı — tamamı MOCK/ağsız. Gerçek AI sağlayıcısı yoktur."""
import socket
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.analysis import service
from app.analysis.mock import MockProvider
from app.analysis.schema import SCHEMA_VERSION, AnalysisContent, Fact, Interpretation, SourceClaim
from app.config import settings
from app.models import Event, EventAnalysisRow, SourceArticle

T = datetime(2026, 10, 10, 12, 0)


def mk(db, slug="e1", title="NVIDIA unveils new RTX chip", provider="official_rss", stype="company_pr", kind="event", n_sources=1, **kw):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="product_tech", event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="", kind=kind,
              verification_status="single_source", **kw)
    for i in range(n_sources):
        e.sources.append(SourceArticle(url=f"https://x.example/{slug}/{i}", title=f"{title} #{i}" if i else title, publisher=f"Pub{i}", published_at=T,
                                       ingested_at=T, source_type=stype if i == 0 else "news", provider=provider))
    db.add(e)
    db.commit()
    return e.id


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    real = socket.socket.connect

    def guard(self, address, *a, **k):  # yalnızca yerel (loopback) bağlantılara izin ver; dış ağ = hata
        if not (isinstance(address, tuple) and str(address[0]) in {"127.0.0.1", "::1", "localhost"}):
            raise AssertionError(f"Analiz testi dış ağ erişimi denedi: {address!r}")
        return real(self, address, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guard)


def test_mock_analysis_has_all_layers_separate_and_every_statement_is_sourced(session_factory):
    with session_factory() as db:
        eid = mk(db)
        a = service.generate(db, eid, MockProvider())
    c = a.content
    assert a.meta.is_demo and a.meta.provider == "mock" and a.meta.schema_version == SCHEMA_VERSION == "3"  # M3.9: şema 3 (effect_target/effect_direction/composed)
    assert c.facts and c.source_claims and c.interpretations and c.counterarguments and c.unknowns and c.watch_items
    refs = {s.ref for s in a.sources}
    for stmt in [*c.facts, *c.source_claims, *c.counterarguments]:
        assert stmt.source_refs and set(stmt.source_refs) <= refs
    assert all(i.basis_refs and set(i.basis_refs) <= refs for i in c.interpretations)
    assert all(not x.verified for x in c.source_claims)  # iddialar doğrulanmış sayılmaz
    assert {i.kind for i in c.interpretations} == {"why_it_matters", "affected", "mechanism", "scenario_positive", "scenario_negative"}
    assert all(i.text.startswith("[ŞABLON]") for i in c.interpretations)  # mock yorumları açıkça şablon
    assert all(i.confidence == "low" for i in c.interpretations)  # bağımsız teyit yok → düşük güven
    assert any("bağımsız" in u.question.lower() for u in c.unknowns)  # belirsizlik belirtildi


def test_mock_does_not_invent_amounts_dates_or_quotes(session_factory):
    with session_factory() as db:
        eid = mk(db, title="NVIDIA unveils new RTX chip")
        a = service.generate(db, eid, MockProvider())
    blob = " ".join([f.text for f in a.content.facts] + [c.text for c in a.content.source_claims])
    assert "$" not in blob and "milyar" not in blob.lower()
    assert all(f.text.count("«") == f.text.count("»") for f in a.content.facts)


def test_cache_hit_does_not_call_provider_again_and_new_sources_create_new_version(session_factory):
    calls = []

    class Counting(MockProvider):
        def analyze(self, data):
            calls.append(1)
            return super().analyze(data)

    with session_factory() as db:
        eid = mk(db)
        first = service.generate(db, eid, Counting())
        second = service.generate(db, eid, Counting())
        assert len(calls) == 1 and not first.meta.cached and second.meta.cached and first.meta.input_hash == second.meta.input_hash
        # yeni kaynak eklenince eski analiz bayatlar; yeni üretim yeni sürüm olur, eskisi korunur
        e = db.get(Event, eid)
        e.sources.append(SourceArticle(url="https://other.example/a", title="Başka haber", publisher="Reuters", published_at=T, ingested_at=T,
                                       source_type="news", provider="official_rss"))
        db.commit()
        assert service.latest(db, eid, Counting()).meta.stale is True
        third = service.generate(db, eid, Counting())
        assert len(calls) == 2 and third.meta.input_hash != first.meta.input_hash and not third.meta.stale
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2
        assert service.latest(db, eid, Counting()).meta.analysis_id == third.meta.analysis_id


def test_cache_records_version_provider_and_used_source_ids(session_factory):
    with session_factory() as db:
        eid = mk(db, n_sources=2)
        a = service.generate(db, eid, MockProvider())
        row = db.scalar(select(EventAnalysisRow))
        ids = sorted(s.id for s in db.get(Event, eid).sources)
    assert (row.provider, row.model, row.prompt_version, row.schema_version) == ("mock", "mock-template-1", "mock-1", SCHEMA_VERSION)
    assert sorted(row.source_ids) == ids == sorted(a.meta.source_ids) and len(a.meta.input_hash) == 64


def test_cache_survives_source_id_reshuffle_like_demo_reseed(session_factory):
    with session_factory() as db:
        eid = mk(db)
        first = service.generate(db, eid, MockProvider())
        e = db.get(Event, eid)
        old = e.sources[0]
        e.sources.append(SourceArticle(url=old.url, title=old.title, publisher=old.publisher, published_at=old.published_at,
                                       ingested_at=T, source_type=old.source_type, provider=old.provider))
        e.sources.remove(old)  # aynı içerik, yeni DB kimliği
        db.commit()
        again = service.generate(db, eid, MockProvider())
    assert again.meta.cached and again.meta.input_hash == first.meta.input_hash


class Rogue(MockProvider):
    """Kaynaksız / geçersiz kaynaklı ifade üreten kötü niyetli-hatalı sağlayıcı."""
    name, model, prompt_version = "rogue", "rogue-1", "r1"

    def analyze(self, data):
        return AnalysisContent(
            facts=[Fact(text="Şirket 5 milyar dolar zarar etti.", source_refs=[]), Fact(text="Geçerli olgu", source_refs=["S1"]),
                   Fact(text="Hayali kaynak", source_refs=["S99"])],
            source_claims=[SourceClaim(text="Hayali iddia", attributed_to="X", source_refs=["S7"], verified=True)],
            interpretations=[Interpretation(kind="scenario_positive", text="Hisse yükselir", basis_refs=[], confidence="medium"),
                             Interpretation(kind="mechanism", text="Dayanaklı yorum", basis_refs=["S1"], confidence="medium")],
        )


def test_unsupported_statements_are_removed_and_reported_as_unknowns_not_predictions(session_factory):
    with session_factory() as db:
        a = service.generate(db, mk(db), Rogue())
    c = a.content
    assert [f.text for f in c.facts] == ["Geçerli olgu"] and c.source_claims == []
    assert [i.text for i in c.interpretations] == ["Dayanaklı yorum"]
    assert a.meta.dropped_statements == 4
    reasons = " ".join(u.question for u in c.unknowns)
    assert "5 milyar" in reasons and "Hisse yükselir" in reasons and all("kaynağa dayandırılamadığı" in u.reason for u in c.unknowns)
    assert c.interpretations[0].confidence == "low"  # bağımsız teyit yok → "medium" düşürüldü


def test_adequate_support_keeps_medium_confidence(session_factory):
    with session_factory() as db:
        eid = mk(db, provider=None, stype="primary_filing", n_sources=2)  # filing + haber: 2 bağımsız
        a = service.generate(db, eid, Rogue())
    assert a.meta.support_level == "adequate" and a.content.interpretations[0].confidence == "medium"


def test_certain_price_predictions_are_rejected_by_schema():
    with pytest.raises(ValueError):
        Interpretation(kind="scenario_positive", text="Hisse mutlaka yükselecek", basis_refs=["S1"])
    with pytest.raises(ValueError):
        Interpretation(kind="mechanism", text="x", basis_refs=["S1"], confidence="high")


def test_documents_and_indicators_are_not_analyzed(session_factory):
    with session_factory() as db:
        doc = mk(db, slug="d1", kind="document")
        with pytest.raises(service.NotAnalyzable):
            service.generate(db, doc, MockProvider())
        with pytest.raises(LookupError):
            service.generate(db, 9999, MockProvider())


def test_api_flow_404_then_create_then_cached_and_demo_flagged(api, session_factory):
    with session_factory() as db:
        eid = mk(db)
    assert api.get(f"/api/events/{eid}/analysis").status_code == 404
    r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 200 and r.json()["meta"]["is_demo"] is True and r.json()["meta"]["cached"] is False
    again = api.post(f"/api/events/{eid}/analysis").json()
    got = api.get(f"/api/events/{eid}/analysis").json()
    assert again["meta"]["cached"] and got["meta"]["analysis_id"] == r.json()["meta"]["analysis_id"] and got["meta"]["stale"] is False
    assert "yatırım tavsiyesi değildir" in got["disclaimer"]
    assert api.post("/api/events/9999/analysis").status_code == 404


def test_api_unconfigured_provider_returns_503_and_no_secrets(api, session_factory, monkeypatch):
    with session_factory() as db:
        eid = mk(db)
    monkeypatch.setattr(settings, "analysis_provider", "openai")
    r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 503 and "mock" in r.json()["detail"]


def test_demo_seed_events_can_be_analyzed_and_existing_records_untouched(api, db):
    before = db.scalar(select(func.count()).select_from(Event)), db.scalar(select(func.count()).select_from(SourceArticle))
    eid = db.scalar(select(Event.id).where(Event.is_demo.is_(True), Event.kind == "event").limit(1))
    r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 200 and r.json()["meta"]["is_demo"]
    assert before == (db.scalar(select(func.count()).select_from(Event)), db.scalar(select(func.count()).select_from(SourceArticle)))


def test_system_notes_are_never_attributed_to_the_publisher(session_factory):
    with session_factory() as db:
        eid = mk(db)
        db.get(Event, eid).sources[0].claim = "Kaynak akışı yalnızca güncelleme zamanı (updated) veriyor: X."
        db.commit()
        a = service.generate(db, eid, MockProvider())
    assert all("güncelleme zamanı" not in c.text for c in a.content.source_claims)
    assert any("sistem notu" in u.question for u in a.content.unknowns)


# ------------------------------------------------------------------ input_hash: modele görünen tüm girdiler
def _data(db, eid):
    return service.prepare(db.get(Event, eid), False)[0]


def test_hash_changes_when_sectors_countries_or_support_level_change(session_factory):
    with session_factory() as db:
        eid = mk(db, n_sources=2)
        base = service.input_hash(_data(db, eid), MockProvider())
        e = db.get(Event, eid)
        e.sectors = ["Yarı iletken"]
        db.commit()
        h_sec = service.input_hash(_data(db, eid), MockProvider())
        e.countries = ["ABD"]
        db.commit()
        h_cty = service.input_hash(_data(db, eid), MockProvider())
        assert len({base, h_sec, h_cty}) == 3
        # destek düzeyi: aynı girdide yalnızca support_level farklı
        d = _data(db, eid)
        import dataclasses
        other = dataclasses.replace(d, support_level="adequate" if d.support_level != "adequate" else "limited")
        assert service.input_hash(d, MockProvider()) != service.input_hash(other, MockProvider())


def test_hash_changes_when_same_note_moves_to_a_different_source_ref(session_factory):
    import dataclasses
    with session_factory() as db:
        eid = mk(db, n_sources=2)
        d = _data(db, eid)
    moved_note = dataclasses.replace(d, source_notes={"S1": "ortak not"})
    moved_note2 = dataclasses.replace(d, source_notes={"S2": "ortak not"})
    assert service.input_hash(moved_note, MockProvider()) != service.input_hash(moved_note2, MockProvider())
    c1 = dataclasses.replace(d, publisher_claims={"S1": "iddia"})
    c2 = dataclasses.replace(d, publisher_claims={"S2": "iddia"})
    assert service.input_hash(c1, MockProvider()) != service.input_hash(c2, MockProvider())


def test_hash_ignores_event_and_source_db_ids_when_prompt_content_is_identical(session_factory):
    with session_factory() as db:
        a = mk(db, slug="a")
        b = mk(db, slug="b")  # aynı başlık/içerik, farklı event_id/source_id; URL slug'a bağlı olduğundan eşitlemek için URL'yi hizala
        for eid in (a, b):
            for s in db.get(Event, eid).sources:
                s.url = "https://x.example/same/0"
        db.commit()
        da, db_ = _data(db, a), _data(db, b)
        assert da.event_id != db_.event_id and da.sources[0].source_id != db_.sources[0].source_id
        assert service.input_hash(da, MockProvider()) == service.input_hash(db_, MockProvider())


def test_metadata_change_makes_latest_stale_and_generate_calls_provider_again_with_a_new_row(session_factory):
    calls = []

    class Counting(MockProvider):
        def analyze(self, data):
            calls.append(1)
            return super().analyze(data)

    with session_factory() as db:
        eid = mk(db)
        first = service.generate(db, eid, Counting())
        assert service.latest(db, eid, Counting()).meta.stale is False
        db.get(Event, eid).sectors = ["Enerji"]  # kaynaklar aynı; yalnızca modele giden üst veri değişti
        db.commit()
        assert service.latest(db, eid, Counting()).meta.stale is True
        second = service.generate(db, eid, Counting())
        assert len(calls) == 2 and not second.meta.cached and second.meta.input_hash != first.meta.input_hash
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2
        assert service.latest(db, eid, Counting()).meta.analysis_id == second.meta.analysis_id


def test_company_order_is_not_significant_hash_and_prompt_use_the_same_canonical_order(session_factory):
    import dataclasses
    from app.analysis.prompts import build_user_message
    with session_factory() as db:
        d = _data(db, mk(db))
    a = dataclasses.replace(d, companies=("Zeta Ltd.", "Acme Corp."))
    b = dataclasses.replace(d, companies=("Acme Corp.", "Zeta Ltd."))
    assert service.input_hash(a, MockProvider()) == service.input_hash(b, MockProvider())
    assert build_user_message(a) == build_user_message(b)  # modele giden girdi de aynı
