from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import AuditEvent


def record_event(
    db: Session,
    *,
    actor_user_id: str | None,
    action: str,
    summary: str,
    target_type: str | None = None,
    target_id: str | None = None,
    details: dict[str, Any] | None = None,
    severity: str = "info",
) -> AuditEvent:
    event = AuditEvent(
        actor_user_id=actor_user_id,
        action=action,
        summary=summary,
        target_type=target_type,
        target_id=target_id,
        details=details or {},
        severity=severity,
    )
    db.add(event)
    return event
