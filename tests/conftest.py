import pytest

from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.setenv(
        "CP_ANALYTICS_DB",
        str(tmp_path / "test.db"),
    )

    init_db()

    with TestClient(app) as test_client:
        yield test_client