"""M10.25: gösterge REVİZYON bildirimi.

M2.7'den beri EIA revizyonları `indicator_revisions`'a kaydediliyor ama yalnız gösterge detayında görünüyordu; göstergeler
varsayılan raporda olmadığı için bir revizyon fark edilmeden geçebilirdi. Bu uç nokta son N günde TESPİT edilen revizyonları
(ilk alınan değer hariç) listeler; haftalık rapor ekranı bunları bir uyarı bandında gösterir.

Tespit zamanı kaynağın revizyon YAYIN zamanı değildir (EIA bunu vermez). Fark yalnız birim aynıysa uygulamanın hesabıdır.
"""
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..db import get_db
from ..ingestion.eia import ALL_SERIES
from ..models import IndicatorObservation, IndicatorRevision
from ..schemas import RecentRevisionOut

router = APIRouter(prefix="/api")

_TITLE_TR = {s.series_id: s.title_tr for s in ALL_SERIES}


def recent_revisions(db: Session, days: int, now: datetime | None = None) -> list[RecentRevisionOut]:
    now = now or datetime.now(UTC).replace(tzinfo=None)
    rows = db.scalars(
        select(IndicatorRevision)
        .options(selectinload(IndicatorRevision.observation).selectinload(IndicatorObservation.event))
        .where(IndicatorRevision.seq > 0, IndicatorRevision.detected_at >= now - timedelta(days=days))
        .order_by(IndicatorRevision.detected_at.desc(), IndicatorRevision.id.desc())
    ).all()
    out = []
    for r in rows:
        o = r.observation
        out.append(RecentRevisionOut(
            event_id=o.event_id, provider=o.provider, series_id=o.series_id,
            series_title=_TITLE_TR.get(o.series_id) or o.description or o.series_id, period=o.period,
            detected_at=r.detected_at, previous_value=r.previous_value_text, value=r.value_text,
            previous_units=r.previous_units, units=r.units, change_kind=r.change_kind, difference=r.difference_text,
            data_quality=r.data_quality, is_demo=bool(o.event and o.event.is_demo),
        ))
    return out


@router.get("/indicators/revisions", response_model=list[RecentRevisionOut])
def list_recent_revisions(days: int = Query(7, ge=1, le=90, description="son kaç günde TESPİT edilen revizyonlar"),
                          db: Session = Depends(get_db)):
    return recent_revisions(db, days)
