from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from app.main import create_app
from conftest import csrf_headers, owner_setup


def test_first_owner_setup_is_one_time_and_uses_secure_cookie(client):
    status_response = client.get("/api/auth/status")
    assert status_response.status_code == 200
    assert status_response.json() == {
        "setup_required": True,
        "setup_open": True,
        "setup_token_required": True,
        "login_available": False,
        "csrf_cookie_name": "bxn_csrf",
    }

    response = client.post(
        "/api/auth/setup",
        headers=csrf_headers(client),
        json={"username": "Nikku", "password": "correct-horse-battery-99", "setup_token": "test-one-time-token"},
    )
    assert response.status_code == 201
    assert response.json()["user"]["role"] == "owner"
    assert "password_hash" not in response.text
    assert client.cookies.get("bxn_session")
    assert client.cookies.get("bxn_csrf")
    assert "HttpOnly" in response.headers.get("set-cookie", "")
    assert client.get("/api/auth/me").json()["user"]["username"] == "nikku"

    second_attempt = client.post(
        "/api/auth/setup",
        headers=csrf_headers(client),
        json={"username": "other", "password": "correct-horse-battery-99", "setup_token": "test-one-time-token"},
    )
    assert second_attempt.status_code == 409
    assert client.get("/api/auth/status").json()["setup_required"] is False


def test_setup_token_is_required_when_configured(client):
    client.get("/api/auth/status")
    response = client.post(
        "/api/auth/setup",
        headers=csrf_headers(client),
        json={"username": "owner", "password": "long-and-unique-test-pass", "setup_token": "wrong"},
    )
    assert response.status_code == 403
    assert client.get("/api/auth/status").json()["setup_required"] is True


def test_setup_is_closed_without_token_in_production(settings):
    production = replace(settings, app_env="production", owner_setup_token=None)
    app = create_app(production)
    with TestClient(app) as client:
        status_response = client.get("/api/auth/status").json()
        assert status_response["setup_required"] is True
        assert status_response["setup_open"] is False
        assert status_response["setup_token_required"] is True
        response = client.post(
            "/api/auth/setup",
            headers=csrf_headers(client),
            json={"username": "owner", "password": "long-and-unique-test-pass"},
        )
        assert response.status_code == 503


def test_authentication_requires_csrf_and_revokes_other_sessions(client):
    owner_setup(client)
    second_session = TestClient(client.app)
    try:
        second_session.get("/api/auth/status")
        login_response = second_session.post(
            "/api/auth/login",
            headers=csrf_headers(second_session),
            json={"username": "nikku", "password": "correct-horse-battery-99"},
        )
        assert login_response.status_code == 200
        assert second_session.get("/api/auth/me").status_code == 200

        no_csrf = client.post(
            "/api/auth/change-password",
            json={"current_password": "correct-horse-battery-99", "new_password": "new-unique-password-123"},
        )
        assert no_csrf.status_code == 403

        changed = client.post(
            "/api/auth/change-password",
            headers=csrf_headers(client),
            json={"current_password": "correct-horse-battery-99", "new_password": "new-unique-password-123"},
        )
        assert changed.status_code == 200
        assert client.get("/api/auth/me").status_code == 200
        assert second_session.get("/api/auth/me").status_code == 401
        assert client.post(
            "/api/auth/login",
            headers=csrf_headers(client),
            json={"username": "nikku", "password": "new-unique-password-123"},
        ).status_code == 200
        logout = client.post("/api/auth/logout", headers=csrf_headers(client))
        assert logout.status_code == 204
        assert client.get("/api/auth/me").status_code == 401
    finally:
        second_session.close()


def test_owner_protection_and_admin_user_management(client):
    owner = owner_setup(client)
    headers = csrf_headers(client)

    created = client.post(
        "/api/admin/users",
        headers=headers,
        json={"username": "bot_operator", "password": "temporary-user-password-77", "role": "user"},
    )
    assert created.status_code == 201, created.text
    new_user = created.json()["user"]
    assert new_user["must_change_password"] is True

    # The read-only list works with the session but does not require a CSRF header.
    listed = client.get("/api/admin/users")
    assert listed.status_code == 200
    assert listed.json()["total"] == 2

    owner_suspend = client.patch(
        f"/api/admin/users/{owner['id']}/status",
        headers=csrf_headers(client),
        json={"is_active": False},
    )
    assert owner_suspend.status_code == 403
    owner_delete = client.delete(f"/api/admin/users/{owner['id']}", headers=csrf_headers(client))
    assert owner_delete.status_code == 403

    suspended = client.patch(
        f"/api/admin/users/{new_user['id']}/status",
        headers=csrf_headers(client),
        json={"is_active": False},
    )
    assert suspended.status_code == 200
    assert suspended.json()["user"]["is_active"] is False

    restored = client.patch(
        f"/api/admin/users/{new_user['id']}/status",
        headers=csrf_headers(client),
        json={"is_active": True},
    )
    assert restored.status_code == 200
    assert restored.json()["user"]["is_active"] is True


def test_dashboard_reports_real_host_data_and_empty_inventory(client):
    owner_setup(client)
    response = client.get("/api/dashboard")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["server_counts"] == {"total": 0, "online": 0, "offline": 0, "suspended": 0, "error": 0}
    assert data["host_metrics"]["scope"] == "panel-host"
    assert "cpu_percent" in data["host_metrics"]
    assert data["hosting_runtime"]["available"] is False
    assert data["metrics_history"]
    assert data["recent_activity"][0]["action"] == "owner.setup.completed"


def test_bootstrapped_owner_must_change_password(settings):
    configured = replace(
        settings,
        owner_setup_token=None,
        initial_owner_username="Nikku",
        initial_owner_password="deployment-owner-pass-88",
    )
    app = create_app(configured)
    with TestClient(app) as client:
        client.get("/api/auth/status")
        response = client.post(
            "/api/auth/login",
            headers=csrf_headers(client),
            json={"username": "Nikku", "password": "deployment-owner-pass-88"},
        )
        assert response.status_code == 200
        assert response.json()["user"]["must_change_password"] is True
        assert client.get("/api/dashboard").status_code == 428

        changed = client.post(
            "/api/auth/change-password",
            headers=csrf_headers(client),
            json={"current_password": "deployment-owner-pass-88", "new_password": "replacement-owner-password-42"},
        )
        assert changed.status_code == 200
        assert client.get("/api/dashboard").status_code == 200
