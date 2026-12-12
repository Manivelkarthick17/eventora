from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import create_db_engine, create_session_factory


def test_database_engine_executes_query():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        engine.dispose()


def test_sqlite_foreign_keys_are_enabled():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            result = connection.execute(text("PRAGMA foreign_keys"))
            assert result.scalar_one() == 1
    finally:
        engine.dispose()


def test_session_factory_creates_database_session():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        session_factory = create_session_factory(engine)

        with session_factory() as session:
            assert isinstance(session, Session)
            result = session.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        engine.dispose()


def test_database_persists_data(tmp_path):
    database_path = tmp_path / "test_eventora.db"
    database_url = f"sqlite:///{database_path.as_posix()}"

    engine = create_db_engine(database_url)

    try:
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE sample (id INTEGER PRIMARY KEY)"))
            connection.execute(text("INSERT INTO sample (id) VALUES (1)"))
    finally:
        engine.dispose()

    reopened_engine = create_db_engine(database_url)

    try:
        with reopened_engine.connect() as connection:
            result = connection.execute(text("SELECT id FROM sample"))
            assert result.scalar_one() == 1
    finally:
        reopened_engine.dispose()
