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


_NEW_COLUMNS = {
    "source_articles": [
        ("title", "VARCHAR(500)"),
        ("provider", "VARCHAR(40)"),
        ("external_id", "VARCHAR(300)"),
        ("published_at_estimated", "BOOLEAN NOT NULL DEFAULT 0"),
        ("url_is_identity", "BOOLEAN NOT NULL DEFAULT 1"),
        ("attached_by_rule", "BOOLEAN NOT NULL DEFAULT 0"),
    ],
    "events": [
        ("kind", "VARCHAR(20) NOT NULL DEFAULT 'event'"),
        ("classification_note", "VARCHAR(400)"),
        ("tickers", "JSON NOT NULL DEFAULT '[]'"),  # M5.6
    ],
    "merge_suggestions": [  # M10.10: insan onayı / reddi
        ("status", "VARCHAR(20) NOT NULL DEFAULT 'pending'"),
        ("decided_at", "DATETIME"),
    ],
    "ingestion_runs": [  # M10.13: per-feed results (NULL for older runs and single-unit sources)
        ("units", "JSON"),
    ],
    "congress_filings": [  # M5.3
        ("content_sha256", "VARCHAR(64)"),
        ("parser_version", "VARCHAR(20)"),
        ("parsed_at", "DATETIME"),
        ("download_attempts", "INTEGER NOT NULL DEFAULT 0"),  # M5.4
    ],
}

# events.kind ilk kez eklendiğinde mevcut CANLI kayıtlar türüne göre bir kez sınıflandırılır (demo dokunulmaz).
_KIND_BACKFILL = [
    "UPDATE events SET kind='document', importance_score=0, score_factors='[]' "
    "WHERE is_demo=0 AND event_type IN ('periodic_report','foreign_issuer_report')",
    "UPDATE events SET kind='indicator', importance_score=0, score_factors='[]' "
    "WHERE is_demo=0 AND event_type='energy_data'",
]


def ensure_columns(eng) -> None:
    """Alembic gelene kadar: eski SQLite dosyalarına sonradan eklenen kolonları ekler (idempotent,
    mevcut veriyi silmez)."""
    insp = inspect(eng)
    for table, columns in _NEW_COLUMNS.items():
        if table not in insp.get_table_names():
            continue
        existing = {c["name"] for c in insp.get_columns(table)}
        with eng.begin() as conn:
            for name, ddl in columns:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
                    if (table, name) == ("events", "kind"):
                        for stmt in _KIND_BACKFILL:
                            conn.execute(text(stmt))
