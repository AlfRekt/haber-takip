from sqlalchemy import create_engine, inspect, text

from app.db import ensure_columns


def test_ensure_columns_adds_title_to_m1_database():
    eng = create_engine("sqlite://")
    with eng.begin() as c:
        c.execute(text("CREATE TABLE source_articles (id INTEGER PRIMARY KEY, url VARCHAR(1000))"))
    ensure_columns(eng)
    ensure_columns(eng)  # tekrar çalıştırmak hata vermemeli
    assert "title" in {c["name"] for c in inspect(eng).get_columns("source_articles")}
