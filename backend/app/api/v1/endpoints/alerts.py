from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.schemas.schemas import AlertOut, AlertUpdate
from app.models.models import EnvironmentalAlert
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.get("", response_model=List[AlertOut])
def list_alerts(status: Optional[str]=None, severity: Optional[str]=None, db: Session = Depends(get_db), current=Depends(get_current_user)):
    q = db.query(EnvironmentalAlert)
    if status: q = q.filter(EnvironmentalAlert.status == status)
    if severity: q = q.filter(EnvironmentalAlert.severity == severity)
    return q.order_by(EnvironmentalAlert.created_at.desc()).limit(500).all()

@router.patch("/{alert_id}", response_model=AlertOut)
def update_alert(alert_id: int, payload: AlertUpdate, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    a = db.get(EnvironmentalAlert, alert_id)
    if not a: raise HTTPException(status_code=404, detail="Not found")
    if payload.status not in {"open","acknowledged","resolved"}:
        raise HTTPException(status_code=400, detail="Invalid status")
    a.status = payload.status
    db.commit(); db.refresh(a)
    log_action(db, user_id=current.id, action="update", resource_type="alert", resource_id=a.id, detail={"status":a.status}, request=request)
    return a
