import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def activity_data():
    return {
        "Chess Club": {
            "description": "Chess",
            "schedule": "Friday",
            "max_participants": 5,
            "participants": ["student@example.com", "other@example.com"],
        }
    }


@pytest.fixture
def client(monkeypatch, activity_data):
    monkeypatch.setattr(app_module, "activities", activity_data)
    with TestClient(app_module.app) as test_client:
        yield test_client
