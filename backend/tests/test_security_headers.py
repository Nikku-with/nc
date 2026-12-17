from __future__ import annotations

from dataclasses import replace

from fastapi.testclient import TestClient

from app.main import create_app


def test_production_cookies_and_frame_policy(settings):
    production = replace(settings, app_env="production", cookie_secure=True, cookie_samesite="lax")
    app = create_app(production)
    with TestClient(app) as client:
        status = client.get("/api/auth/status")
        assert status.status_code == 200
        set_cookie = status.headers.get("set-cookie", "")
        assert "Secure" in set_cookie
        assert "SameSite=lax" in set_cookie

        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.headers["x-frame-options"] == "DENY"
        assert "frame-ancestors 'none'" in health.headers["content-security-policy"]
