import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.websocket import room_manager


@pytest.fixture(autouse=True)
def clean_state():
    storage.clear()
    room_manager.clear()
    yield
    storage.clear()
    room_manager.clear()


@pytest.fixture
def client():
    return TestClient(app)
