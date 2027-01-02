import json
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.services import auth_service

PROTECTED = [
    ("GET", "/auth/current-user"),
    ("GET", "/activity"),
    ("GET", "/alerts"),
    ("GET", "/insight"),
    ("GET", "/dashboard"),
    ("POST", "/alerts/action"),
    ("POST", "/alerts/demo/seed"),
    ("POST", "/ingest/activity"),
    ("POST", "/ingest/batch"),
    ("GET", "/ingest/batch"),
    ("POST", "/simulate/start"),
    ("POST", "/simulate/stop"),
    ("GET", "/simulate/status"),
]


@pytest.mark.parametrize("role", ["caregiver", "supervisor", "family"])
def test_login_sticks(client, auth, role):
    response = client.get("/auth/current-user", headers=auth(role))
    assert response.status_code == 200
    assert response.json()["role"] == role


@pytest.mark.parametrize(
    "email, password",
    [("sarah@example.com", "wrong"), ("nobody@example.com", "password123"), ("sarah@example.com", "")],
)
def test_bad_login_is_rejected(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 401


def test_password_is_never_returned(client, auth):
    login = client.post(
        "/auth/login", json={"email": "sarah@example.com", "password": "password123"}
    )
    current = client.get("/auth/current-user", headers=auth("caregiver"))
    for text in (login.text, current.text):
        assert "password" not in text
        assert "scrypt" not in text


def test_passwords_are_stored_hashed():
    stored = json.loads(auth_service.USERS_FILE.read_text())
    for user in stored + auth_service.DEFAULT_USERS:
        assert "password" not in user
        assert user["password_hash"].startswith("scrypt$")


def test_default_users_can_log_in(tmp_path, monkeypatch):
    monkeypatch.setattr(auth_service, "USERS_FILE", tmp_path / "users.json")
    for user in auth_service.DEFAULT_USERS:
        assert auth_service.authenticate_user(user["email"], "password123")


def test_password_hash_round_trip():
    first = auth_service.hash_password("secret")
    assert first != auth_service.hash_password("secret")  # salted
    assert auth_service.verify_password("secret", first)
    assert not auth_service.verify_password("other", first)
    assert not auth_service.verify_password("", "")


def make_token(secret=None, **claims):
    payload = {
        "sub": "user_supervisor_001",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        **claims,
    }
    payload = {key: value for key, value in payload.items() if value is not None}
    return jwt.encode(payload, secret or auth_service._token_secret(), algorithm="HS256")


def bad_tokens():
    old_format = "user_supervisor_001:2026-01-01T00:00:00:11111111-1111-1111-1111-111111111111"
    unsigned = jwt.encode(
        {"sub": "user_supervisor_001", "exp": 9999999999}, key=None, algorithm="none"
    )
    return {
        "garbage": "junk",
        "old format": old_format,
        "unsigned": unsigned,
        "wrong key": make_token(secret="x" * 32),
        "expired": make_token(exp=datetime.now(timezone.utc) - timedelta(seconds=1)),
        "no expiry": make_token(exp=None),
        "unknown user": make_token(sub="nobody"),
    }


def test_valid_handmade_token_is_accepted(client):
    """Makes sure the bad tokens below fail for the reason they are meant to"""
    headers = {"Authorization": f"Bearer {make_token()}"}
    assert client.get("/auth/current-user", headers=headers).status_code == 200


@pytest.mark.parametrize("name", list(bad_tokens()))
def test_bad_tokens_are_rejected(client, name):
    headers = {"Authorization": f"Bearer {bad_tokens()[name]}"}
    assert client.get("/auth/current-user", headers=headers).status_code == 401


def test_changed_token_is_rejected(client, auth):
    header, _, signature = auth("family")["Authorization"].removeprefix("Bearer ").split(".")
    payload = make_token().split(".")[1]  # claims to be the supervisor
    headers = {"Authorization": f"Bearer {header}.{payload}.{signature}"}
    assert client.get("/auth/current-user", headers=headers).status_code == 401


def test_temporary_secret_is_used_when_none_is_set(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET_KEY", " ")
    assert len(auth_service._token_secret()) >= 64
    token = auth_service.generate_session_token("user_family_001")
    assert auth_service.validate_session_token(token)["role"] == "family"


@pytest.mark.parametrize("method, path", PROTECTED)
def test_protected_routes_need_a_token(client, method, path):
    assert client.request(method, path).status_code == 401
    headers = {"Authorization": "Bearer junk"}
    assert client.request(method, path, headers=headers).status_code == 401


def test_every_route_is_protected_or_deliberately_public(client):
    """Fails when someone adds a route and forgets to decide who may call it"""
    public = {("POST", "/auth/login"), ("POST", "/auth/logout"), ("GET", "/health"), ("GET", "/gemini/status")}
    routes = {
        (method.upper(), path)
        for path, methods in client.get("/openapi.json").json()["paths"].items()
        for method in methods
        if path != "/{full_path}"
    }
    assert routes == public | set(PROTECTED)
