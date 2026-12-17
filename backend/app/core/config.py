from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _positive_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
        return value if value > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_url: str
    data_dir: Path
    static_dir: Path | None
    session_cookie_name: str
    csrf_cookie_name: str
    session_ttl_hours: int
    cookie_secure: bool
    cookie_samesite: str
    auto_create_schema: bool
    owner_setup_token: str | None
    initial_owner_username: str | None
    initial_owner_password: str | None
    login_rate_limit: int
    login_rate_window_seconds: int
    upload_max_bytes: int

    @classmethod
    def from_env(cls) -> "Settings":
        app_env = os.getenv("APP_ENV", "development").strip().lower()
        data_dir = Path(os.getenv("DATA_DIR", "./data")).expanduser()
        static_value = os.getenv("STATIC_DIR", "").strip()
        cookie_secure = _bool("COOKIE_SECURE", app_env == "production")
        cookie_samesite = os.getenv("COOKIE_SAMESITE", "lax").strip().lower()
        if cookie_samesite not in {"lax", "strict", "none"}:
            cookie_samesite = "lax"
        if cookie_samesite == "none" and not cookie_secure:
            raise ValueError("COOKIE_SAMESITE=none requires COOKIE_SECURE=true.")
        return cls(
            app_env=app_env,
            database_url=os.getenv("DATABASE_URL", "sqlite:///./data/bhavynik.db"),
            data_dir=data_dir,
            static_dir=Path(static_value).expanduser() if static_value else None,
            session_cookie_name=os.getenv("SESSION_COOKIE_NAME", "bxn_session"),
            csrf_cookie_name=os.getenv("CSRF_COOKIE_NAME", "bxn_csrf"),
            session_ttl_hours=_positive_int("SESSION_TTL_HOURS", 24),
            cookie_secure=cookie_secure,
            cookie_samesite=cookie_samesite,
            auto_create_schema=_bool("AUTO_CREATE_SCHEMA", app_env != "production"),
            owner_setup_token=os.getenv("OWNER_SETUP_TOKEN") or None,
            initial_owner_username=os.getenv("INITIAL_OWNER_USERNAME") or None,
            initial_owner_password=os.getenv("INITIAL_OWNER_PASSWORD") or None,
            login_rate_limit=_positive_int("LOGIN_RATE_LIMIT", 8),
            login_rate_window_seconds=_positive_int("LOGIN_RATE_WINDOW_SECONDS", 300),
            upload_max_bytes=_positive_int("UPLOAD_MAX_BYTES", 25 * 1024 * 1024),
        )
