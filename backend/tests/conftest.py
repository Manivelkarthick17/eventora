import pytest
from fastapi.testclient import TestClient

from app.db.session import (
    create_db_engine,
    create_session_factory,
    get_db,
)
from app.main import create_app


@pytest.fixture
def test_engine():
    engine = create_db_engine("sqlite:///:memory:")

    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def test_session_factory(test_engine):
    return create_session_factory(test_engine)


@pytest.fixture
def client(test_engine, test_session_factory):
    application = create_app(database_engine=test_engine)

    def override_get_db():
        with test_session_factory() as session:
            yield session

    application.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(application) as test_client:
            yield test_client
    finally:
        application.dependency_overrides.clear()
