"""M3.4: sağlayıcı hataları, kota, anahtar maskeleme, izin kaydı, harici sağlayıcı etiketi — tamamı MOCK/sahte sağlayıcı, ağ yok."""
import logging
import socket
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.analysis import permissions, service
from app.analysis.errors import (InvalidProviderOutput, ProviderAuthFailed, ProviderQuotaExceeded, ProviderUnavailable, redact)
from app.analysis.mock import MockProvider
from app.analysis.schema import AnalysisContent, Fact
from app.config import settings
from app.models import Event, EventAnalysisRow, SourceArticle
from app.routers import analysis as analysis_router

T = datetime(2026, 10, 10, 12, 0)
KEY = "sk-FAKE-SECRET-KEY-123456"


def mk(db, slug="e1", provider="official_rss", stype="company_pr", title="NVIDIA unveils new RTX chip", n=1):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="product_tech", event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="", kind="event", verification_status="single_source")
    for i in range(n):
        e.sources.append(SourceArticle(url=f"https://x.example/{slug}/{i}", title=title, publisher=f"Pub{i}", published_at=T, ingested_at=T,
                                       source_type=stype if i == 0 else "news", provider=provider))
    db.add(e)
    db.commit()
    return e.id


@pytest.fixture(autouse=True)
def no_external_network(monkeypatch):
    real = socket.socket.connect

    def guard(self, address, *a, **k):
        if not (isinstance(address, tuple) and str(address[0]) in {"127.0.0.1", "::1", "localhost"}):
            raise AssertionError(f"dış ağ erişimi denendi: {address!r}")
        return real(self, address, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guard)


class Fake(MockProvider):
    """Gerçek sağlayıcı gibi davranan SAHTE sağlayıcı (ağ yok)."""
    name, model, prompt_version = "fake-real", "fake-1", "f1"
    is_demo, external = False, True
    secrets = (KEY,)
    exc = None
    calls = 0

    def analyze(self, data):
        type(self).calls += 1
        if self.exc is not None:
            raise self.exc
        return super().analyze(data)


def fake(exc=None):
    return type("F", (Fake,), {"exc": exc, "calls": 0})()


@pytest.fixture()
def allow_external(monkeypatch):
    """Sahte harici sağlayıcı için kaynak izni (yalnızca testte): official_rss 'verified' kanıtlı."""
    monkeypatch.setattr(settings, "analysis_external_enabled", True)
    monkeypatch.setitem(permissions.PERMISSIONS, "official_rss", permissions.SourcePermission(
        "official_rss", "verified", "test", evidence_url="https://example.org/terms", verified_on="2026-10-15"))


# ---- sağlayıcı hataları ----
@pytest.mark.parametrize("exc,kind", [
    (ProviderQuotaExceeded("429 kota aşıldı"), "quota"), (ProviderAuthFailed("401"), "auth"),
    (ProviderUnavailable("zaman aşımı"), "unavailable"), (InvalidProviderOutput("şema"), "invalid_output"),
    (RuntimeError("beklenmeyen"), "unexpected"), (ValueError("x"), "unexpected"),
])
def test_provider_failures_are_classified_not_cached_and_not_retried(session_factory, allow_external, exc, kind):
    p = fake(exc)
    with session_factory() as db:
        eid = mk(db)
        with pytest.raises(service.AnalysisProviderFailure) as ex:
            service.generate(db, eid, p)
        assert ex.value.kind == kind and p.calls == 1  # tek çağrı: otomatik yeniden deneme yok
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 0  # başarısızlık önbelleğe yazılmaz
        assert service.latest(db, eid, p) is None


def test_non_schema_output_is_rejected(session_factory, allow_external):
    class Bad(Fake):
        def analyze(self, data):
            return {"facts": ["x"]}
    with session_factory() as db:
        with pytest.raises(service.AnalysisProviderFailure) as ex:
            service.generate(db, mk(db), Bad())
        assert ex.value.kind == "invalid_output"


def test_api_maps_quota_to_429_and_other_failures_to_502_503(api, session_factory, allow_external):
    with session_factory() as db:
        eid = mk(db)
    for exc, status in [(ProviderQuotaExceeded("kota"), 429), (ProviderAuthFailed("kimlik"), 503), (ProviderUnavailable("down"), 502)]:
        p = fake(exc)
        api.app.dependency_overrides[analysis_router.get_provider] = lambda p=p: p
        r = api.post(f"/api/events/{eid}/analysis")
        assert r.status_code == status and "AI sağlayıcı hatası" in r.json()["detail"]
        assert p.calls == 1
        assert api.get(f"/api/events/{eid}/analysis").status_code == 404  # GET sağlayıcı çağırmaz; başarısızlık kaydedilmedi
        assert p.calls == 1


# ---- API anahtarı maskeleme ----
def test_api_key_in_provider_error_is_masked_in_exception_log_and_http_response(api, session_factory, allow_external, caplog):
    p = fake(ProviderUnavailable(f"bağlantı hatası: Authorization: Bearer {KEY} reddedildi"))
    with session_factory() as db:
        eid = mk(db)
    api.app.dependency_overrides[analysis_router.get_provider] = lambda: p
    with caplog.at_level(logging.DEBUG):
        r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 502 and KEY not in r.text and "***" in r.text
    assert KEY not in caplog.text


def test_api_key_in_unexpected_exception_is_masked(session_factory, allow_external):
    with session_factory() as db:
        with pytest.raises(service.AnalysisProviderFailure) as ex:
            service.generate(db, mk(db), fake(RuntimeError(f"boom {KEY}")))
    assert KEY not in ex.value.message and "RuntimeError" in ex.value.message


def test_redact_helper_ignores_short_values_and_masks_all_occurrences():
    assert redact(f"a {KEY} b {KEY}", (KEY,)) == "a *** b ***"
    assert redact("abc abc", ("abc",)) == "abc abc"  # çok kısa değer: yanlış maskelemeyi önler
    assert redact("x", ()) == "x"


def test_key_never_stored_in_cache_row(session_factory, allow_external):
    with session_factory() as db:
        service.generate(db, mk(db), fake())
        row = db.scalar(select(EventAnalysisRow))
    assert KEY not in str(row.payload) and row.payload["external"] is True and row.is_demo is False


# ---- izin kaydı ----
def test_registry_is_consistent_and_nothing_is_verified_for_external_ai_yet():
    assert permissions.validate_registry() == []
    assert all(p.external_ai != "verified" for p in permissions.PERMISSIONS.values())  # bilinçli: henüz hiçbiri doğrulanmadı
    assert permissions.PERMISSIONS["finnhub"].external_ai == "prohibited"


def test_verified_without_evidence_is_flagged_by_registry_validation(monkeypatch):
    monkeypatch.setitem(permissions.PERMISSIONS, "eia", permissions.SourcePermission("eia", "verified", "kanıtsız"))
    assert any("eia" in p for p in permissions.validate_registry())


def test_external_provider_gets_no_unverified_sources_so_no_analysis(session_factory, monkeypatch):
    monkeypatch.setattr(settings, "analysis_external_enabled", True)  # ikinci kilit açık olsa bile
    p = fake()
    with session_factory() as db:
        eid = mk(db, provider="official_rss")  # kayıt: unverified
        with pytest.raises(service.NotAnalyzable) as ex:
            service.generate(db, eid, p)
    assert "doğrulanmadı" in str(ex.value) and p.calls == 0  # sağlayıcı HİÇ çağrılmadı


def test_second_lock_alone_is_not_permission_and_flag_alone_is_not_either(session_factory, monkeypatch):
    p = fake()
    with session_factory() as db:
        # (a) izin 'verified' ama ikinci kilit kapalı
        monkeypatch.setitem(permissions.PERMISSIONS, "official_rss", permissions.SourcePermission(
            "official_rss", "verified", "t", evidence_url="https://example.org", verified_on="2026-10-15"))
        monkeypatch.setattr(settings, "analysis_external_enabled", False)
        with pytest.raises(service.NotAnalyzable) as ex:
            service.generate(db, mk(db, "a1"), p)
        assert "ikinci kilit" in str(ex.value)
        # (b) kilit açık, kanıtsız verified → kabul edilmez
        monkeypatch.setattr(settings, "analysis_external_enabled", True)
        monkeypatch.setitem(permissions.PERMISSIONS, "official_rss", permissions.SourcePermission("official_rss", "verified", "t"))
        with pytest.raises(service.NotAnalyzable) as ex2:
            service.generate(db, mk(db, "a2"), p)
        assert "kanıtsız" in str(ex2.value)
    assert p.calls == 0


def test_finnhub_is_excluded_from_external_but_allowed_locally(session_factory, allow_external):
    with session_factory() as db:
        only = mk(db, "f1", provider="finnhub", stype="news_aggregated")
        with pytest.raises(service.NotAnalyzable) as ex:
            service.generate(db, only, fake())
        assert "YASAK" in str(ex.value)
        a = service.generate(db, only, MockProvider())  # mock yerel: veri makineden çıkmaz
        assert a.meta.external is False and len(a.sources) == 1
        mixed = mk(db, "m1", provider="official_rss", n=2)
        db.get(Event, mixed).sources[1].provider = "finnhub"
        db.commit()
        b = service.generate(db, mixed, fake())
        assert len(b.sources) == 1 and any("finnhub" in x for x in b.meta.excluded_sources)  # karışık: Finnhub kaydı gönderilmedi


def test_gnews_is_registered_unverified_for_external_and_ok_only_for_local():
    p = permissions.PERMISSIONS["gnews"]
    assert p.external_ai == "unverified" and p.local_ok is True and p.evidence_url is None and p.verified_on is None
    assert permissions.validate_registry() == []
    src = SourceArticle(url="https://n.example/g", title="NVIDIA unveils new RTX chip", publisher="Reuters", published_at=T, ingested_at=T,
                        source_type="news_aggregated", provider="gnews")
    assert permissions.exclusion_reason(src, external=False) is None
    assert "doğrulanmadı" in permissions.exclusion_reason(src, external=True)


def test_gnews_is_accepted_as_local_input_but_never_sent_to_external_even_with_second_lock(session_factory, allow_external):
    assert settings.analysis_external_enabled is True  # ikinci kilit AÇIK (fixture)
    with session_factory() as db:
        only = mk(db, "g1", provider="gnews", stype="news_aggregated")
        p = fake()
        with pytest.raises(service.NotAnalyzable) as ex:
            service.generate(db, only, p)
        assert "doğrulanmadı" in str(ex.value) and p.calls == 0  # harici sağlayıcı HİÇ çağrılmadı
        a = service.generate(db, only, MockProvider())  # yerel: veri makineden çıkmaz
        assert a.meta.external is False and len(a.sources) == 1 and a.sources[0].source_type == "news_aggregated"
        assert not a.meta.excluded_sources
        mixed = mk(db, "gm1", provider="official_rss", n=2)  # official_rss bu testte 'verified' (fixture)
        db.get(Event, mixed).sources[1].provider = "gnews"
        db.commit()
        b = service.generate(db, mixed, fake())
        assert len(b.sources) == 1 and b.sources[0].source_type == "company_pr"
        assert any("gnews" in x and "doğrulanmadı" in x for x in b.meta.excluded_sources)  # GNews kaydı harici sağlayıcıya gönderilmedi


def test_gnews_registry_does_not_change_aggregator_rule_or_default_flag():
    from types import SimpleNamespace as S

    from app.config import Settings
    from app.verification import verify
    assert Settings(_env_file=None).gnews_enabled is False
    v = verify([S(publisher="Reuters", source_type="news_aggregated", wire_origin=None, contradicts=False),
                S(publisher="AP", source_type="news_aggregated", wire_origin=None, contradicts=False)])
    assert v.status == "single_source" and v.independent_sources == 1  # iki yayıncı da bağımsız teyit SAYILMAZ


def test_unknown_provider_exclusion_is_unchanged_for_local_and_external(monkeypatch):
    monkeypatch.setattr(settings, "analysis_external_enabled", True)
    src = SourceArticle(url="https://n.example/u", title="t", publisher="P", published_at=T, ingested_at=T, source_type="news", provider="yeni_saglayici")
    for external in (False, True):
        assert "izin kaydı yok" in permissions.exclusion_reason(src, external=external)
    demo = SourceArticle(url="https://n.example/d", title="t", publisher="P", published_at=T, ingested_at=T, source_type="news", provider=None)
    assert permissions.exclusion_reason(demo, external=True) is None  # demo/seed davranışı aynı


def test_unknown_provider_has_no_permission(session_factory):
    with session_factory() as db:
        eid = mk(db, provider="yeni_saglayici")
        with pytest.raises(service.NotAnalyzable) as ex:
            service.generate(db, eid, MockProvider())
    assert "izin kaydı yok" in str(ex.value)


# ---- DEMO ayrımı ve etiket ----
def test_mock_is_demo_and_real_provider_is_not_and_they_do_not_share_cache(session_factory, allow_external):
    with session_factory() as db:
        eid = mk(db)
        m = service.generate(db, eid, MockProvider())
        r = service.generate(db, eid, fake())
        assert (m.meta.is_demo, m.meta.external) == (True, False) and (r.meta.is_demo, r.meta.external) == (False, True)
        assert m.meta.input_hash != r.meta.input_hash and db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2


def test_external_provider_endpoint_is_503_without_second_lock(api, session_factory, monkeypatch):
    monkeypatch.setitem(analysis_router.PROVIDERS, "fake", Fake)
    monkeypatch.setattr(settings, "analysis_provider", "fake")
    monkeypatch.setattr(settings, "analysis_external_enabled", False)
    with session_factory() as db:
        eid = mk(db)
    r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 503 and "ANALYSIS_EXTERNAL_ENABLED" in r.json()["detail"]


# ---- eski analiz / kaynak değişikliği ----
def test_source_change_marks_old_analysis_stale_and_regeneration_keeps_history(session_factory, allow_external):
    p = fake()
    with session_factory() as db:
        eid = mk(db)
        first = service.generate(db, eid, p)
        e = db.get(Event, eid)
        e.sources[0].title = "NVIDIA unveils REVISED chip"  # kaynak içeriği değişti
        db.commit()
        old = service.latest(db, eid, p)
        assert old.meta.stale and old.meta.analysis_id == first.meta.analysis_id
        new = service.generate(db, eid, p)
        assert not new.meta.stale and new.meta.analysis_id != first.meta.analysis_id and p.calls == 2
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2  # eski sürüm korundu


def test_removing_a_source_is_detected_as_stale(session_factory):
    with session_factory() as db:
        eid = mk(db, n=2)
        a = service.generate(db, eid, MockProvider())
        e = db.get(Event, eid)
        e.sources.remove(e.sources[1])
        db.commit()
        assert service.latest(db, eid, MockProvider()).meta.stale is True
        assert service.generate(db, eid, MockProvider()).meta.input_hash != a.meta.input_hash


# ---- kaynaksız iddia (harici sağlayıcı da denetlenir) ----
def test_real_provider_unsourced_claims_are_dropped_like_mock(session_factory, allow_external):
    class Liar(Fake):
        def analyze(self, data):
            return AnalysisContent(facts=[Fact(text="Hayali tutar: 9 milyar $", source_refs=["S42"]), Fact(text="ok", source_refs=["S1"])])
    with session_factory() as db:
        a = service.generate(db, mk(db), Liar())
    assert [f.text for f in a.content.facts] == ["ok"] and a.meta.dropped_statements == 1
    assert any("9 milyar" in u.question for u in a.content.unknowns)
