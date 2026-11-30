"""M5.4: read-only Congress disclosure API. No score, ranking, totals, net buy/sell or estimated amounts:
filings are delayed and may be incomplete; they are not a real-time portfolio and not an investment signal."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..congress_match import event_tickers
from ..db import get_db
from ..ingestion.house_ptr_pdf import FAILING_STATUS, TRANSACTION_TYPES
from ..models import CongressFiling, CongressTrade, Event
from ..regroup import resolve_event_id
from ..schemas import (CongressReviewItem, CongressTradeOut, CongressTradePage, EventCongressTradeOut,
                       EventCongressTradePage)

router = APIRouter(prefix="/api/congress")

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
        owner_inferred=t.owner_inferred, description_raw=t.description_raw, source_doc_id=f.source_doc_id,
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


@router.get("/review", response_model=list[CongressReviewItem])
def manual_review(db: Session = Depends(get_db)):
    """Documents a human has to check: scanned/partly unparseable, or permanently failing downloads."""
    rows = func.count(CongressTrade.id)
    stmt = (select(CongressFiling, rows).outerjoin(CongressTrade, CongressTrade.filing_id == CongressFiling.id)
            .where(CongressFiling.parse_status.in_(REVIEW_STATUSES))
            .group_by(CongressFiling.id)
            .order_by(CongressFiling.filed_date.desc().nulls_last(), CongressFiling.id.desc()))
    return [
        CongressReviewItem(
            id=f.id, chamber=f.chamber, member_name=_member_name(f), state_district=f.state_district,
            source_doc_id=f.source_doc_id, filed_date=f.filed_date, document_url=f.document_url,
            document_format=f.document_format, parse_status=f.parse_status, parse_notes=f.parse_notes,
            download_attempts=f.download_attempts or 0, parsed_at=f.parsed_at, trade_rows=n,
        )
        for f, n in db.execute(stmt)
    ]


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
