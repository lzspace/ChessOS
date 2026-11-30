import os

import pytest
from fastapi.testclient import TestClient

from app.db import Base, Database
from app.main import create_app
from tests.fakes import fixture_provider


@pytest.fixture
def db(tmp_path):
    # Optional dedicated PostgreSQL database for the same acceptance suite.
    url = os.getenv("TEST_DATABASE_URL", "sqlite:///" + str(tmp_path / "test.db"))
    database = Database(url)
    if os.getenv("TEST_DATABASE_URL"):
        Base.metadata.drop_all(database.engine)
    database.create_schema_for_tests()
    yield database
    database.engine.dispose()


@pytest.fixture
def client(db):
    with TestClient(create_app(db)) as client:
        client.headers["X-Requested-With"] = "ChessTrainer"
        response = client.post("/v1/auth/register", json={"username": "nutzer_a", "password": "ein-langes-testpasswort"})
        assert response.status_code == 201
        yield client


@pytest.fixture
def provider():
    provider, calls = fixture_provider()
    yield provider, calls
    provider.close()
