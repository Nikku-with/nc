from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import AuthContext, require_admin, require_full_access
from app.models import AuditEvent, Server, User
from app.routers.serializers import isoformat
from app.services.monitoring import append_sample, collect_host_metrics

router = APIRouter(prefix="/api", tags=["panel"])


def _scope_servers(auth: AuthContext) -> bool:
    return auth.user.role in {"owner", "admin"}


def _event_payload(event: AuditEvent) -> dict[str, Any]:
    return {
        "id": event.id,
        "action": event.action,
        "summary": event.summary,
        "target_type": event.target_type,
        "target_id": event.target_id,
        "severity": event.severity,
        "created_at": isoformat(event.created_at),
    }


def _server_payload(server: Server) -> dict[str, Any]:
    return {
        "id": server.id,
        "name": server.name,
        "runtime": server.runtime,
        "status": server.status,
        "limits": {
            "cpu_millicores": server.cpu_limit_millicores,
            "memory_mb": server.memory_limit_mb,
            "disk_mb": server.disk_limit_mb,
        },
        "created_at": isoformat(server.created_at),
    }


def _server_filter(auth: AuthContext) -> Iterable[Any]:
    if _scope_servers(auth):
        return ()
    return (Server.owner_user_id == auth.user.id,)


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, Any]:
    database_state = "connected"
    try:
        db.execute(select(User.id).limit(1)).all()
    except Exception:  # Health responses should report the failure, not leak driver details.
        db.rollback()
        database_state = "unavailable"
    return {
        "status": "ok" if database_state == "connected" else "degraded",
        "database": database_state,
        "hosting_runtime": {
            "available": False,
            "adapter": "not_configured",
            "message": "Isolated workload provisioning is not enabled in this milestone.",
        },
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/dashboard")
def dashboard(
    request: Request,
    auth: AuthContext = Depends(require_full_access),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    filters = _server_filter(auth)
    def count_for(*criteria: Any) -> int:
        query = select(func.count(Server.id))
        for criterion in (*filters, *criteria):
            query = query.where(criterion)
        return int(db.scalar(query) or 0)

    if auth.user.role in {"owner", "admin"}:
        metrics = collect_host_metrics(request.app.state.settings.data_dir)
        append_sample(request.app.state.metrics_history, metrics)
        metrics_history = list(request.app.state.metrics_history)
    else:
        metrics = {
            "sampled_at": datetime.now(timezone.utc).isoformat(),
            "scope": "restricted",
            "cpu_percent": None,
            "memory": {"percent": None, "used_bytes": None, "total_bytes": None},
            "disk": {"percent": None, "used_bytes": None, "total_bytes": None},
            "network": {"bytes_received": None, "bytes_sent": None},
            "process_memory_bytes": None,
            "uptime_seconds": None,
        }
        metrics_history = []
    activity_query = select(AuditEvent)
    if auth.user.role not in {"owner", "admin"}:
        activity_query = activity_query.where(AuditEvent.actor_user_id == auth.user.id)
    recent_events = db.scalars(activity_query.order_by(AuditEvent.created_at.desc()).limit(6)).all()
    return {
        "generated_at": metrics["sampled_at"],
        "server_counts": {
            "total": count_for(),
            "online": count_for(Server.status == "online"),
            "offline": count_for(Server.status == "offline"),
            "suspended": count_for(Server.status == "suspended"),
            "error": count_for(Server.status == "error"),
        },
        "host_metrics": metrics,
        "metrics_history": metrics_history,
        "hosting_runtime": {
            "available": False,
            "adapter": "not_configured",
            "message": "Connect an isolated container runtime adapter before provisioning servers.",
        },
        "recent_activity": [_event_payload(event) for event in recent_events],
    }


@router.get("/servers")
def list_servers(
    auth: AuthContext = Depends(require_full_access),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    query = select(Server).order_by(Server.created_at.desc())
    for criterion in _server_filter(auth):
        query = query.where(criterion)
    servers = db.scalars(query.limit(200)).all()
    return {
        "items": [_server_payload(server) for server in servers],
        "provisioning_available": False,
        "message": "No container runtime adapter is configured. Existing inventory can be viewed, but lifecycle actions are disabled.",
    }


@router.get("/activity")
def list_activity(
    auth: AuthContext = Depends(require_full_access),
    db: Session = Depends(get_db),
    limit: int = Query(default=40, ge=1, le=100),
) -> dict[str, Any]:
    query = select(AuditEvent)
    if auth.user.role not in {"owner", "admin"}:
        query = query.where(AuditEvent.actor_user_id == auth.user.id)
    events = db.scalars(query.order_by(AuditEvent.created_at.desc()).limit(limit)).all()
    return {"items": [_event_payload(event) for event in events]}


@router.get("/system/metrics")
def system_metrics(
    request: Request,
    auth: AuthContext = Depends(require_admin),
) -> dict[str, Any]:
    metrics = collect_host_metrics(request.app.state.settings.data_dir)
    append_sample(request.app.state.metrics_history, metrics)
    return {"current": metrics, "history": list(request.app.state.metrics_history)}
