from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..ingestion.runner import build_adapters
from ..ingestion.schedule import NON_ATTEMPT_STATUSES, SCHEDULE, SUCCESS_STATUSES, freshness
from ..models import IngestionRun
from ..schemas import RunOut, SourceStatus

router = APIRouter(prefix="/api")


def _latest(db: Session, *where) -> IngestionRun | None:
    return db.scalar(select(IngestionRun).where(*where).order_by(IngestionRun.id.desc()).limit(1))


@router.get("/sources/status", response_model=list[SourceStatus])
def sources_status(db: Session = Depends(get_db), now: datetime | None = None):
    """Her sağlayıcının yapılandırma, son çalışma ve güncellik durumu. Hiçbir anahtar/değer döndürülmez.

    `now` yalnızca test/tekrar üretilebilirlik içindir (verilmezse şimdiki UTC zamanı)."""
    now = now or datetime.now(UTC)
    out = []
    for a in build_adapters(settings, http_factory=None):  # HTTP istemcisi kurulmaz: ağ isteği yok
        mine = IngestionRun.provider == a.name
        run = _latest(db, mine)
        attempt = _latest(db, mine, IngestionRun.status.not_in(NON_ATTEMPT_STATUSES))
        success = _latest(db, mine, IngestionRun.status.in_(SUCCESS_STATUSES))
        error = _latest(db, mine, IngestionRun.status.not_in(NON_ATTEMPT_STATUSES + SUCCESS_STATUSES))
        sched = SCHEDULE.get(a.name)
        stale_h = sched.stale_after_h if sched else None
        configured = a.is_configured()
        out.append(SourceStatus(
            name=a.name, display_name=a.display_name, configured=configured,
            config_hint=None if configured else a.config_hint, terms_url=a.terms_url,
            min_run_interval_minutes=a.min_run_interval_minutes,
            last_run=RunOut.model_validate(run, from_attributes=True) if run else None,
            freshness=freshness(configured=configured, last_success_at=success.finished_at if success else None,
                                last_attempt_status=attempt.status if attempt else None, stale_after_h=stale_h, now=now),
            stale_after_hours=stale_h,
            last_success_at=success.finished_at if success else None,
            last_error_at=error.finished_at if error else None,
            last_error_message=error.message if error else None,
        ))
    return out
