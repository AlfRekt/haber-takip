"""M10.51: otomatik yerel analiz üretimi. Gerçek model YOK: OllamaProvider sahte HTTP taşıyıcısıyla."""
import json
from datetime import UTC, datetime, timedelta

import httpx
from sqlalchemy import func, select

from app.analysis.providers.ollama import OllamaProvider
from app.config import settings
from app.models import Event, EventAnalysisRow, SourceArticle
from app.routers import analysis as analysis_router
from app.tools import auto_analyze as aa

NOW = datetime.now(UTC).replace(tzinfo=None)
TODAY = NOW.date()
GOOD = {"interpretations": [{"kind": "why_it_matters", "text": "Duyuru, çip pazarındaki beklentileri etkileyebilir.",
                             "refs": ["S1"], "evidence": "unveils new RTX chip"}], "watch_items": ["Bağımsız teyit"]}


def ok_chat(req):
    if req.url.path == "/api/tags":
        return httpx.Response(200, json={"models": [{"name": "qwen3:8b"}]})
    return httpx.Response(200, json={"message": {"role": "assistant", "content": json.dumps(GOOD)}, "done": True, "done_reason": "stop"})


def provider(handler=ok_chat):
    return OllamaProvider(transport=httpx.MockTransport(handler))


def mk(db, slug, score=45.0, days_ago=1, demo=False, kind="event", sources=1):
    t = NOW - timedelta(days=days_ago)
    e = Event(slug=slug, title=f"NVIDIA unveils new RTX chip {slug}", summary="s", category="us_tech", event_type="product_tech",
              event_date=t, published_at=t, companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="", market_impact="",
              kind=kind, is_demo=demo, importance_score=score, verification_status="single_source")
    for i in range(sources):
        e.sources.append(SourceArticle(url=f"https://x.example/{slug}/{i}", title=e.title, publisher="Örnek Newsroom", published_at=t,
                                       ingested_at=t, source_type="company_pr", provider="official_rss"))
    db.add(e)
    db.commit()
    return e.id


def test_candidates_only_live_recent_high_score_unanalyzed_events(session_factory):
    with session_factory() as db:
        top, mid = mk(db, "top", score=50), mk(db, "mid", score=41)
        mk(db, "low", score=39.5)
        mk(db, "old", days_ago=8)
        mk(db, "demo", demo=True)
        mk(db, "doc", kind="document")
        done = mk(db, "done")
        db.add(EventAnalysisRow(event_id=done, input_hash="h", provider="ollama", model="m", prompt_version="p", schema_version=1,
                                is_demo=False, support_level="limited", source_ids=[], payload={}, created_at=NOW))
        mock_only = mk(db, "mock_only")  # yalnız DEMO/mock analizi olan olay yerel model için hâlâ aday
        db.add(EventAnalysisRow(event_id=mock_only, input_hash="h2", provider="mock", model="m", prompt_version="p", schema_version=1,
                                is_demo=True, support_level="limited", source_ids=[], payload={}, created_at=NOW))
        nosrc = mk(db, "nosrc", sources=0)
        tried = mk(db, "tried")
        db.commit()
        todo, skipped = aa.candidates(db, TODAY, 40, {str(tried): aa.MAX_ATTEMPTS})
    assert [e.id for e in todo] == [top, mock_only, mid]  # puana göre
    assert any(f"#{nosrc}:" in s and "uygun kaynak yok" in s for s in skipped)
    assert any(f"#{tried}:" in s and "denemede" in s for s in skipped)


def test_run_writes_analysis_and_second_selection_is_empty(session_factory):
    with session_factory() as db:
        eid = mk(db, "a")
        lines = aa.run(db, provider(), aa.candidates(db, TODAY, 40, {})[0], attempts := {})
        assert f"#{eid} analiz #" in lines[0] and attempts == {}
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 1
        assert aa.candidates(db, TODAY, 40, {})[0] == []  # gereksiz yeniden üretim yok


def test_prompt_version_change_does_not_trigger_bulk_regeneration(session_factory):
    """M10.54: yeni PROMPT_VERSION önbellek anahtarını değiştirir; eski istemle analizi olan olay yine aday OLMAZ."""
    with session_factory() as db:
        mk(db, "a")
        aa.run(db, provider(), aa.candidates(db, TODAY, 40, {})[0], {})
        row = db.scalar(select(EventAnalysisRow))
        row.prompt_version, row.input_hash = "ollama-13/ctx4096", "eski-istem-anahtari"
        db.commit()
        assert aa.candidates(db, TODAY, 40, {})[0] == []


def test_invalid_output_counts_attempt_and_continues_unavailable_stops(session_factory):
    with session_factory() as db:
        a, b, c = mk(db, "a", score=50), mk(db, "b", score=45), mk(db, "c", score=41)
        calls = []

        def handler(req):
            calls.append(1)
            if len(calls) == 1:  # a: JSON olmayan çıktı
                return httpx.Response(200, json={"message": {"role": "assistant", "content": "not json"}, "done": True})
            raise httpx.ConnectError("down")  # b: sunucu kapandı → c denenmez
        attempts = {}
        lines = aa.run(db, provider(handler), aa.candidates(db, TODAY, 40, {})[0], attempts)
        assert attempts == {str(a): 1, str(b): 1} and not any(f"#{c} " in s for s in lines)
        assert "durduruldu" in lines[-1]
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 0
        attempts[str(a)] = aa.MAX_ATTEMPTS
        assert [e.id for e in aa.candidates(db, TODAY, 40, attempts)[0]] == [b, c]


def _use(monkeypatch, session_factory):
    import app.db
    monkeypatch.setattr(app.db, "engine", session_factory.kw["bind"])
    monkeypatch.setattr(analysis_router, "make_ollama", provider)


def test_main_dry_run_and_disabled_flag_write_nothing(session_factory, monkeypatch, capsys):
    _use(monkeypatch, session_factory)
    with session_factory() as db:
        mk(db, "a")
    monkeypatch.setattr(settings, "auto_analysis_enabled", False)
    assert aa.main([]) == 0 and "Analizi olmayan aday: 1" in capsys.readouterr().out
    assert aa.main(["--apply"]) == 0 and "kapalı" in capsys.readouterr().out
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 0


def test_main_apply_respects_limit_and_lock(session_factory, monkeypatch, capsys, tmp_path):
    _use(monkeypatch, session_factory)
    monkeypatch.setattr(settings, "auto_analysis_enabled", True)
    with session_factory() as db:
        for s in "abc":
            mk(db, s)
    assert aa.main(["--apply", "--limit", "2"]) == 0
    assert "denenen 2, kalan 1" in capsys.readouterr().out
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2
    (tmp_path / "auto_analyze.lock").write_text(f"pid=1\nstarted_at={datetime.now(UTC).isoformat()}\n", encoding="utf-8")
    assert aa.main(["--apply"]) == aa.LOCKED_EXIT_CODE
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(EventAnalysisRow)) == 2


def test_main_apply_skips_quietly_when_ollama_down(session_factory, monkeypatch, capsys):
    _use(monkeypatch, session_factory)
    monkeypatch.setattr(settings, "auto_analysis_enabled", True)
    monkeypatch.setattr(analysis_router, "make_ollama", lambda: provider(lambda r: (_ for _ in ()).throw(httpx.ConnectError("down"))))
    with session_factory() as db:
        mk(db, "a")
    assert aa.main(["--apply"]) == 0 and "atlandı" in capsys.readouterr().out


def test_concurrent_manual_analysis_is_skipped_not_counted(session_factory, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    def clash(*a, **k):
        raise IntegrityError("INSERT", {}, Exception("UNIQUE constraint failed"))
    monkeypatch.setattr(aa.service, "generate", clash)
    with session_factory() as db:
        eid = mk(db, "a")
        attempts = {}
        lines = aa.run(db, provider(), aa.candidates(db, TODAY, 40, {})[0], attempts)
    assert attempts == {} and f"#{eid} atlandı" in lines[0]
