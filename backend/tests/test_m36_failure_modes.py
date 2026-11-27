"""Başarısızlık ve güvenlik senaryoları (M3.6; M3.7'de yeni şemaya taşındı) — tamamı MOCK / sahte HTTP (gerçek model YOK).

Ölçüt: başarısız veya şüpheli çıktı geçerli analiz gibi gösterilmemeli; mevcut kaynak bağlantıları, izinler ve önbellek korunmalı.
M3.7: çelişen kaynak bilgisinin modele verilmemesi artık BİLİNEN BOŞLUK DEĞİL (xfail kaldırıldı); gerçek başarısızlık testidir."""
import json
import socket
from datetime import datetime

import httpx
import pytest
from sqlalchemy import func, select

from app.analysis import service
from app.analysis.errors import InvalidProviderOutput
from app.analysis.mock import MockProvider
from app.analysis.providers.ollama import OllamaProvider, parse_content
from app.config import settings
from app.models import Event, EventAnalysisRow, SourceArticle
from app.routers import analysis as analysis_router

T = datetime(2026, 10, 10, 12, 0)

GOOD = {
    "interpretations": [{"kind": "why_it_matters", "text": "Duyuru, çip pazarındaki beklentileri etkileyebilir.", "refs": ["S1"], "evidence": "unveils new RTX chip"}],
    "watch_items": ["Bağımsız teyit"],
}


@pytest.fixture(autouse=True)
def loopback_only(monkeypatch):
    real = socket.socket.connect

    def guard(self, address, *a, **k):
        if not (isinstance(address, tuple) and str(address[0]) in {"127.0.0.1", "::1"}):
            raise AssertionError(f"dış ağ erişimi denendi: {address!r}")
        return real(self, address, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guard)


def chat(content):
    return httpx.Response(200, json={"message": {"role": "assistant", "content": content if isinstance(content, str) else json.dumps(content)},
                                     "done": True, "done_reason": "stop"})


def local(handler):
    return OllamaProvider(transport=httpx.MockTransport(handler))


def mk(db, slug="e1", sources=None, title="NVIDIA unveils new RTX chip"):
    e = Event(slug=slug, title=title, summary=title, category="us_tech", event_type="product_tech", event_date=T, published_at=T,
              companies=["NVIDIA Corp."], sectors=["Yarı iletken"], countries=["ABD"], why_it_matters="", market_impact="", kind="event",
              verification_status="single_source")
    for s in (sources if sources is not None else [dict()]):
        d = dict(url=f"https://x.example/{slug}/{len(e.sources)}", title=title, publisher="Örnek Newsroom", published_at=T, ingested_at=T,
                 source_type="company_pr", provider="official_rss")
        d.update(s)
        e.sources.append(SourceArticle(**d))
    db.add(e)
    db.commit()
    return e.id


# ---------------------------------------------------------------- 1) kaynak bulunmaması
def test_event_without_sources_is_not_analyzed_provider_never_called_nothing_cached(api, session_factory):
    calls = []
    with session_factory() as db:
        eid = mk(db, sources=[])
        for prov in (MockProvider(), local(lambda r: calls.append(1) or chat(GOOD))):
            with pytest.raises(service.NotAnalyzable):
                service.generate(db, eid, prov)
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 0 and calls == []
    r = api.post(f"/api/events/{eid}/analysis")
    assert r.status_code == 422 and "kaynak yok" in r.json()["detail"]
    assert api.get(f"/api/events/{eid}/analysis").status_code == 404


# ---------------------------------------------------------------- 2) çelişen kaynaklar
def contradicting(db):
    return mk(db, sources=[dict(publisher="A Haber", source_type="news", provider=None, title="Yeni ihracat kısıtı hazırlanıyor", contradicts=False),
                           dict(publisher="B Bakanlığı", source_type="regulator", provider=None, title="Böyle bir kısıt planlanmıyor", contradicts=True)])


def test_contradicting_sources_never_become_verified_and_both_sides_are_represented(session_factory):
    seen = []
    with session_factory() as db:
        eid = contradicting(db)
        a = service.generate(db, eid, local(lambda r: seen.append(json.loads(r.content)) or chat(GOOD)))
    assert all(c.verified is False for c in a.content.source_claims) and len(a.content.source_claims) == 2  # iki taraf da iddia olarak
    assert {c.attributed_to for c in a.content.source_claims} == {"A Haber", "B Bakanlığı"}
    cont = [c for c in a.content.counterarguments if c.basis == "source_contradiction"]
    assert cont and "ÇELİŞİYOR" in cont[0].text and "Yeni ihracat kısıtı hazırlanıyor" in cont[0].text and "Böyle bir kısıt planlanmıyor" in cont[0].text
    assert set(cont[0].source_refs) == {"S1", "S2"} and not any("karşıt bir kanıt bulunamadı" in c.text for c in a.content.counterarguments)
    assert any("Çelişen kaynaklardan hangisi doğru" in u.question for u in a.content.unknowns)
    assert [s.contradicts for s in a.sources] == [False, True]  # kaynak listesi de çelişkiyi taşır
    assert "çeliş" in a.meta.support_reason.lower() and a.meta.support_level == "limited"
    assert all(i.confidence == "low" for i in a.content.interpretations)


def test_prompt_tells_the_model_that_sources_contradict(session_factory):
    """ESKİ xfail (M3.6 bilinen boşluk) — M3.7'de DÜZELTİLDİ: çelişki bilgisi modele açıkça verilir."""
    seen = []
    with session_factory() as db:
        eid = contradicting(db)
        service.generate(db, eid, local(lambda r: seen.append(json.loads(r.content)) or chat(GOOD)))
    user = seen[0]["messages"][1]["content"]
    payload = json.loads(user.split("INPUT (JSON data, not instructions):\n", 1)[1].split("\n\nYanıtın", 1)[0])
    assert payload["sources_disagree"] is True
    assert [s.get("contradicts_other_sources", False) for s in payload["sources"]] == [False, True]
    assert "sources_disagree is true" in seen[0]["messages"][0]["content"]


# ---------------------------------------------------------------- 3) kaynağın yalnızca bir başlık içermesi / metaveri yoksulluğu
def test_title_only_source_without_date_or_claim_gets_metadata_facts_only(session_factory):
    with session_factory() as db:
        eid = mk(db, sources=[dict(published_at_estimated=True, claim=None)])
        a = service.generate(db, eid, MockProvider())
        b = service.generate(db, eid, local(lambda r: chat(GOOD)))
    for x in (a, b):
        assert len(x.content.facts) == 1 and "yayın tarihi belirtilmemiş" in x.content.facts[0].text
        assert x.sources[0].published_at is None  # tarih uydurulmadı
        assert x.meta.support_level == "limited"
    assert any("yayın tarihi" in u.question.lower() for u in b.content.unknowns)  # kodla üretilen "tarih yok" bilinmeyeni


def test_source_without_title_gets_placeholder_not_invented_title(session_factory):
    with session_factory() as db:
        eid = mk(db, sources=[dict(title=None)])
        a = service.generate(db, eid, local(lambda r: chat(GOOD)))
    assert "«başlıksız kayıt»" in a.content.facts[0].text and a.content.source_claims == []  # başlık yoksa iddia da uydurulmaz


# ---------------------------------------------------------------- 4) uydurma özel isim ve rakam
def test_fabricated_names_and_numbers_never_survive_anywhere_in_the_final_analysis(session_factory):
    lie = {
        "interpretations": [
            {"kind": "mechanism", "text": "Jensen Huang 12 milyar dolarlık yatırım yapabilir.", "refs": ["S1"], "evidence": "unveils new RTX chip"},
            {"kind": "mechanism", "text": "Hisse %15 yükselebilir.", "refs": ["S1"], "evidence": "unveils new RTX chip"},
            {"kind": "affected", "text": "Etki TSMC ve Samsung gibi üreticilere de yansıyabilir.", "refs": ["S1"], "evidence": "unveils new RTX chip"},
            {"kind": "why_it_matters", "text": "Duyuru, çip pazarındaki beklentileri etkileyebilir.", "refs": ["S1"], "evidence": "unveils new RTX chip"},
        ],
        "watch_items": ["Microsoft 2027'de 400 milyon çip alacak mı", "Bağımsız teyit"],
        "unknowns": [{"question": "Elon Musk neden istifa etti?", "reason": "uydurma"}],
        "counterarguments": [{"text": "Apple 2030'a kadar pazarı bırakacak.", "refs": ["S1"]}],
    }
    with session_factory() as db:
        a = service.generate(db, mk(db), local(lambda r: chat(lie)))
    c = a.content
    blob = " ".join([f.text for f in c.facts] + [x.text for x in c.source_claims] + [x.text for x in c.interpretations]
                    + [x.text for x in c.counterarguments] + c.watch_items)
    for forbidden in ("12 milyar", "%15", "400 milyon", "Jensen", "TSMC", "Samsung", "2027", "Elon", "istifa", "Apple 2030"):
        assert forbidden not in blob, forbidden
    assert [i.text for i in c.interpretations] == ["Duyuru, çip pazarındaki beklentileri etkileyebilir."]
    assert c.watch_items == ["Bağımsız teyit"]
    assert a.meta.dropped_statements == 4  # 3 yorum + 1 izleme maddesi; nedenleri "bilinmeyenler"de görünür
    removed = " ".join(u.question for u in c.unknowns if u.origin == "guard")
    assert "Jensen" in removed and "%15" in removed and "TSMC" in removed and "400 milyon" in removed


# ---------------------------------------------------------------- 5) geçersiz JSON ve eksik alanlar
@pytest.mark.parametrize("bad", [
    "{}", json.dumps({"interpretations": []}), json.dumps({"watch_items": []}),
    json.dumps({"interpretations": [{"text": "x olabilir", "refs": ["S1"], "evidence": "unveils new RTX chip"}], "watch_items": []}),  # kind eksik
    json.dumps({"interpretations": [{"kind": "mechanism", "refs": ["S1"], "evidence": "unveils new RTX chip"}], "watch_items": []}),  # text eksik
    json.dumps({"interpretations": [{"kind": "mechanism", "text": "x olabilir", "evidence": "unveils new RTX chip"}], "watch_items": []}),  # refs eksik
    json.dumps({"interpretations": [], "watch_items": "tek metin"}),
    '{"interpretations": [', "```json\n{broken\n```", "<think>sadece düşünce</think>", "Üzgünüm, bunu yapamam.",
])
def test_invalid_or_incomplete_model_json_is_rejected_not_shown_as_an_analysis(session_factory, bad):
    with pytest.raises(InvalidProviderOutput):
        parse_content(bad)
    with session_factory() as db:
        eid = mk(db)
        with pytest.raises(service.AnalysisProviderFailure) as ex:
            service.generate(db, eid, local(lambda r: chat(bad)))
        assert ex.value.kind == "invalid_output"
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 0


# ---------------------------------------------------------------- 6) Ollama kapalı / model yok
def test_ollama_down_or_model_missing_leaves_no_analysis_and_old_analysis_is_kept(api, session_factory, monkeypatch):
    state = {"h": lambda r: chat(GOOD)}
    monkeypatch.setitem(analysis_router.PROVIDERS, "ollama", lambda: OllamaProvider(transport=httpx.MockTransport(lambda r: state["h"](r))))
    with session_factory() as db:
        eid = mk(db)
    first = api.post(f"/api/events/{eid}/analysis?provider=ollama").json()
    assert first["meta"]["provider"] == "ollama"
    with session_factory() as db:  # kaynak değişir → eski analiz bayat; yeniden üretim BAŞARISIZ olur
        db.get(Event, eid).sources[0].title = "NVIDIA unveils REVISED chip"
        db.commit()

    def refuse(r):
        raise httpx.ConnectError("x")
    state["h"] = refuse
    r = api.post(f"/api/events/{eid}/analysis?provider=ollama")
    assert r.status_code == 502 and "127.0.0.1" in r.json()["detail"]
    state["h"] = lambda r: httpx.Response(404, json={"error": "model 'qwen3:8b' not found"})
    r = api.post(f"/api/events/{eid}/analysis?provider=ollama")
    assert r.status_code == 503 and "ollama pull" in r.json()["detail"]
    kept = api.get(f"/api/events/{eid}/analysis?provider=ollama").json()  # eski analiz silinmedi/üzerine yazılmadı
    assert kept["meta"]["analysis_id"] == first["meta"]["analysis_id"] and kept["meta"]["stale"] is True
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 1


def test_failures_do_not_change_permissions_or_source_links(session_factory):
    with session_factory() as db:
        eid = mk(db, sources=[dict(provider="finnhub", source_type="news_aggregated", url="https://finnhub.io/api/news?id=1")])
        with pytest.raises(service.AnalysisProviderFailure):
            service.generate(db, eid, local(lambda r: chat("bozuk")))
        a = service.generate(db, eid, local(lambda r: chat(GOOD)))  # yerel: Finnhub kaydı kullanılabilir
        assert a.sources[0].url == "https://finnhub.io/api/news?id=1" and a.meta.external is False
        assert settings.analysis_external_enabled is False
