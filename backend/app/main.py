import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import db as dbmod
from .analysis import ollama_autostart
from .config import settings
from .indicators import backfill_from_raw
from .models import Base
from .routers import analysis, congress, events, indicators, predictions, review, sources
from .seed import seed_demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(dbmod.engine)
    dbmod.ensure_columns(dbmod.engine)
    with dbmod.SessionLocal() as session:
        backfill_from_raw(session)  # M2.7: mevcut EIA ham kayıtlarından gözlem + ilk revizyon (ağsız, idempotent)
    if settings.seed_demo_data:
        with dbmod.SessionLocal() as session:
            seed_demo(session)
    # M10.33: Kongre "İlk 10 üye" sıralamasını arka planda hesapla (ilk tıklama beklemesin); açılışı geciktirmez.
    threading.Thread(target=congress.warm_top_members_cache, args=(dbmod.SessionLocal,), daemon=True,
                     name="congress-cache-warmup").start()
    # M10.38: yerel Ollama kapalıysa arka planda başlat (açılışı geciktirmez; ayar: OLLAMA_AUTOSTART).
    ollama_autostart.autostart_in_background(settings)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Piyasa İstihbarat API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
        allow_methods=["GET"],
        allow_headers=["*"],
    )
    app.include_router(events.router)
    app.include_router(sources.router)
    app.include_router(analysis.router)
    app.include_router(congress.router)
    app.include_router(indicators.router)
    app.include_router(review.router)
    app.include_router(predictions.router)
    return app


app = create_app()
