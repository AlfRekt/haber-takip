from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


class Base(DeclarativeBase):
    pass


def make_engine(url: str):
    kwargs = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {}
    return create_engine(url, **kwargs)


engine = make_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_columns(eng) -> None:
    """Alembic gelene kadar: M1'de oluşmuş SQLite dosyasına yeni nullable kolonları ekler."""
    insp = inspect(eng)
    if "source_articles" in insp.get_table_names():
        cols = {c["name"] for c in insp.get_columns("source_articles")}
        if "title" not in cols:
            with eng.begin() as conn:
                conn.execute(text("ALTER TABLE source_articles ADD COLUMN title VARCHAR(500)"))
