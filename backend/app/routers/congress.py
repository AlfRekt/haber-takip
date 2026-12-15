"""M5.4: read-only Congress disclosure API. No score, ranking, totals, net buy/sell or estimated amounts:
filings are delayed and may be incomplete; they are not a real-time portfolio and not an investment signal.

M10.31 (board decision 2026-12-07, "Post-trade price move"): ONE exception, `/top-members`, ranks members by how the
stock moved vs SPY after their disclosed stock trades (`app/congress_performance.py`). It is not profit: amounts are never
used, estimated or summed; every other endpoint keeps the rule above."""
import logging
import threading
from datetime import UTC, date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Date, Float, String, func, inspect, select, text
from sqlalchemy.orm import Session

from ..congress_match import event_tickers
from ..db import get_db
from ..ingestion.house_ptr_pdf import FAILING_STATUS, TRANSACTION_TYPES
from ..congress_performance import BENCHMARK, HORIZON_DAYS, MIN_TRADES, price_windows, rank_members, trade_move
from ..models import CongressFiling, CongressTrade, DailyClose, Event
from ..regroup import resolve_event_id
from ..schemas import (CongressMovedTradeOut, CongressReviewItem, CongressReviewPage, CongressTopMember, CongressTopMembersOut,
                       CongressTradeOut, CongressTradePage, EventCongressTradeOut, EventCongressTradePage)

router = APIRouter(prefix="/api/congress")
logger = logging.getLogger(__name__)

NOTICE = ("Bildirimler gecikmeli ve eksik olabilir; kişinin gerçek zamanlı ve eksiksiz portföyünü göstermez; "
          "yatırım sinyali değildir. Bir işlemin yapılmış olması fiyatın gelecekteki yönünü kanıtlamaz.")
TX_TYPES = set(TRANSACTION_TYPES.values()) | {"other"}
REVIEW_STATUSES = ("needs_manual_review", FAILING_STATUS)
_NAME = (func.coalesce(CongressFiling.member_first_name, "") + " " + func.coalesce(CongressFiling.member_last_name, ""))
# Allow-listed sort columns (neutral fields only; never amount).
SORTS = {
    "filed_date": CongressFiling.filed_date,
    "transaction_date": CongressTrade.transaction_date,
    "member": CongressFiling.member_last_name,
    "ticker": CongressTrade.ticker,
}


def _member_name(f: CongressFiling) -> str:
    return " ".join(p for p in (f.member_first_name, f.member_last_name, f.member_suffix) if p) or "(ad yok)"


def _trade_out(t: CongressTrade, f: CongressFiling, cls=CongressTradeOut, **extra):
    return cls(
        id=t.id, chamber=f.chamber, member_name=_member_name(f), state_district=f.state_district,
        asset_name_raw=t.asset_name_raw, ticker=t.ticker, asset_type_code=t.asset_type_code,
        transaction_type_raw=t.transaction_type_raw, transaction_type=t.transaction_type,
        transaction_date=t.transaction_date, notified_date=t.notified_date, filed_date=f.filed_date,
        amount_range_label=t.amount_range_label, owner_code_raw=t.owner_code_raw, owner=t.owner,
        owner_inferred=t.owner_inferred, subholding_of_raw=t.subholding_of_raw or None, description_raw=t.description_raw, source_doc_id=f.source_doc_id,
        document_url=f.document_url, retrieved_at=f.retrieved_at, parsed_at=f.parsed_at,
        parse_status=f.parse_status, parser_version=f.parser_version, **extra,
    )


def _range(lo: date | None, hi: date | None, what: str) -> None:
    if lo and hi and lo > hi:
        raise HTTPException(422, f"Geçersiz {what} aralığı: başlangıç bitişten sonra olamaz.")


@router.get("/trades", response_model=CongressTradePage)
def list_trades(
    db: Session = Depends(get_db),
    member: str | None = Query(None, max_length=100, description="Üye adında geçen metin (büyük/küçük harf duyarsız)"),
    ticker: str | None = Query(None, max_length=20, pattern=r"^[A-Za-z0-9.$\-]+$"),
    transaction_type: str | None = Query(None, description="purchase | sale | partial_sale | exchange | other"),
    tx_from: date | None = Query(None, description="İşlem tarihi >= (dahil)"),
    tx_to: date | None = Query(None, description="İşlem tarihi <= (dahil)"),
    filed_from: date | None = Query(None, description="Bildirim (dosyalama) tarihi >= (dahil)"),
    filed_to: date | None = Query(None, description="Bildirim (dosyalama) tarihi <= (dahil)"),
    sort: str = Query("filed_date", description="filed_date | transaction_date | member | ticker"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    if transaction_type and transaction_type not in TX_TYPES:
        raise HTTPException(422, f"Geçersiz işlem türü: {transaction_type}")
    if sort not in SORTS:
        raise HTTPException(422, f"Geçersiz sıralama alanı: {sort}")
    _range(tx_from, tx_to, "işlem tarihi")
    _range(filed_from, filed_to, "bildirim tarihi")

    stmt = select(CongressTrade, CongressFiling).join(CongressFiling, CongressTrade.filing_id == CongressFiling.id)
    if member and member.strip():
        text = member.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        stmt = stmt.where(_NAME.ilike(f"%{text}%", escape="\\"))  # bound parameter; % and _ match literally
    if ticker:
        stmt = stmt.where(func.upper(CongressTrade.ticker) == ticker.upper())
    if transaction_type:
        stmt = stmt.where(CongressTrade.transaction_type == transaction_type)
    if tx_from:
        stmt = stmt.where(CongressTrade.transaction_date >= tx_from)
    if tx_to:
        stmt = stmt.where(CongressTrade.transaction_date <= tx_to)
    if filed_from:
        stmt = stmt.where(CongressFiling.filed_date >= filed_from)
    if filed_to:
        stmt = stmt.where(CongressFiling.filed_date <= filed_to)

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    col = SORTS[sort]
    stmt = stmt.order_by(col.asc().nulls_last() if order == "asc" else col.desc().nulls_last(),
                         CongressTrade.filing_id.desc(), CongressTrade.row_index)
    items = [_trade_out(t, f) for t, f in db.execute(stmt.limit(limit).offset(offset))]
    return CongressTradePage(total=total, limit=limit, offset=offset, items=items, notice=NOTICE)


@router.get("/review", response_model=CongressReviewPage)
def manual_review(
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """Documents a human has to check: scanned/partly unparseable, or permanently failing downloads. M10.34: paged."""
    total = db.scalar(select(func.count()).select_from(CongressFiling).where(CongressFiling.parse_status.in_(REVIEW_STATUSES)))
    rows = func.count(CongressTrade.id)
    stmt = (select(CongressFiling, rows).outerjoin(CongressTrade, CongressTrade.filing_id == CongressFiling.id)
            .where(CongressFiling.parse_status.in_(REVIEW_STATUSES))
            .group_by(CongressFiling.id)
            .order_by(CongressFiling.filed_date.desc().nulls_last(), CongressFiling.id.desc())
            .limit(limit).offset(offset))
    items = [
        CongressReviewItem(
            id=f.id, chamber=f.chamber, member_name=_member_name(f), state_district=f.state_district,
            source_doc_id=f.source_doc_id, filed_date=f.filed_date, document_url=f.document_url,
            document_format=f.document_format, parse_status=f.parse_status, parse_notes=f.parse_notes,
            download_attempts=f.download_attempts or 0, parsed_at=f.parsed_at, trade_rows=n,
        )
        for f, n in db.execute(stmt)
    ]
    return CongressReviewPage(total=total or 0, limit=limit, offset=offset, items=items)


EVENT_NOTICE = NOTICE + (" Yalnızca belgede yazan sembolle eşleştirilmiştir; olayla nedensellik veya bilgi avantajı "
                         "ima etmez. Bu kayıtlar olayın kaynağı, doğrulaması veya önem puanı girdisi değildir.")


@router.get("/events/{event_id}/trades", response_model=EventCongressTradePage)
def event_trades(
    event_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """M5.5: trades whose document ticker equals one of the event's tickers (exact, case/space-normalized only)."""
    event_id = resolve_event_id(db, event_id)  # M7.3
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Olay bulunamadı")
    tickers, basis, reason = event_tickers(event)
    items, total = [], 0
    if tickers:
        doc_ticker = func.upper(func.trim(CongressTrade.ticker))
        stmt = (select(CongressTrade, CongressFiling, doc_ticker)
                .join(CongressFiling, CongressTrade.filing_id == CongressFiling.id)
                .where(doc_ticker.in_(tickers)))
        total = db.scalar(select(func.count()).select_from(stmt.subquery()))
        stmt = stmt.order_by(CongressFiling.filed_date.desc().nulls_last(), CongressTrade.filing_id.desc(),
                             CongressTrade.row_index)
        items = [_trade_out(t, f, EventCongressTradeOut, matched_ticker=m)
                 for t, f, m in db.execute(stmt.limit(limit).offset(offset))]
    return EventCongressTradePage(event_id=event_id, event_tickers=tickers, ticker_basis=basis,
                                  ticker_sources=event.tickers if basis == "event_tickers" else [],
                                  no_ticker_reason=reason, total=total, limit=limit, offset=offset, items=items,
                                  notice=EVENT_NOTICE)


TOP_NOTICE = ("Bu sıralama KÂR DEĞİLDİR. Bildirimler yalnız tutar aralığı verir; fiyat, adet ve tam portföy bilinmez, tutar hesaba "
              "katılmaz. Ölçülen yalnız bildirilen hisse işleminin yönünün, sonraki 90 günde hissenin SPY'ye göre hareketiyle uyuşup "
              "uyuşmadığıdır. Geçmiş uyum geleceği göstermez; bildirimler 45 güne kadar gecikebilir. Yatırım sinyali değildir.")
TOP_METHOD = ("Kapsam: belgede sembolü yazan hisse alış/satış/kısmi satışları (Temsilciler Meclisi bildirimleri; ayrıştırılan PDF'ler 2018 bildirimlerinden bu yana; varlık türü kodu olmayan eski satırlar alınmadı). "
              "Başlangıç: işlem günündeki kapanış; bitiş: 90 gün sonraki (veya öncesindeki son) kapanış. Puan: alışta hisse getirisi − "
              "SPY getirisi, satışta tersi. Üye puanı: en az 10 puanlanan işlemin eşit ağırlıklı ortalaması. Fiyat: Alpaca Market Data "
              "(SIP konsolide, düzeltilmiş günlük kapanış).")


def _member_key(f: CongressFiling) -> tuple:
    return (f.chamber, f.member_first_name or "", f.member_last_name or "", f.member_suffix or "", f.state_district or "")


_MOVES_CACHE: dict[tuple, tuple] = {}
_TOP_CACHE: dict[tuple, CongressTopMembersOut] = {}
_MOVES_LOCK = threading.Lock()


def _price_signature(db: Session) -> tuple:
    """Fiyat tablosunun değişip değişmediği, milyonlarca satırı saymadan (M10.33). fetch_congress_prices her çalıştırmada
    satırları o anki `fetched_at` ile EKLER; geçmişi yenilenen sembolün satırlarını yalnız yenisi geldiğinde silip yeniden
    ekler. Yeni satırlar en büyük id'leri alır; bu yüzden en büyük id ve o satırın alma zamanı her değişiklikte değişir."""
    top = db.execute(select(DailyClose.id, DailyClose.fetched_at).order_by(DailyClose.id.desc()).limit(1)).first()
    return tuple(top) if top else (None, None)


def _trade_signature(db: Session) -> tuple:
    return (*db.execute(select(func.count(), func.max(CongressTrade.id), func.max(CongressTrade.transaction_date))).one(),
            *db.execute(select(func.count(), func.max(CongressFiling.id), func.max(CongressFiling.retrieved_at))).one())


_WINDOWS_TABLE = "tmp_price_windows"


def _load_closes(db: Session, windows: set) -> dict[str, list]:
    """Yalnız `price_windows` pencerelerindeki kapanışlar + SPY'nin tamamı (geçici tabloyla tek birleştirme sorgusu)."""
    db.execute(text(f"CREATE TEMP TABLE IF NOT EXISTS {_WINDOWS_TABLE} (ticker VARCHAR(12), lo DATE, hi DATE)"))
    db.execute(text(f"DELETE FROM {_WINDOWS_TABLE}"))
    merged: list[list] = []  # aynı sembolün çakışan/bitişik pencereleri birleşir: aynı satır iki kez okunmaz
    for t, lo, hi in sorted(windows):
        if merged and merged[-1][0] == t and lo <= merged[-1][2] + timedelta(days=1):
            merged[-1][2] = max(merged[-1][2], hi)
        else:
            merged.append([t, lo, hi])
    if merged:
        db.execute(text(f"INSERT INTO {_WINDOWS_TABLE} (ticker, lo, hi) VALUES (:t, :lo, :hi)"),
                   [{"t": t, "lo": lo.isoformat(), "hi": hi.isoformat()} for t, lo, hi in merged])
    q = text(f"SELECT d.ticker, d.day, d.close FROM {_WINDOWS_TABLE} w JOIN daily_closes d "
             "ON d.ticker = w.ticker AND d.day BETWEEN w.lo AND w.hi").columns(ticker=String, day=Date, close=Float)
    closes: dict[str, list] = {}
    for tk, d, c in db.execute(q):
        closes.setdefault(tk, []).append((d, c))
    db.execute(text(f"DELETE FROM {_WINDOWS_TABLE}"))
    closes[BENCHMARK] = [(d, c) for d, c in db.execute(
        select(DailyClose.day, DailyClose.close).where(DailyClose.ticker == BENCHMARK))]
    for rows in closes.values():
        rows.sort()
    return closes


def _moves(db: Session, today: date) -> tuple[dict, int, datetime | None, tuple | None]:
    """trade id -> TradeMove | None, (fiyat satırı sayısı, son alma zamanı). Sonuç, işlem ve fiyat tablolarının imzasıyla
    anahtarlanıp bellekte tutulur (tek kayıt; M10.32). M10.33: yalnız gereken fiyat pencereleri yüklenir."""
    if not inspect(db.get_bind()).has_table(DailyClose.__tablename__):
        return {t.id: None for t in db.scalars(select(CongressTrade))}, 0, None, None
    key = (str(db.get_bind().url), today, *_trade_signature(db), *_price_signature(db))
    with _MOVES_LOCK:  # açılıştaki ısıtma sürerken gelen istek ikinci kez hesaplamaz, onu bekler
        if key not in _MOVES_CACHE:
            _MOVES_CACHE.clear()
            _TOP_CACHE.clear()
            _MOVES_CACHE[key] = _compute_moves(db, today, key)
        return (*_MOVES_CACHE[key], key)


def _compute_moves(db: Session, today: date, key: tuple) -> tuple:
    rows = db.execute(select(CongressTrade.id, CongressTrade.ticker, CongressTrade.asset_type_code, CongressTrade.transaction_type,
                             CongressTrade.transaction_date)).all()
    closes = _load_closes(db, price_windows([r[1:] for r in rows], today))
    moves = {i: trade_move(tk, at, tt, td, closes, today) for i, tk, at, tt, td in rows}
    count = db.scalar(select(func.count()).select_from(DailyClose)) or 0  # yalnız yeniden hesaplamada (yavaş sayım)
    return moves, count, key[-1]


def warm_top_members_cache(session_factory) -> None:
    """M10.33: backend açılınca sıralamayı arka planda hesaplar; ilk tıklama beklemez. Hata sessizce yutulmaz, loglanır;
    istek yolu yine kendi hesabını yapabilir."""
    try:
        with session_factory() as db:
            top_members(db=db, limit=10, min_trades=MIN_TRADES)  # ekranın istediği varsayılan yanıt da hazırlanır
    except Exception:  # noqa: BLE001 - ısıtma isteğe bağlıdır
        logger.exception("Kongre sıralama önbelleği ısıtılamadı")


@router.get("/top-members", response_model=CongressTopMembersOut)
def top_members(
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=20),
    min_trades: int = Query(MIN_TRADES, ge=5, le=100),
):
    """M10.31: members ranked by average post-trade move vs SPY (see TOP_NOTICE); their trades newest filing first."""
    today = datetime.now(UTC).date()
    moves, price_rows, fetched_at, data_key = _moves(db, today)
    cache_key = (data_key, limit, min_trades)
    if cache_key in _TOP_CACHE:  # M10.33: aynı veriyle hazır yanıt (veri değişince _moves önbelleği siler)
        return _TOP_CACHE[cache_key]
    pairs = db.execute(select(CongressTrade, CongressFiling).join(CongressFiling, CongressTrade.filing_id == CongressFiling.id)).all()
    by_member: dict[tuple, list] = {}
    for t, f in pairs:
        by_member.setdefault(_member_key(f), []).append((t, f))
    scores = [(_member_key(f), moves[t.id].score_pct) for t, f in pairs if moves[t.id]]
    ranked = rank_members(scores, min_trades=min_trades, limit=limit)
    eligible = len(rank_members(scores, min_trades=min_trades, limit=10**6))
    scored_dates = [t.transaction_date for t, _ in pairs if moves[t.id]]

    members = []
    for i, m in enumerate(ranked, 1):
        rows = sorted(by_member[m.key], key=lambda p: (p[1].filed_date or date.min, p[0].transaction_date or date.min,
                                                       p[0].filing_id, -p[0].row_index), reverse=True)
        trades = []
        for t, f in rows:
            mv = moves[t.id]
            extra = ({"base_date": mv.base_date, "end_date": mv.end_date, "return_pct": mv.return_pct,
                      "benchmark_return_pct": mv.benchmark_return_pct, "relative_pct": mv.relative_pct, "score_pct": mv.score_pct}
                     if mv else {})
            trades.append(_trade_out(t, f, CongressMovedTradeOut, **extra))
        f0 = rows[0][1]
        members.append(CongressTopMember(rank=i, member_name=_member_name(f0), chamber=f0.chamber, state_district=f0.state_district,
                                         scored_trades=m.scored, total_trades=len(rows), avg_score_pct=m.avg_score_pct,
                                         hit_rate=m.hit_rate, trades=trades))
    out = CongressTopMembersOut(
        members=members, horizon_days=HORIZON_DAYS, min_trades=min_trades, benchmark=BENCHMARK, eligible_members=eligible,
        period_from=min(scored_dates, default=None), period_to=max(scored_dates, default=None), price_rows=price_rows,
        prices_fetched_at=fetched_at, notice=TOP_NOTICE, method=TOP_METHOD)
    if data_key is not None:
        _TOP_CACHE[cache_key] = out
    return out
