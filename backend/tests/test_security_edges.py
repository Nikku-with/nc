from __future__ import annotations

from fastapi.testclient import TestClient

from conftest import csrf_headers, owner_setup


def test_login_throttling_and_failed_attempt_audit(client):
    owner_setup(client)
    for _ in range(5):
        response = client.post(
            "/api/auth/login",
            headers=csrf_headers(client),
            json={"username": "nikku", "password": "not-the-correct-password"},
        )
        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid username or password."

    limited = client.post(
        "/api/auth/login",
        headers=csrf_headers(client),
        json={"username": "nikku", "password": "not-the-correct-password"},
    )
    assert limited.status_code == 429
    assert int(limited.headers["retry-after"]) > 0

    events = client.get("/api/activity?limit=100").json()["items"]
    failed = [event for event in events if event["action"] == "auth.login.failed"]
    assert len(failed) == 5
    assert all("password" not in event["summary"].lower() for event in failed)


def test_admin_cannot_grant_privileges_or_manage_owner(client):
    owner = owner_setup(client)
    created = client.post(
        "/api/admin/users",
        headers=csrf_headers(client),
        json={"username": "trusted_admin", "password": "temp-admin-password-777", "role": "admin"},
    )
    assert created.status_code == 201, created.text
    admin_user = created.json()["user"]

    admin_client = TestClient(client.app)
    try:
        admin_client.get("/api/auth/status")
        login = admin_client.post(
            "/api/auth/login",
            headers=csrf_headers(admin_client),
            json={"username": "trusted_admin", "password": "temp-admin-password-777"},
        )
        assert login.status_code == 200
        assert login.json()["user"]["must_change_password"] is True

        # The first login is intentionally restricted until the temporary password changes.
        assert admin_client.get("/api/admin/users").status_code == 428
        change = admin_client.post(
            "/api/auth/change-password",
            headers=csrf_headers(admin_client),
            json={"current_password": "temp-admin-password-777", "new_password": "new-admin-password-7788"},
        )
        assert change.status_code == 200

        escalation = admin_client.post(
            "/api/admin/users",
            headers=csrf_headers(admin_client),
            json={"username": "another_admin", "password": "temporary-another-password-1", "role": "admin"},
        )
        assert escalation.status_code == 403

        protected_owner = admin_client.patch(
            f"/api/admin/users/{owner['id']}/status",
            headers=csrf_headers(admin_client),
            json={"is_active": False},
        )
        assert protected_owner.status_code == 403
        assert admin_client.get("/api/admin/users").status_code == 200
    finally:
        admin_client.close()
