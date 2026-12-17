from __future__ import annotations

import hmac
from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import aware_utc, token_digest
from app.models import User, UserSession


@dataclass(frozen=True)
class AuthContext:
    user: User
    session: UserSession


def get_auth_context(request: Request, db: Session = Depends(get_db)) -> AuthContext:
    settings = request.app.state.settings
    raw_token = request.cookies.get(settings.session_cookie_name)
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")

    session = db.scalar(select(UserSession).where(UserSession.token_hash == token_digest(raw_token)))
    now = datetime.now(timezone.utc)
    if session is None or session.revoked_at is not None or aware_utc(session.expires_at) <= now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired. Sign in again.")

    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is unavailable.")

    # Keep last-seen data useful without writing on every single request.
    if (now - aware_utc(session.last_seen_at)).total_seconds() >= 60:
        session.last_seen_at = now
        db.commit()
    return AuthContext(user=user, session=session)


def require_csrf(request: Request, auth: AuthContext = Depends(get_auth_context)) -> AuthContext:
    settings = request.app.state.settings
    cookie_token = request.cookies.get(settings.csrf_cookie_name)
    header_token = request.headers.get("x-csrf-token")
    if not cookie_token or not header_token or not hmac.compare_digest(cookie_token, header_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed.")
    if not hmac.compare_digest(token_digest(cookie_token), auth.session.csrf_hash):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF token is no longer valid.")
    return auth


def require_full_access(auth: AuthContext = Depends(get_auth_context)) -> AuthContext:
    if auth.user.must_change_password:
        raise HTTPException(
            status_code=status.HTTP_428_PRECONDITION_REQUIRED,
            detail={"code": "password_change_required", "message": "Change the initial password before continuing."},
        )
    return auth


def require_admin(auth: AuthContext = Depends(require_full_access)) -> AuthContext:
    if auth.user.role not in {"owner", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator permission required.")
    return auth


def require_owner(auth: AuthContext = Depends(require_full_access)) -> AuthContext:
    if auth.user.role != "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Owner permission required.")
    return auth
