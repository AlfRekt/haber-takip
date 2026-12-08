"""M10.30: tahmin takibi. Ağsız; fiyatlar elle yazılmış KURGUSAL değerlerdir (gerçek piyasa verisi değildir)."""
from datetime import date, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.ingestion import alpaca_bars
from app.ingestion.errors import ProviderError
from app.ingestion.http import HttpClient
from app.models import Event, EventAnalysisRow, PredictionOutcome
from app.prediction_tracking import close_before, resolve_ticker, update

T = datetime(2026, 12, 1, 14, 0)  # Salı; başlangıç kapanışı Pazartesi 30 Kasım


def _pred(entity="NVIDIA Corp.", direction="down", horizon="1 hafta", generic=False):
    return {"ticker_or_entity": entity, "direction": direction, "horizon": horizon, "rationale": "Gerekçe.",
            "evidence_refs": ["S1"], "strongest_counter": "Karşı.", "generic": generic}


def _analysis(db, items, demo=False, created=T):
    ev = db.scalars(select(Event)).first()
    row = EventAnalysisRow(event_id=ev.id, input_hash=f"h{db.scalar(select(func.count()).select_from(EventAnalysisRow))}",
                           provider="mock" if demo else "ollama", model="m", prompt_version="ollama-13", schema_version="4",
                           is_demo=demo, support_level="limited", source_ids=[],
                           payload={"sources": [], "content": {"prediction": {"items": items, "unknown": ""}}}, created_at=created)
    db.add(row)
    db.commit()
    return row


def series(start: date, closes: list[float]) -> list[tuple[date, float]]:
    out, d = [], start
    for c in closes:
        while d.weekday() >= 5:  # hafta sonu çubuğu yok
            d += timedelta(days=1)
        out.append((d, c))
        d += timedelta(days=1)
    return out


NVDA = series(date(2026, 11, 26), [100, 101, 102, 99, 98, 97, 96, 95, 94, 93])  # 30 Kas = 102 (başlangıç)
SPY = series(date(2026, 11, 26), [500, 500, 500, 501, 502, 503, 504, 505, 506, 507])


def fake_fetch(calls):
    def fetch(symbols, start, end):
        calls.append((tuple(symbols), start, end))
        return {"NVDA": [r for r in NVDA if start <= r[0] <= end], "SPY": [r for r in SPY if start <= r[0] <= end]}
    return fetch


def test_ticker_resolution_uses_watchlist_only():
    assert resolve_ticker("NVIDIA Corp.") == "NVDA" and resolve_ticker("nvda") == "NVDA" and resolve_ticker("Nvidia") == "NVDA"
    assert resolve_ticker("ABD") is None and resolve_ticker("Yarı iletken sektörü") is None and resolve_ticker("") is None


def test_baseline_is_last_close_before_prediction_day():
    assert close_before(NVDA, date(2026, 12, 1)) == (date(2026, 11, 30), 102)  # aynı günün kapanışı ileriye bakış olurdu


def test_sync_records_live_predictions_only_and_marks_untrackable(db):
    a = _analysis(db, [_pred(), _pred(entity="ABD"), _pred(generic=True)])
    _analysis(db, [_pred()], demo=True)
    rep = update(db, None, T + timedelta(hours=1))
    db.commit()
    rows = db.scalars(select(PredictionOutcome).order_by(PredictionOutcome.item_index)).all()
    assert rep.added == 2 and [(r.analysis_id, r.item_index, r.status) for r in rows] == [(a.id, 0, "pending"), (a.id, 1, "untrackable")]
    assert rows[0].due_date == date(2026, 12, 8) and rows[0].baseline_close is None  # fiyat kaynağı yoksa fiyat yazılmaz
    assert update(db, None, T + timedelta(hours=2)).added == 0  # idempotent


def test_pending_gets_baseline_then_resolves_after_due_date_and_is_final(db):
    _analysis(db, [_pred(direction="down"), _pred(direction="up", horizon="1 ay")])
    calls = []
    rep = update(db, fake_fetch(calls), datetime(2026, 12, 3, 9, 0), "KURGUSAL")
    db.commit()
    down, up = db.scalars(select(PredictionOutcome).order_by(PredictionOutcome.item_index)).all()
    assert rep.baselines == 2 and rep.resolved == 0 and calls[0][0] == ("NVDA", "SPY")
    assert (down.baseline_date, down.baseline_close, down.benchmark_baseline_close, down.status) == (date(2026, 11, 30), 102, 500, "pending")
    assert calls[0][2] == date(2026, 12, 2)  # bugünün (kapanmamış) çubuğu istenmez

    rep = update(db, fake_fetch(calls), datetime(2026, 12, 9, 9, 0), "KURGUSAL")  # vade 8 Aralık geçti
    db.commit()
    db.refresh(down)
    assert rep.resolved == 1 and down.status == "resolved" and down.end_date == date(2026, 12, 8) and down.end_close == 94
    assert down.return_pct == round((94 / 102 - 1) * 100, 2) and down.hit is True  # düşüş dedi, düştü
    assert down.benchmark_return_pct == round((506 / 500 - 1) * 100, 2) and down.excess_hit is True
    assert up.status == "pending"  # 1 ay vadesi gelmedi
    n = len(calls)
    update(db, fake_fetch(calls), datetime(2026, 12, 10, 9, 0), "KURGUSAL")
    assert len(calls) == n  # çözülen ve vadesi gelmemiş başlangıçlı kayıt için fiyat istenmez


def test_wrong_direction_and_missing_prices_are_not_invented(db):
    _analysis(db, [_pred(direction="up")])
    update(db, fake_fetch([]), datetime(2026, 12, 9, 9, 0), "KURGUSAL")
    db.commit()
    r = db.scalars(select(PredictionOutcome)).one()
    assert (r.status, r.hit, r.excess_hit) == ("resolved", False, False)

    _analysis(db, [_pred(direction="up")])
    rep = update(db, lambda s, a, b: {"NVDA": [], "SPY": []}, datetime(2026, 12, 9, 9, 0), "KURGUSAL")
    db.commit()
    nd = db.scalars(select(PredictionOutcome).where(PredictionOutcome.status == "no_data")).one()
    assert rep.no_data == 1 and nd.baseline_close is None and "uydurulmadı" in nd.reason


def test_fetch_error_changes_nothing(db):
    _analysis(db, [_pred()])
    def boom(*_):
        raise ProviderError("alpaca_bars: erişim reddedildi (HTTP 403)")
    rep = update(db, boom, datetime(2026, 12, 9, 9, 0), "KURGUSAL")
    assert "403" in rep.error and db.scalars(select(PredictionOutcome)).one().baseline_close is None


def test_alpaca_bars_client_parses_pages_and_sends_keys_only_in_headers():
    seen = []

    def handler(req):
        seen.append(req)
        if "page_token" not in req.url.params:
            return httpx.Response(200, json={"bars": {"NVDA": [{"t": "2026-11-30T05:00:00Z", "c": 102.0}, {"t": "bozuk"}]},
                                             "next_page_token": "p2"})
        return httpx.Response(200, json={"bars": {"NVDA": [{"t": "2026-12-01T05:00:00Z", "c": 101.0}], "SPY": []},
                                         "next_page_token": None})
    http = HttpClient(transport=httpx.MockTransport(handler), max_retries=0,
                      headers={"APCA-API-KEY-ID": "KID", "APCA-API-SECRET-KEY": "SEC"}, secrets=("KID", "SEC"))
    out = alpaca_bars.fetch_daily_closes(http, ["NVDA", "SPY"], date(2026, 11, 20), date(2026, 12, 2))
    assert out == {"NVDA": [(date(2026, 11, 30), 102.0), (date(2026, 12, 1), 101.0)], "SPY": []}
    assert seen[0].url.params["feed"] == "iex" and seen[0].url.params["adjustment"] == "all"
    assert all("KID" not in str(r.url) and "SEC" not in str(r.url) for r in seen)
    assert seen[0].headers["APCA-API-KEY-ID"] == "KID"
    with pytest.raises(ProviderError):
        alpaca_bars.parse_bars({"message": "forbidden"})


def test_api_lists_outcomes_with_summary(api, db):
    _analysis(db, [_pred(direction="down"), _pred(entity="ABD")])
    update(db, fake_fetch([]), datetime(2026, 12, 9, 9, 0), "KURGUSAL")
    db.commit()
    body = api.get("/api/predictions/outcomes").json()
    assert (body["total"], body["resolved"], body["untrackable"], body["hits"], body["benchmark"]) == (2, 1, 1, 1, "SPY")
    assert body["by_horizon"]["1 hafta"] == {"resolved": 1, "hits": 1, "excess_hits": 1}
    resolved = [i for i in body["items"] if i["status"] == "resolved"][0]
    assert resolved["event_title"] and resolved["ticker"] == "NVDA" and resolved["price_source"] == "KURGUSAL"


def test_api_empty_without_predictions(api):
    body = api.get("/api/predictions/outcomes").json()
    assert body["items"] == [] and body["total"] == 0 and body["last_checked_at"] is None


def test_cli_once_per_hours_gate_skips_recent_runs(tmp_path, capsys):
    """Zamanlanmış görev 15 dakikada bir çağırır; damga son N saatteyse araç hiçbir şey yapmaz (ağ yok, yazma yok)."""
    from app.tools import track_predictions
    db = tmp_path / "x.db"
    db.write_bytes(b"")
    (tmp_path / "track_predictions.stamp").touch()
    assert track_predictions.main(["--apply", "--no-backup", "--once-per-hours", "20", "--db", str(db)]) == 0
    assert "atlandı" in capsys.readouterr().out and db.stat().st_size == 0  # tablo bile oluşturulmadı
