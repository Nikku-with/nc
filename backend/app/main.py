from __future__ import annotations

import logging
from collections import deque
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.config import Settings
from app.core.database import Base, build_engine, build_session_factory
from app.core.security import hash_password, normalize_username
from app.models import User
from app.routers import admin, auth, dashboard
from app.services.audit import record_event
from app.services.rate_limit import SlidingWindowLimiter

logger = logging.getLogger("bhavy_x_nik")


def _bootstrap_owner(session_factory: Any, settings: Settings) -> None:
    if not settings.initial_owner_username and not settings.initial_owner_password:
        return
    if not settings.initial_owner_username or not settings.initial_owner_password:
        logger.warning("Initial owner bootstrap was skipped: both owner environment variables are required.")
        return

    db = session_factory()
    try:
        if db.scalar(select(User.id).limit(1)) is not None:
            return
        username = normalize_username(settings.initial_owner_username)
        user = User(
            username=username,
            password_hash=hash_password(settings.initial_owner_password),
            role="owner",
            is_active=True,
            must_change_password=True,
        )
        db.add(user)
        db.flush()
        record_event(
            db,
            actor_user_id=user.id,
            action="owner.setup.bootstrap",
            summary="Initial owner account created from deployment environment.",
            target_type="user",
            target_id=user.id,
        )
        db.commit()
        logger.info("Initial owner account was created; change its password at first sign-in.")
    except IntegrityError:
        db.rollback()
        # A concurrent app process may have completed first-run setup.
    except ValueError:
        db.rollback()
        logger.error("Initial owner bootstrap was skipped because the configured username or password is invalid.")
    finally:
        db.close()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        settings.data_dir.mkdir(parents=True, exist_ok=True)
        if settings.auto_create_schema:
            Base.metadata.create_all(bind=engine)
        _bootstrap_owner(session_factory, settings)
        yield
        engine.dispose()

    app = FastAPI(
        title="BHAVY X NIK API",
        version="0.1.0",
        description="Secure control-plane foundation for isolated bot hosting.",
        docs_url="/api/docs" if settings.app_env != "production" else None,
        redoc_url=None,
        openapi_url="/api/openapi.json" if settings.app_env != "production" else None,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.login_limiter = SlidingWindowLimiter(settings.login_rate_limit, settings.login_rate_window_seconds)
    app.state.setup_limiter = SlidingWindowLimiter(6, 300)
    app.state.metrics_history = deque(maxlen=60)

    app.include_router(auth.router)
    app.include_router(dashboard.router)
    app.include_router(admin.router)

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next: Any):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        if settings.app_env == "production":
            response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        frame_ancestors = "'none'" if settings.app_env == "production" else "*"
        response.headers.setdefault("Content-Security-Policy", f"default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors {frame_ancestors}; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self' ws: wss:")
        return response

    if settings.static_dir and (settings.static_dir / "index.html").is_file():
        static_root = settings.static_dir.resolve()
        assets_dir = static_root / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{file_path:path}", include_in_schema=False)
        async def serve_spa(file_path: str) -> FileResponse:
            if file_path == "api" or file_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not found.")
            candidate = (static_root / file_path).resolve()
            if static_root in candidate.parents and candidate.is_file():
                return FileResponse(candidate)
            return FileResponse(static_root / "index.html")

    return app


app = create_app()
