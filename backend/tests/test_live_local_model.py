"""M3.5: GERÇEK yerel model entegrasyon testi (mock değil). Yalnızca 127.0.0.1'deki Ollama'ya gider.

Çalıştırma:  python -m pytest -m local_model -q      (Ollama çalışmıyorsa veya model yoksa test ATLANIR)
Kasıtlı olarak SENTETİK girdi kullanır (gerçek veritabanına dokunmaz); kaliteyi değil, bağlantının ve güvenlik
değişmezlerinin (kaynak takma adları, sayı koruması, etiketler, önbellek) gerçek model çıktısıyla da geçerli olduğunu doğrular.
"""
import socket
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.analysis import guards, service
from app.analysis.providers.ollama import OllamaProvider
from app.config import settings
from app.models import Event, EventAnalysisRow, SourceArticle

pytestmark = pytest.mark.local_model
T = datetime(2026, 10, 10, 12, 0)


@pytest.fixture()
def loopback_only(monkeypatch):
    peers = []
    real = socket.socket.connect

    def guard(self, address, *a, **k):
        peers.append(address)
        if not (isinstance(address, tuple) and str(address[0]) in {"127.0.0.1", "::1"}):
            raise AssertionError(f"dış ağ erişimi denendi: {address!r}")
        return real(self, address, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guard)
    return peers


def test_real_local_model_end_to_end(session_factory, loopback_only):
    p = OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                       num_predict=settings.ollama_num_predict, timeout=settings.ollama_timeout_seconds)
    ok, why = p.status()
    if not ok:
        pytest.skip(f"Yerel model kullanılamıyor: {why}")

    with session_factory() as db:
        e = Event(slug="live1", title="Example Corp announces new battery plant", summary="x", category="us_tech", event_type="m_and_a",
                  event_date=T, published_at=T, companies=["Example Corp."], sectors=["Enerji"], countries=["ABD"],
                  why_it_matters="", market_impact="", kind="event", verification_status="single_source")
        e.sources.append(SourceArticle(url="https://example.org/pr/1", title="Example Corp announces new battery plant", publisher="Example Corp Newsroom",
                                       published_at=T, ingested_at=T, source_type="company_pr", provider=None))
        db.add(e)
        db.commit()

        a = service.generate(db, e.id, p)
        again = service.generate(db, e.id, p)  # önbellek: model ikinci kez çağrılmamalı

        assert a.meta.provider == "ollama" and a.meta.model == settings.ollama_model
        assert (a.meta.is_demo, a.meta.external) == (False, False)
        assert again.meta.cached and again.meta.analysis_id == a.meta.analysis_id
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 1
        assert a.meta.duration_seconds is not None and a.meta.duration_seconds > 0

        refs = {s.ref for s in a.sources}
        c = a.content
        for stmt in [*c.facts, *c.source_claims, *c.counterarguments]:
            assert stmt.source_refs and set(stmt.source_refs) <= refs
        assert all(i.basis_refs and set(i.basis_refs) <= refs and i.confidence == "low" for i in c.interpretations)  # tek şirket kaynağı
        assert all(not s.verified for s in c.source_claims)
        # Sayı koruması gerçek modelde de geçerli: kalan hiçbir ifade girdide olmayan anlamlı sayı içermemeli
        corpus = service.build_corpus(service.prepare(db.get(Event, e.id))[0])
        for text in [f.text for f in c.facts] + [s.text for s in c.source_claims] + [i.text for i in c.interpretations] + [x.text for x in c.counterarguments]:
            assert guards.ungrounded_numbers(text, corpus) == [], text
    assert all(str(addr[0]) in {"127.0.0.1", "::1"} for addr in loopback_only)  # hiçbir dış adrese bağlanılmadı
