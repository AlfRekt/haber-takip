import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db import Base, get_db, make_engine
from app.main import create_app
from app.seed import seed_demo


@pytest.fixture(autouse=True)
def _default_provider_is_mock(monkeypatch):
    """M10.8: testler yerel `backend/.env`'den bağımsızdır. Bu bilgisayarda ANALYSIS_PROVIDER=ollama (M10.7) olsa da testlerin
    varsayılanı `.env.example` ile aynı (mock). Başka varsayılan isteyen test bunu kendi monkeypatch'iyle değiştirir."""
    from app.config import settings
    monkeypatch.setattr(settings, "analysis_provider", "mock")
    monkeypatch.setattr(settings, "ollama_autostart", False)  # M10.38: testler gerçek Ollama süreci başlatmasın


@pytest.fixture()
def session_factory(tmp_path):
    # File DB with a normal pool, like production (app.db.make_engine). A shared in-memory StaticPool
    # connection was used by the test thread (open session) and TestClient's worker thread at once.
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture()
def db(session_factory):
    with session_factory() as s:
        seed_demo(s)
        yield s


@pytest.fixture()
def api(session_factory, db):
    app = create_app()

    def override():
        with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override
    return TestClient(app)
