import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core import database
from app.utils import logger


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_log = tmp_path / "actions_log.jsonl"

    monkeypatch.setattr(database, "ACTION_LOG", test_log)
    monkeypatch.setattr(logger, "ACTION_LOG", test_log)

    database.reset_data()

    with TestClient(app) as test_client:
        yield test_client

    database.reset_data()