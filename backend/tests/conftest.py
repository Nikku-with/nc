from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    return Settings(
        app_env="development",
        database_url=f"sqlite:///{tmp_path / 'panel-test.db'}",
        data_dir=tmp_path / "data",
        static_dir=None,
        session_cookie_name="bxn_session",
        csrf_cookie_name="bxn_csrf",
        session_ttl_hours=24,
        cookie_secure=False,
        cookie_samesite="lax",
        auto_create_schema=True,
        owner_setup_token="test-one-time-token",
        initial_owner_username=None,
        initial_owner_password=None,
        login_rate_limit=5,
        login_rate_window_seconds=60,
        upload_max_bytes=1024 * 1024,
    )


@pytest.fixture
def client(settings):
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client


def owner_setup(client, password: str = "correct-horse-battery-99") -> dict:
    client.get("/api/auth/status")
    response = client.post(
        "/api/auth/setup",
        headers=csrf_headers(client),
        json={"username": "Nikku", "password": password, "setup_token": "test-one-time-token"},
    )
    assert response.status_code == 201, response.text
    return response.json()["user"]


def csrf_headers(client) -> dict[str, str]:
    token = client.cookies.get("bxn_csrf")
    assert token
    return {"X-CSRF-Token": token}
