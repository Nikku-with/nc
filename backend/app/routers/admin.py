from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import AuthContext, require_admin, require_csrf
from app.core.security import hash_password, normalize_username
from app.models import Server, User, UserSession
from app.routers.serializers import public_user
from app.schemas.auth import UserCreateRequest, UserStatusRequest
from app.services.audit import record_event

router = APIRouter(prefix="/api/admin", tags=["administration"])


def _ensure_admin(auth: AuthContext) -> None:
    if auth.user.must_change_password:
        raise HTTPException(status_code=428, detail={"code": "password_change_required", "message": "Change the initial password before continuing."})
    if auth.user.role not in {"owner", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator permission required.")


@router.get("/users")
def list_users(
    auth: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _ensure_admin(auth)
    users = db.scalars(select(User).order_by(User.created_at.asc())).all()
    return {"items": [public_user(user) for user in users], "total": len(users)}


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreateRequest,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _ensure_admin(auth)
    if auth.user.role != "owner" and payload.role != "user":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins may create user accounts, but only the owner can grant admin access.")
    try:
        username = normalize_username(payload.username)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error

    user = User(
        username=username,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
        must_change_password=True,
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That username is already in use.") from error
    record_event(
        db,
        actor_user_id=auth.user.id,
        action="admin.user.created",
        summary=f"Created {payload.role} account @{username}.",
        target_type="user",
        target_id=user.id,
        details={"role": payload.role},
    )
    db.commit()
    db.refresh(user)
    return {"user": public_user(user)}


@router.patch("/users/{user_id}/status")
def set_user_status(
    user_id: str,
    payload: UserStatusRequest,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _ensure_admin(auth)
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.role == "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The owner account is protected from suspension.")
    if target.id == auth.user.id and not payload.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot suspend your own account.")
    if auth.user.role != "owner" and target.role == "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can manage admin accounts.")

    target.is_active = payload.is_active
    if not payload.is_active:
        db.execute(
            update(UserSession)
            .where(UserSession.user_id == target.id, UserSession.revoked_at.is_(None))
            .values(revoked_at=datetime.now(timezone.utc))
        )
    state = "restored" if payload.is_active else "suspended"
    record_event(
        db,
        actor_user_id=auth.user.id,
        action=f"admin.user.{state}",
        summary=f"{state.title()} account @{target.username}.",
        target_type="user",
        target_id=target.id,
        details={"is_active": payload.is_active},
        severity="warning" if not payload.is_active else "info",
    )
    db.commit()
    db.refresh(target)
    return {"user": public_user(target)}


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    auth: AuthContext = Depends(require_csrf),
    db: Session = Depends(get_db),
) -> None:
    _ensure_admin(auth)
    if auth.user.role != "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can delete accounts.")
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.role == "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The owner account cannot be deleted.")
    if target.id == auth.user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete your own account.")
    owned_servers = int(db.scalar(select(func.count(Server.id)).where(Server.owner_user_id == target.id)) or 0)
    if owned_servers:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This account still owns server records. Transfer or remove those records before deleting the account.",
        )

    record_event(
        db,
        actor_user_id=auth.user.id,
        action="admin.user.deleted",
        summary=f"Deleted account @{target.username}.",
        target_type="user",
        target_id=target.id,
        details={"role": target.role},
        severity="warning",
    )
    db.delete(target)
    db.commit()
    return None
