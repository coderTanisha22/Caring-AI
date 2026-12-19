"""serve_spa must never serve a file from outside frontend/dist."""

import asyncio
from urllib.parse import unquote

import pytest
from fastapi import FastAPI

from app.main import mount_frontend


@pytest.fixture
def spa(tmp_path):
    dist = tmp_path / "frontend" / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("INDEX")
    (dist / "robots.txt").write_text("ROBOTS")
    (tmp_path / "secret.txt").write_text("SECRET")
    (tmp_path / "frontend" / "dist-old").mkdir()
    (tmp_path / "frontend" / "dist-old" / "secret.txt").write_text("SECRET")
    (dist / "link.txt").symlink_to(tmp_path / "secret.txt")

    app = FastAPI()
    mount_frontend(app, dist)
    return app, tmp_path


def get(app, raw_path):
    """Send the path exactly as given. HTTP clients would tidy up the ../ parts first."""
    messages = []

    request = [{"type": "http.request", "body": b"", "more_body": False}]

    async def receive():
        if request:
            return request.pop()
        await asyncio.Event().wait()  # the client stays connected and sends nothing more

    async def send(message):
        messages.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": unquote(raw_path),  # what uvicorn does
        "raw_path": raw_path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [],
        "client": ("test", 1),
        "server": ("test", 80),
    }
    asyncio.run(app(scope, receive, send))
    status = messages[0]["status"]
    return status, b"".join(m.get("body", b"") for m in messages[1:]).decode()


def test_serves_files_inside_dist(spa):
    app, _ = spa
    assert get(app, "/robots.txt") == (200, "ROBOTS")


@pytest.mark.parametrize("path", ["/", "/settings", "/some/unknown/page"])
def test_unknown_routes_get_index(spa, path):
    app, _ = spa
    assert get(app, path) == (200, "INDEX")


@pytest.mark.parametrize(
    "path",
    [
        "/../../secret.txt",
        "/%2e%2e/%2e%2e/secret.txt",
        "/..%2f..%2fsecret.txt",
        "/nothing/../../../secret.txt",
        "/../dist-old/secret.txt",  # shares the "dist" prefix
        "/link.txt",  # symlink that leaves dist
        "/{absolute}/secret.txt",
        "/%2f{absolute}/secret.txt",
        "//etc/os-release",
        "/%2fetc/os-release",
        "/%00",
        "/" + "a" * 5000,
    ],
)
def test_files_outside_dist_are_not_served(spa, path):
    app, tmp_path = spa
    assert get(app, path.replace("{absolute}", str(tmp_path))) == (200, "INDEX")


def test_assets_mount_does_not_leak(spa):
    app, _ = spa
    _, body = get(app, "/assets/../../../secret.txt")
    assert "SECRET" not in body
