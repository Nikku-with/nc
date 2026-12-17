from __future__ import annotations

from fastapi.testclient import TestClient

from conftest import csrf_headers, owner_setup


def test_regular_user_cannot_read_control_plane_host_metrics(client):
    owner_setup(client)
    created = client.post(
        "/api/admin/users",
        headers=csrf_headers(client),
        json={"username": "server_owner", "password": "temporary-server-pass-777", "role": "user"},
    )
    assert created.status_code == 201, created.text

    user_client = TestClient(client.app)
    try:
        user_client.get("/api/auth/status")
        login = user_client.post(
            "/api/auth/login",
            headers=csrf_headers(user_client),
            json={"username": "server_owner", "password": "temporary-server-pass-777"},
        )
        assert login.status_code == 200
        changed = user_client.post(
            "/api/auth/change-password",
            headers=csrf_headers(user_client),
            json={"current_password": "temporary-server-pass-777", "new_password": "user-account-password-7788"},
        )
        assert changed.status_code == 200

        dashboard = user_client.get("/api/dashboard")
        assert dashboard.status_code == 200
        payload = dashboard.json()
        assert payload["server_counts"]["total"] == 0
        assert payload["host_metrics"]["scope"] == "restricted"
        assert payload["host_metrics"]["cpu_percent"] is None
        assert payload["metrics_history"] == []
        assert user_client.get("/api/system/metrics").status_code == 403
        assert all(event["action"] != "admin.user.created" for event in payload["recent_activity"])
    finally:
        user_client.close()
