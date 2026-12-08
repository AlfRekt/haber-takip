"""M10.30: tahmin takibi (salt okunur). Fiyatları `python -m app.tools.track_predictions --apply` yazar; bu uç nokta ağ
isteği yapmaz, yalnız kayıtlı sonuçları ve özeti döner."""
from fastapi import APIRouter, Depends
from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Event, PredictionOutcome
from ..prediction_tracking import BENCHMARK, summarize
from ..schemas import PredictionOutcomeOut, PredictionTrackingOut

router = APIRouter(prefix="/api")


@router.get("/predictions/outcomes", response_model=PredictionTrackingOut)
def prediction_outcomes(db: Session = Depends(get_db)) -> PredictionTrackingOut:
    rows: list[PredictionOutcome] = []
    if inspect(db.get_bind()).has_table(PredictionOutcome.__tablename__):
        rows = list(db.scalars(select(PredictionOutcome).order_by(PredictionOutcome.predicted_at.desc(), PredictionOutcome.id.desc())))
    titles = dict(db.execute(select(Event.id, Event.title).where(Event.id.in_({r.event_id for r in rows}))).all()) if rows else {}
    items = [PredictionOutcomeOut(
        analysis_id=r.analysis_id, item_index=r.item_index, event_id=r.event_id, event_title=titles.get(r.event_id, ""),
        entity=r.entity, ticker=r.ticker, direction=r.direction, horizon=r.horizon, predicted_at=r.predicted_at,
        due_date=r.due_date, status=r.status, reason=r.reason, baseline_date=r.baseline_date, end_date=r.end_date,
        return_pct=r.return_pct, benchmark_return_pct=r.benchmark_return_pct, hit=r.hit, excess_hit=r.excess_hit,
        price_source=r.price_source, checked_at=r.checked_at) for r in rows]
    checked = [r.checked_at for r in rows if r.checked_at]
    return PredictionTrackingOut(items=items, **summarize(rows), benchmark=BENCHMARK, last_checked_at=max(checked) if checked else None)
