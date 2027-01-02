from datetime import datetime, timedelta, timezone

import pytest

from app.api import router as router_module
from app.services.gemini_client import log_gemini_startup_status
from app.services.simulator import simulator

ROLE_ROUTES = [
    ("GET", "/activity"),
    ("GET", "/alerts"),
    ("GET", "/insight"),
    ("GET", "/dashboard"),
    ("POST", "/alerts/demo/seed"),
]


@pytest.mark.parametrize("method, path", ROLE_ROUTES)
def test_invalid_role_is_400(client, auth, method, path):
    response = client.request(method, path, params={"role": "bogus"}, headers=auth("supervisor"))
    assert response.status_code == 400


@pytest.mark.parametrize("method, path", ROLE_ROUTES)
def test_role_parameter_cannot_change_your_role(client, auth, method, path):
    response = client.request(method, path, params={"role": "supervisor"}, headers=auth("family"))
    assert response.status_code == 403


def test_role_comes_from_the_logged_in_user(client, auth, monkeypatch):
    seen = []
    monkeypatch.setattr(router_module, "get_alerts_data", lambda role: seen.append(role) or [])
    for role in ("caregiver", "supervisor", "family"):
        assert client.get("/alerts", headers=auth(role)).status_code == 200
    assert client.get("/alerts?role=Family", headers=auth("family")).status_code == 200
    assert seen == ["caregiver", "supervisor", "family", "family"]


def test_errors_do_not_expose_exception_text(client, auth, monkeypatch):
    def fail(role):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(router_module, "get_dashboard_data", fail)
    response = client.get("/dashboard", headers=auth("caregiver"))
    assert response.status_code == 500
    assert "secret detail" not in response.text


def test_seed_then_reject_demo_alert(client, auth):
    headers = auth("supervisor")
    alert_id = client.post("/alerts/demo/seed", headers=headers).json()["id"]
    assert alert_id in [a["id"] for a in client.get("/alerts", headers=headers).json()]

    body = {"alert_id": alert_id, "action": "reject"}
    assert client.post("/alerts/action", json=body, headers=headers).status_code == 200
    assert alert_id not in [a["id"] for a in client.get("/alerts", headers=headers).json()]


def test_only_supervisors_seed_and_family_cannot_act(client, auth):
    for role in ("caregiver", "family"):
        assert client.post("/alerts/demo/seed", headers=auth(role)).status_code == 403
    body = {"alert_id": 1, "action": "approve"}
    assert client.post("/alerts/action", json=body, headers=auth("family")).status_code == 403
    assert client.post("/alerts/action", json=body, headers=auth("caregiver")).status_code == 200


def ingest(client, auth, **fields):
    body = {"resident_id": "resident_001", "activity_level": 50, **fields}
    return client.post("/ingest/activity", json=body, headers=auth("caregiver"))


@pytest.mark.parametrize(
    "fields, event_type",
    [
        ({}, "movement"),
        ({"activity_level": 5}, "idle"),
        ({"activity_type": "sleep", "activity_level": 2}, "idle"),
        ({"activity_type": "routine_event"}, "routine_event"),
    ],
)
def test_ingested_event_reaches_detection(client, auth, fields, event_type):
    assert ingest(client, auth, **fields).status_code == 200
    assert simulator.get_recent_events(1)[0]["event_type"] == event_type
    # Detection reads every stored event, so a malformed one would break this
    assert client.get("/dashboard", headers=auth("caregiver")).status_code == 200


def test_ingest_accepts_timestamp_without_timezone(client, auth):
    naive = datetime.now(timezone.utc).replace(tzinfo=None).isoformat()
    assert ingest(client, auth, timestamp=naive).status_code == 200
    assert client.get("/alerts", headers=auth("caregiver")).status_code == 200


def test_ingest_rejects_bad_input(client, auth):
    future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    assert ingest(client, auth, timestamp=future).status_code == 400
    assert ingest(client, auth, resident_id="").status_code == 400
    assert ingest(client, auth, activity_level=101).status_code == 422


def batch_ingest(client, auth, activities):
    return client.post(
        "/ingest/batch",
        json={"resident_id": "resident_001", "activities": activities},
        headers=auth("caregiver"),
    )


def test_batch_ingest_accepts_events(client, auth):
    response = batch_ingest(client, auth, [{"activity_level": 50}, {"activity_level": 5}])
    assert response.status_code == 200
    assert response.json() == {"accepted": 2, "rejected": []}


def test_batch_ingest_rejects_an_oversized_batch_before_recording(client, auth, monkeypatch):
    recorded = []
    monkeypatch.setattr(simulator, "add_activity_event", recorded.append)
    response = batch_ingest(client, auth, [{"activity_level": 50}] * 101)
    assert response.status_code == 422
    assert recorded == []


def test_batch_ingest_records_only_valid_items(client, auth, monkeypatch):
    recorded = []
    monkeypatch.setattr(simulator, "add_activity_event", recorded.append)
    monkeypatch.setattr(router_module, "MAX_CLOCK_SKEW", timedelta(0))
    response = batch_ingest(client, auth, [
        {"activity_level": 101},
        {"activity_level": 50, "resident_id": "resident_002"},
        {"activity_level": 50, "timestamp": "2099-01-01T00:00:00Z"},
        None,
    ])
    assert response.status_code == 200
    result = response.json()
    assert result["accepted"] == 1
    assert [entry["index"] for entry in result["rejected"]] == [0, 2, 3]
    assert "activity_level" in result["rejected"][0]["reason"]
    assert result["rejected"][1]["reason"] == "timestamp is in the future"
    assert len(recorded) == 1
    assert recorded[0]["resident_id"] == "resident_001"


def test_health_is_public(client):
    assert client.get("/health").json()["status"] == "healthy"


def test_gemini_status_exposes_no_key_or_path(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "abcd-fake-key-wxyz")
    response = client.get("/gemini/status")
    assert response.json()["api_key_present"] is True
    for leak in ("abcd", "wxyz", ".env"):
        assert leak not in response.text


def test_startup_log_exposes_no_key(monkeypatch, caplog):
    monkeypatch.setenv("GEMINI_API_KEY", "abcd-fake-key-wxyz")
    with caplog.at_level("INFO"):
        log_gemini_startup_status()
    assert "Gemini startup status" in caplog.text
    assert "abcd" not in caplog.text and "wxyz" not in caplog.text
