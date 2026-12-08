"""M10.33: "İlk 10 üye" hızlandırma — yalnız gereken fiyat pencereleri, ucuz önbellek imzası, hazır yanıt, açılışta ısıtma.
Ağsız; semboller, fiyatlar ve üyeler KURGUSAL DEMO değerlerdir."""
import random
from datetime import date, datetime, timedelta

from sqlalchemy import select

from app.congress_performance import price_windows, trade_move
from app.models import DailyClose
from app.routers import congress as r
from tests.test_m1031_congress_top_members import CLOSES, D0, NOW, TODAY, _filing, _trade


def _series(seed: int, start: date, n: int, gaps: bool) -> list[tuple[date, float]]:
    rnd, out, d = random.Random(seed), [], start
    while len(out) < n:
        if d.weekday() < 5 and not (gaps and rnd.random() < 0.08):  # bazı sembollerde eksik günler
            out.append((d, round(50 + rnd.random() * 100, 2)))
        d += timedelta(days=1)
    return out


def test_windowed_closes_give_exactly_the_full_result(session_factory):
    start = date(2025, 1, 2)
    full = {"SPY": _series(1, start, 400, gaps=False)}
    for i, tk in enumerate(["DAAA", "DBBB", "DCCC"]):
        full[tk] = _series(10 + i, start + timedelta(days=30 * i), 300, gaps=True)
    rnd = random.Random(7)
    trades = [(tk, rnd.choice(["ST", "ST", "OP"]), rnd.choice(["purchase", "sale", "partial_sale", "exchange"]),
               start + timedelta(days=rnd.randrange(-20, 420))) for tk in ["DAAA", "DBBB", "DCCC", "DNOP"] for _ in range(60)]
    today = date(2026, 6, 1)
    with session_factory() as db:
        db.add_all(DailyClose(ticker=t, day=d, close=c, source="KURGUSAL", fetched_at=NOW) for t, rows in full.items() for d, c in rows)
        db.commit()
        part = r._load_closes(db, price_windows(trades, today))
    assert sum(map(len, part.values())) < sum(map(len, full.values()))  # gerçekten daha az satır
    want = [trade_move(*t, full, today) for t in trades]
    assert [trade_move(*t, part, today) for t in trades] == want and sum(m is not None for m in want) > 50


def _members(db):
    f = _filing(db, "30000020", "Demo", "Speed", date(2026, 4, 1))
    for i in range(10):
        _trade(db, f, i, "DUPP", "purchase", D0)
    db.add_all(DailyClose(ticker=t, day=d, close=c, source="KURGUSAL", fetched_at=NOW) for t, rows in CLOSES.items() for d, c in rows)
    db.commit()


def test_response_is_reused_until_prices_change(api, session_factory):
    with session_factory() as db:
        _members(db)
    first = api.get("/api/congress/top-members").json()
    assert len(r._TOP_CACHE) == 1 and first["price_rows"] == 450
    assert api.get("/api/congress/top-members").json() == first
    with session_factory() as db:  # yeni fiyat çalıştırması: yeni satır, yeni alma zamanı → yeniden hesap
        db.add(DailyClose(ticker="DUPP", day=TODAY, close=1.0, source="KURGUSAL", fetched_at=datetime(2026, 12, 8)))
        db.commit()
    body = api.get("/api/congress/top-members").json()
    assert body["price_rows"] == 451 and body["prices_fetched_at"].startswith("2026-12-08")


def test_startup_warmup_prepares_the_default_response(session_factory):
    with session_factory() as db:
        _members(db)
    r._MOVES_CACHE.clear()
    r._TOP_CACHE.clear()
    r.warm_top_members_cache(session_factory)
    (key,) = r._TOP_CACHE
    assert key[1:] == (10, r.MIN_TRADES) and [m.member_name for m in r._TOP_CACHE[key].members] == ["Demo Speed"]
    with session_factory() as db:
        assert db.scalar(select(DailyClose.id).limit(1)) is not None  # ısıtma yalnız okur


def test_warmup_failure_is_logged_not_raised(caplog):
    def broken():
        raise RuntimeError("demo")
    r.warm_top_members_cache(broken)
    assert "ısıtılamadı" in caplog.text
