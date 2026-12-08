from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.schemas import OrganizationIn, OrganizationOut
from app.models.models import ResearchOrganization, AuditLog
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/organizations", response_model=List[OrganizationOut])
def list_orgs(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(ResearchOrganization).order_by(ResearchOrganization.name).all()

@router.post("/organizations", response_model=OrganizationOut)
def create_org(payload: OrganizationIn, db: Session = Depends(get_db), current=Depends(require_roles("admin")), request: Request=None):
    org = ResearchOrganization(**payload.model_dump())
    db.add(org); db.commit(); db.refresh(org)
    log_action(db, user_id=current.id, action="create", resource_type="organization", resource_id=org.id, request=request)
    return org

@router.get("/audit-logs")
def list_audit_logs(limit: int = 200, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist"))):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(min(limit,1000)).all()
    return [{"id":r.id,"user_id":r.user_id,"action":r.action,"resource_type":r.resource_type,"resource_id":r.resource_id,"detail":r.detail,"ip_address":r.ip_address,"created_at":r.created_at} for r in rows]
