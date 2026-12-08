from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.schemas.schemas import PollutionIncidentIn, PollutionIncidentOut, DebrisDetectionOut
from app.models.models import PollutionIncident, DebrisDetection
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.storage import save_upload
from app.services.geo import point_geojson
from app.services.alerts import evaluate_pollution_incident
from app.ai.debris_detector import detect_debris

router = APIRouter(prefix="/pollution", tags=["pollution"])


@router.get("/incidents", response_model=List[PollutionIncidentOut])
def list_incidents(incident_type: Optional[str] = None, severity: Optional[str] = None, status: Optional[str] = None, db: Session = Depends(get_db), current=Depends(get_current_user)):
    q = db.query(PollutionIncident)
    if incident_type: q = q.filter(PollutionIncident.incident_type == incident_type)
    if severity: q = q.filter(PollutionIncident.severity == severity)
    if status: q = q.filter(PollutionIncident.status == status)
    return q.order_by(PollutionIncident.observed_at.desc()).limit(500).all()


@router.post("/incidents", response_model=PollutionIncidentOut)
def create_incident(payload: PollutionIncidentIn, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    inc = PollutionIncident(**payload.model_dump(), reported_by=current.id)
    inc.location_geojson = point_geojson(inc.latitude, inc.longitude)
    db.add(inc)
    db.commit()
    db.refresh(inc)
    evaluate_pollution_incident(db, inc)
    log_action(db, user_id=current.id, action="create", resource_type="pollution_incident", resource_id=inc.id, request=request)
    return inc


@router.patch("/incidents/{inc_id}", response_model=PollutionIncidentOut)
def update_incident(inc_id: int, status: Optional[str] = None, response_notes: Optional[str] = None, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    inc = db.get(PollutionIncident, inc_id)
    if not inc: raise HTTPException(status_code=404, detail="Not found")
    if status: inc.status = status
    if response_notes is not None: inc.response_notes = response_notes
    db.commit(); db.refresh(inc)
    log_action(db, user_id=current.id, action="update", resource_type="pollution_incident", resource_id=inc.id, request=request)
    return inc


@router.post("/detect")
async def detect_debris_endpoint(incident_id: Optional[int] = None, file: UploadFile = File(...), db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    content = await file.read()
    from pathlib import Path as _P
    import uuid, os
    from app.core.config import settings
    ext = os.path.splitext(file.filename or '')[1].lower() or '.bin'
    _dir = _P(settings.UPLOAD_DIR) / 'images'
    _dir.mkdir(parents=True, exist_ok=True)
    path = str(_dir / f"{uuid.uuid4().hex}{ext}").replace('\\','/')
    with open(path, 'wb') as f: f.write(content)
    result = detect_debris(content)
    rec = DebrisDetection(
        incident_id=incident_id, image_path=path,
        model_name=result["model_name"], model_version=result.get("model_version"),
        detections=result["detections"], detection_count=result["detection_count"],
        verification_status="unverified", created_by=current.id,
    )
    db.add(rec); db.commit(); db.refresh(rec)
    log_action(db, user_id=current.id, action="ai_detect", resource_type="debris_detection", resource_id=rec.id, request=request)
    return {"result": result, "record_id": rec.id, "image_path": path, "verification_status": "unverified"}


@router.get("/detections", response_model=List[DebrisDetectionOut])
def list_detections(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(DebrisDetection).order_by(DebrisDetection.created_at.desc()).limit(200).all()


@router.patch("/detections/{det_id}/verify")
def verify_detection(det_id: int, status: str, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist")), request: Request = None):
    rec = db.get(DebrisDetection, det_id)
    if not rec: raise HTTPException(status_code=404, detail="Not found")
    if status not in {"unverified","pending_review","verified","rejected"}: raise HTTPException(status_code=400, detail="Invalid status")
    rec.verification_status = status
    db.commit()
    log_action(db, user_id=current.id, action="verify", resource_type="debris_detection", resource_id=rec.id, detail={"status":status}, request=request)
    return {"ok": True}
