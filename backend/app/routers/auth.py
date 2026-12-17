from __future__ import annotations

import hmac
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import get_db
from app.core.dependencies import AuthContext, get_auth_context, require_csrf
from app.core.security import (
    clear_session_cookies,
    dummy_verify,
    hash_password,
    issue_pre_auth_csrf,
    issue_session,
    normalize_username,
    password_needs_rehash,
    validate_password,
    verify_password,
)
from app.models import User, UserSession
from app.routers.serializers import public_user
from app.schemas.auth import LoginRequest, PasswordChangeRequest, SetupRequest
from app.services.audit import record_event

router = APIRouter(prefix="/api/auth", tags=["authentication"])
_USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_.-]{3,32}$")


def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _limiter_key(request: Request, username: str) -> tuple[str, str]:
    client_ip = request.client.host if request.client else "unknown"
    return f"login-ip:{client_ip}", f"login-user:{username[:32]}"


def _require_pre_auth_csrf(request: Request) -> None:
    settings = _settings(request)
    cookie_token = request.cookies.get(settings.csrf_cookie_name)
    header_token = request.headers.get("x-csrf-token")
    if not cookie_token or not header_token or not hmac.compare_digest(cookie_token, header_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed.")


@router.get("/status")
def auth_status(request: Request, response: Response, db: Session = Depends(get_db)) -> dict[str, bool | str]:
    user_exists = db.scalar(select(User.id).limit(1)) is not None
    settings = _settings(request)
    if not request.cookies.get(settings.csrf_cookie_name):
        issue_pre_auth_csrf(response, settings)
    response.headers["Cache-Control"] = "no-store"
    setup_open = not user_exists and (
        settings.owner_setup_token is not None or settings.app_env != "production"
    )
    return {
        "setup_required": not user_exists,
        "setup_open": setup_open,
        "setup_token_required": settings.owner_setup_token is not None or settings.app_env == "production",
        "login_available": user_exists,
        "csrf_cookie_name": settings.csrf_cookie_name,
    }


@router.post("/setup", status_code=status.HTTP_201_CREATED)
def setup_owner(
    payload: SetupRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    _require_pre_auth_csrf(request)
    setup_ip = request.client.host if request.client else "unknown"
    setup_allowed, setup_retry = request.app.state.setup_limiter.check(f"owner-setup:{setup_ip}")
    if not setup_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many owner setup attempts. Try again later.",
            headers={"Retry-After": str(setup_retry)},
        )
    settings = _settings(request)
    if db.scalar(select(User.id).limit(1)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Owner setup has already been completed.")

    if settings.owner_setup_token:
        if not payload.setup_token or not hmac.compare_digest(payload.setup_token, settings.owner_setup_token):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The owner setup token is invalid.")
    elif settings.app_env == "production":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Owner setup is locked. Configure OWNER_SETUP_TOKEN or use the deployment-time owner credentials.",
        )

    try:
        username = normalize_username(payload.username)
        validate_password(payload.password)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error

    user = User(
        username=username,
        password_hash=hash_password(payload.password),
        role="owner",
        is_active=True,
        must_change_password=False,
    )
    db.add(user)
    try:
        db.flush()
        record_event(
            db,
            actor_user_id=user.id,
            action="owner.setup.completed",
            summary="Initial owner account created.",
            target_type="user",
            target_id=user.id,
        )
        db.commit()
        db.refresh(user)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Owner setup has already been completed.") from error

    issue_session(db, user, response, settings)
    request.app.state.setup_limiter.clear(f"owner-setup:{setup_ip}")
    response.headers["Cache-Control"] = "no-store"
    return {"user": public_user(user), "message": "Owner account created."}


@router.post("/login")
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    _require_pre_auth_csrf(request)
    settings = _settings(request)
    try:
        username = normalize_username(payload.username)
    except ValueError:
        username = payload.username.strip().casefold()[:32]

    limiter = request.app.state.login_limiter
    ip_key, username_key = _limiter_key(request, username)
    ip_allowed, ip_retry = limiter.check(ip_key)
    username_allowed, username_retry = limiter.check(username_key)
    if not ip_allowed or not username_allowed:
        retry_after = max(ip_retry, username_retry)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many sign-in attempts. Try again later.",
            headers={"Retry-After": str(retry_after)},
        )

    user = db.scalar(select(User).where(User.username == username)) if _USERNAME_PATTERN.fullmatch(payload.username.strip()) else None
    valid = verify_password(payload.password, user.password_hash) if user else False
    if user is None:
        dummy_verify(payload.password)
    if user is None or not user.is_active or not valid:
        record_event(
            db,
            actor_user_id=user.id if user else None,
            action="auth.login.failed",
            summary="A sign-in attempt was rejected.",
            target_type="user" if user else None,
            target_id=user.id if user else None,
            details={"reason": "invalid_credentials"},
            severity="warning",
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")

    if password_needs_rehash(user.password_hash):
        user.password_hash = hash_password(payload.password)

    record_event(
        db,
        actor_user_id=user.id,
        action="auth.login.succeeded",
        summary="Signed in successfully.",
        target_type="user",
        target_id=user.id,
    )
    issue_session(db, user, response, settings)
    limiter.clear(ip_key)
    limiter.clear(username_key)
    response.headers["Cache-Control"] = "no-store"
    return {"user": public_user(user)}


@router.get("/me")
def me(auth: AuthContext = Depends(get_auth_context)) -> dict[str, object]:
    return {"user": public_user(auth.user)}


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> None:
    auth.session.revoked_at = datetime.now(timezone.utc)
    record_event(
        db,
        actor_user_id=auth.user.id,
        action="auth.logout",
        summary="Signed out.",
        target_type="user",
        target_id=auth.user.id,
    )
    db.commit()
    clear_session_cookies(response, _settings(request))
    response.headers["Cache-Control"] = "no-store"


@router.post("/change-password")
def change_password(
    payload: PasswordChangeRequest,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    if not verify_password(payload.current_password, auth.user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
    try:
        validate_password(payload.new_password)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    if hmac.compare_digest(payload.current_password, payload.new_password):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Choose a different password.")

    auth.user.password_hash = hash_password(payload.new_password)
    auth.user.must_change_password = False
    now = datetime.now(timezone.utc)
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == auth.user.id, UserSession.id != auth.session.id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    record_event(
        db,
        actor_user_id=auth.user.id,
        action="auth.password.changed",
        summary="Account password changed; other active sessions were revoked.",
        target_type="user",
        target_id=auth.user.id,
    )
    db.commit()
    return {"message": "Password updated. Other sessions have been signed out."}
