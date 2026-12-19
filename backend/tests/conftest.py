import os

# Set before the app is imported. These win over any local .env file, so the
# tests never use a real key or the network.
os.environ["GEMINI_ENABLED"] = "false"
os.environ["GEMINI_API_KEY"] = ""
os.environ["AUTH_SECRET_KEY"] = "test-secret-that-is-at-least-32-bytes-long"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import alert_service
from app.services.simulator import simulator

EMAILS = {
    "caregiver": "sarah@example.com",
    "supervisor": "michael@example.com",
    "family": "emily@example.com",
}


@pytest.fixture(autouse=True)
def clean_state():
    """The simulator and the resolved alerts are global, so restore them after each test"""
    events = list(simulator._events)
    yield
    simulator._events.clear()
    simulator._events.extend(events)
    alert_service._resolved_alerts.clear()
    alert_service._demo_alert_enabled = False


@pytest.fixture
def client():
    # raise_server_exceptions=False: see the 500 response a real client would get
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def auth(client):
    """auth("supervisor") returns the headers of that logged-in demo user"""

    def headers(role):
        response = client.post(
            "/auth/login", json={"email": EMAILS[role], "password": "password123"}
        )
        assert response.status_code == 200
        return {"Authorization": f"Bearer {response.json()['token']}"}

    return headers
