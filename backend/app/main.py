from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import db as dbmod
from .config import settings
from .models import Base
from .routers import events
from .seed import seed_demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(dbmod.engine)
    dbmod.ensure_columns(dbmod.engine)
    if settings.seed_demo_data:
        with dbmod.SessionLocal() as session:
            seed_demo(session)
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
    return app


app = create_app()
