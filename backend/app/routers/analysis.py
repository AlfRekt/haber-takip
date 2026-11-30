"""M3.3: olay analizi uçları. Sağlayıcı yalnızca ayarlardan seçilir (şimdilik yalnızca 'mock'); anahtar/ücretli çağrı yok."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..analysis import service
from ..analysis.mock import MockProvider
from ..analysis.provider import AnalysisProvider
from ..analysis.providers.ollama import OllamaProvider
from ..analysis.schema import EventAnalysis, ProviderInfo
from ..config import settings
from ..db import get_db
from ..regroup import resolve_event_id

router = APIRouter(prefix="/api")

FAILURE_STATUS = {"quota": 429, "auth": 503, "model_not_found": 503, "unavailable": 502, "invalid_output": 502, "unexpected": 502}


def make_ollama() -> OllamaProvider:
    return OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                          num_predict=settings.ollama_num_predict, timeout=settings.ollama_timeout_seconds)


# ad -> argümansız üretici. Mock korunur (DEMO). Harici (3. taraf) sağlayıcı yoktur; yerel Ollama yalnızca 127.0.0.1.
PROVIDERS = {"mock": MockProvider, "ollama": make_ollama}


def get_provider(provider: str | None = Query(None, description="mock | ollama (varsayılan: ANALYSIS_PROVIDER)")) -> AnalysisProvider:
    name = provider or settings.analysis_provider
    factory = PROVIDERS.get(name)
    if factory is None:
        code = 422 if provider else 503
        raise HTTPException(code, f"Analiz sağlayıcısı '{name}' yapılandırılmadı; yalnızca: {', '.join(PROVIDERS)}.")
    try:
        p = factory()
    except ValueError as exc:  # ör. loopback dışı OLLAMA_BASE_URL → sağlayıcı oluşmaz
        raise HTTPException(503, f"Sağlayıcı '{name}' yapılandırma hatası: {exc}")
    if p.external and not settings.analysis_external_enabled:
        raise HTTPException(503, "Harici AI sağlayıcısı için ANALYSIS_EXTERNAL_ENABLED kapalı (ve kaynak izin kaydı gerekir).")
    return p


@router.get("/analysis/providers", response_model=list[ProviderInfo])
def list_providers():
    """Arayüz için: kullanılabilir sağlayıcılar. Yerel model için yalnızca sunucuya/model listesine bakılır (analiz üretilmez)."""
    out = []
    for name, factory in PROVIDERS.items():
        default = name == settings.analysis_provider
        try:
            p = factory()
        except ValueError as exc:
            out.append(ProviderInfo(name=name, label=name, model="", is_demo=False, external=False, default=default, available=False, detail=str(exc)))
            continue
        ok, detail = p.status() if hasattr(p, "status") else (True, None)
        label = "Mock sağlayıcı (DEMO)" if p.is_demo else (f"Yerel model: {p.model}" if not p.external else f"{p.name}: {p.model}")
        out.append(ProviderInfo(name=name, label=label, model=p.model, is_demo=p.is_demo, external=p.external, default=default,
                                available=ok, detail=detail))
    return out


@router.get("/events/{event_id}/analysis", response_model=EventAnalysis)
def get_analysis(event_id: int, db: Session = Depends(get_db), provider: AnalysisProvider = Depends(get_provider)):
    """Kayıtlı analizi döner (sağlayıcı çağrılmaz). Yoksa 404."""
    event_id = resolve_event_id(db, event_id)
    try:
        a = service.latest(db, event_id, provider)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except service.NotAnalyzable as exc:
        raise HTTPException(422, str(exc))
    if a is None:
        raise HTTPException(404, "Bu olay için analiz henüz üretilmedi.")
    return a


@router.post("/events/{event_id}/analysis", response_model=EventAnalysis)
def create_analysis(event_id: int, db: Session = Depends(get_db), provider: AnalysisProvider = Depends(get_provider)):
    """Analizi üretir veya aynı girdi için önbellekten döner."""
    event_id = resolve_event_id(db, event_id)
    try:
        return service.generate(db, event_id, provider)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except service.NotAnalyzable as exc:
        raise HTTPException(422, str(exc))
    except service.AnalysisProviderFailure as exc:  # mesaj servis katmanında maskelendi; önbelleğe yazılmadı
        raise HTTPException(FAILURE_STATUS.get(exc.kind, 502), f"AI sağlayıcı hatası ({exc.kind}): {exc.message}")
