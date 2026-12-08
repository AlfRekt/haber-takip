"""M10.31: Kongre üyelerinin işlem sonrası fiyat hareketi sıralaması. Ağsız; üyeler, semboller ve fiyatlar KURGUSAL DEMO
değerlerdir (gerçek kişi/piyasa verisi değildir)."""
from datetime import date, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.congress_performance import close_on_or_before, rank_members, trade_move
from app.ingestion import house_ptr_pdf as p
from app.ingestion.errors import ProviderError
from app.models import CongressFiling, CongressTrade, DailyClose
from app.tools.fetch_congress_prices import SYMBOL, fetch_all, store

NOW = datetime(2026, 12, 7, 12, 0)
TODAY = NOW.date()
D0 = date(2026, 3, 2)  # Pazartesi


def days(start: date, n: int, f) -> list[tuple[date, float]]:
    """Hafta içi günler için f(i) kapanışı (artan tarih)."""
    out, d, i = [], start, 0
    while len(out) < n:
        if d.weekday() < 5:
            out.append((d, f(i)))
            i += 1
        d += timedelta(days=1)
    return out


UP = days(D0, 150, lambda i: 100 + i)  # sürekli yükselen DEMO hisse
DOWN = days(D0, 150, lambda i: 200 - i)  # sürekli düşen DEMO hisse
FLAT = days(D0, 150, lambda i: 400.0)  # SPY yerine düz DEMO kıyas
CLOSES = {"DUPP": UP, "DDWN": DOWN, "SPY": FLAT}


def test_move_scores_buys_and_sales_against_benchmark():
    buy = trade_move("DUPP", "ST", "purchase", D0, CLOSES, TODAY)
    assert buy.base_date == D0 and buy.end_date <= D0 + timedelta(days=90) and buy.score_pct > 0 and buy.benchmark_return_pct == 0
    sale = trade_move("DDWN", "ST", "sale", D0, CLOSES, TODAY)
    assert sale.relative_pct < 0 and sale.score_pct == -sale.relative_pct > 0  # düşmeden önce satış: olumlu puan
    assert trade_move("DUPP", "ST", "partial_sale", D0, CLOSES, TODAY).score_pct < 0  # yükselmeden önce satış: olumsuz


@pytest.mark.parametrize("args", [
    ("DUPP", "OP", "purchase", D0),  # opsiyon: yön farklı olabilir → puanlanmaz
    ("DUPP", "ST", "exchange", D0),
    (None, "ST", "purchase", D0),
    ("DUPP", "ST", "purchase", None),
    ("DNOP", "ST", "purchase", D0),  # fiyat yok: uydurulmaz
    ("DUPP", "ST", "purchase", TODAY - timedelta(days=30)),  # 90 gün dolmadı
    ("DUPP", "ST", "purchase", D0 + timedelta(days=400)),  # işlem tarihinde fiyat yok (son kapanış çok eski)
])
def test_unscorable_trades_return_none(args):
    assert trade_move(*args, CLOSES, TODAY) is None


def test_close_lookup_and_ranking_order():
    assert close_on_or_before(UP, date(2026, 3, 7)) == (date(2026, 3, 6), 104)  # Cumartesi → Cuma
    ranked = rank_members([("a", 1.0)] * 10 + [("b", 5.0)] * 9 + [("c", 2.0)] * 12 + [("d", 2.0)] * 10, min_trades=10)
    assert [m.key for m in ranked] == ["c", "d", "a"]  # b < 10 işlem; eşit puanda çok işlemli önce
    assert ranked[0].hit_rate == 1.0 and ranked[0].scored == 12


def test_symbol_filter_and_chunk_fallback_never_invents():
    assert SYMBOL.match("BRK.B") and SYMBOL.match("NVDA") and not SYMBOL.match("USB$N") and not SYMBOL.match("ABCDEFG")
    calls = []

    def fetch(syms, s, e):
        calls.append(tuple(syms))
        if "DBAD" in syms:
            raise ProviderError("alpaca_bars: istek başarısız (HTTP 400)")
        return {x: CLOSES.get(x, []) for x in syms}
    got, failed = fetch_all(fetch, ["SPY", "DUPP", "DBAD"], D0, TODAY)
    assert failed == ["DBAD"] and got["DUPP"] == UP and "DBAD" not in got
    assert calls[0] == ("SPY", "DUPP", "DBAD") and ("DBAD",) in calls


def _filing(db, doc, first, last, filed):
    f = CongressFiling(chamber="house", source_doc_id=doc, filing_type_code="P", filing_type="ptr", member_first_name=first,
                       member_last_name=last, state_district="ZZ01", filing_year=2026, filed_date=filed, index_file="2026FD.zip",
                       document_url=f"{p.PDF_URL_PREFIX}2026/{doc}.pdf", retrieved_at=NOW, parse_status="parsed")
    db.add(f)
    db.flush()
    return f


def _trade(db, f, idx, ticker, ttype, tdate, asset="ST", label="$1,001 - $15,000"):
    db.add(CongressTrade(filing_id=f.id, row_index=idx, owner="self", owner_inferred=True, asset_name_raw=f"DEMO {ticker} [{asset}]",
                         ticker=ticker, ticker_source="document", asset_type_code=asset, transaction_type_raw="P",
                         transaction_type=ttype, transaction_date=tdate, notified_date=tdate, amount_range_label=label,
                         extraction_confidence="high"))


@pytest.fixture()
def members(db):
    # Demo Good: düşen hisseyi satıp yükseleni alıyor; Demo Bad: tersi; Demo Few: yalnız 3 işlem (eşiğin altında)
    good_old, good_new = _filing(db, "30000001", "Demo", "Good", date(2026, 4, 1)), _filing(db, "30000002", "Demo", "Good", date(2026, 5, 1))
    bad = _filing(db, "30000003", "Demo", "Bad", date(2026, 4, 15))
    few = _filing(db, "30000004", "Demo", "Few", date(2026, 4, 20))
    for i in range(6):
        _trade(db, good_old, i, "DUPP", "purchase", D0, label="Over $50,000,000")  # tutar sıralamayı ETKİLEMEZ
        _trade(db, good_new, i, "DDWN", "sale", D0)
        _trade(db, bad, i, "DDWN", "purchase", D0)
        _trade(db, bad, 10 + i, "DUPP", "sale", D0)
    _trade(db, good_new, 99, "DUPP", "purchase", D0, asset="OP")  # listelenir ama puanlanmaz
    for i in range(3):
        _trade(db, few, i, "DUPP", "purchase", D0)
    db.add_all(DailyClose(ticker=t, day=d, close=c, source="KURGUSAL", fetched_at=NOW) for t, rows in CLOSES.items() for d, c in rows)
    db.commit()


def test_top_members_api_ranks_and_sorts_trades_newest_filing_first(api, members):
    body = api.get("/api/congress/top-members", params={"min_trades": 10}).json()
    assert [m["member_name"] for m in body["members"]] == ["Demo Good", "Demo Bad"]  # Few: eşiğin altında
    good, bad = body["members"]
    assert good["rank"] == 1 and good["avg_score_pct"] > 0 > bad["avg_score_pct"] and good["hit_rate"] == 1.0
    assert good["scored_trades"] == 12 and good["total_trades"] == 13  # opsiyon listede, puan yok
    filed = [t["filed_date"] for t in good["trades"]]
    assert filed == sorted(filed, reverse=True) and filed[0] == "2026-05-01"
    opt = [t for t in good["trades"] if t["asset_type_code"] == "OP"][0]
    assert opt["score_pct"] is None and opt["amount_range_label"] == "$1,001 - $15,000"
    assert "KÂR DEĞİLDİR" in body["notice"] and body["eligible_members"] == 2 and body["benchmark"] == "SPY"
    assert body["price_rows"] == 450 and body["period_from"] == body["period_to"] == D0.isoformat()


def test_top_members_without_prices_is_empty_not_invented(api, db):
    f = _filing(db, "30000009", "Demo", "Solo", date(2026, 4, 1))
    for i in range(12):
        _trade(db, f, i, "DUPP", "purchase", D0)
    db.commit()
    body = api.get("/api/congress/top-members").json()
    assert body["members"] == [] and body["price_rows"] == 0 and body["prices_fetched_at"] is None


def test_store_inserts_only_missing_rows(db):
    assert store(db, {"DUPP": UP[:5]}, "KURGUSAL", NOW) == 5
    db.commit()
    assert store(db, {"DUPP": UP[:7]}, "KURGUSAL", NOW) == 2
    db.commit()
    assert db.scalar(select(func.count()).select_from(DailyClose)) == 7


def test_alpaca_bars_page_limit_is_configurable():
    from app.ingestion import alpaca_bars
    from app.ingestion.http import HttpClient
    n = []

    def handler(req):
        n.append(1)
        return httpx.Response(200, json={"bars": {"DUPP": [{"t": f"2026-03-{len(n):02d}T05:00:00Z", "c": 1.0}]}, "next_page_token": "x"})
    http = HttpClient(transport=httpx.MockTransport(handler), max_retries=0)
    alpaca_bars.fetch_daily_closes(http, ["DUPP"], D0, TODAY, max_pages=3)
    assert len(n) == 3


def test_refresh_is_incremental_and_replaces_history_after_split(db):
    from app.tools.fetch_congress_prices import refresh
    calls = []
    split = [(d, c / 2) for d, c in UP]  # DEMO bölünme: düzeltilmiş geçmiş yarıya iner

    def make(table):
        def fetch(syms, s, e):
            calls.append((tuple(syms), s))
            return {x: [r for r in table.get(x, []) if s <= r[0] <= e] for x in syms}
        return fetch
    end = UP[60][0]
    rep = refresh(db, make({"SPY": FLAT, "DUPP": UP}), ["SPY", "DUPP"], D0, end, NOW, "KURGUSAL")
    db.commit()
    assert rep.added == 2 * 61 and calls[0][1] == D0 - timedelta(days=10)  # ilk kez: tüm dönem

    calls.clear()
    end2 = UP[70][0]
    rep = refresh(db, make({"SPY": FLAT, "DUPP": UP, "DNEW": UP}), ["SPY", "DUPP", "DNEW"], D0, end2, NOW, "KURGUSAL")
    db.commit()
    assert calls[0] == (("DNEW",), D0 - timedelta(days=10))  # yeni sembol: tüm dönem
    assert calls[1][1] == UP[60][0] - timedelta(days=10)  # kayıtlılar: yalnız son günden geriye örtüşmeyle
    assert rep.added == 61 + 10 + 10 + 10 and rep.replaced == []

    calls.clear()
    rep = refresh(db, make({"SPY": FLAT, "DUPP": split, "DNEW": UP}), ["SPY", "DUPP", "DNEW"], D0, end2, NOW, "KURGUSAL")
    db.commit()
    assert rep.replaced == ["DUPP"]
    rows = db.execute(select(DailyClose.close).where(DailyClose.ticker == "DUPP").order_by(DailyClose.day)).scalars().all()
    assert rows == [c for _, c in split[:71]]  # eski (bölünme öncesi) satırlar kalmadı


def test_cli_daily_gate_skips_without_network(tmp_path, capsys):
    from app.tools import fetch_congress_prices
    db = tmp_path / "x.db"
    db.write_bytes(b"")
    (tmp_path / "fetch_congress_prices.stamp").touch()
    assert fetch_congress_prices.main(["--apply", "--no-backup", "--once-per-hours", "20", "--db", str(db)]) == 0
    assert "atlandı" in capsys.readouterr().out and db.stat().st_size == 0
