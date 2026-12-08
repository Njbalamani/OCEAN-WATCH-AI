from sqlalchemy.orm import Session
from fastapi import Request
from app.models.models import AuditLog


def log_action(db: Session, *, user_id: int | None, action: str, resource_type: str, resource_id: str | None = None, detail: dict | None = None, request: Request | None = None):
    ip = request.client.host if request and request.client else None
    entry = AuditLog(user_id=user_id, action=action, resource_type=resource_type, resource_id=str(resource_id) if resource_id is not None else None, detail=detail, ip_address=ip)
    db.add(entry)
    db.commit()
