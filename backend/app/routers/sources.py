from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..ingestion.runner import build_adapters
from ..models import IngestionRun
from ..schemas import RunOut, SourceStatus

router = APIRouter(prefix="/api")


@router.get("/sources/status", response_model=list[SourceStatus])
def sources_status(db: Session = Depends(get_db)):
    """Her sağlayıcının yapılandırma ve son çalışma durumu. Hiçbir anahtar/değer döndürülmez."""
    out = []
    for a in build_adapters(settings, http_factory=None):  # HTTP istemcisi kurulmaz: ağ isteği yok
        run = db.scalar(
            select(IngestionRun).where(IngestionRun.provider == a.name).order_by(IngestionRun.id.desc()).limit(1)
        )
        configured = a.is_configured()
        out.append(SourceStatus(
            name=a.name, display_name=a.display_name, configured=configured,
            config_hint=None if configured else a.config_hint, terms_url=a.terms_url,
            min_run_interval_minutes=a.min_run_interval_minutes,
            last_run=RunOut.model_validate(run, from_attributes=True) if run else None,
        ))
    return out
