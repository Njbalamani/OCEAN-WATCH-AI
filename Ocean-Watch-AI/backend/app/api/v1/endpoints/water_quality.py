from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.schemas.schemas import WaterQualityIn, WaterQualityOut
from app.models.models import WaterQualityReading
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.alerts import evaluate_water_quality

router = APIRouter(prefix="/water-quality", tags=["water_quality"])

@router.get("", response_model=List[WaterQualityOut])
def list_readings(sensor_id: Optional[int]=None, limit: int=500, db: Session = Depends(get_db), current=Depends(get_current_user)):
    q = db.query(WaterQualityReading)
    if sensor_id: q = q.filter(WaterQualityReading.sensor_id == sensor_id)
    return q.order_by(WaterQualityReading.recorded_at.desc()).limit(min(limit,2000)).all()

@router.post("", response_model=WaterQualityOut)
def create_reading(payload: WaterQualityIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    rec = WaterQualityReading(**payload.model_dump())
    db.add(rec); db.commit(); db.refresh(rec)
    evaluate_water_quality(db, rec)
    log_action(db, user_id=current.id, action="create", resource_type="water_quality_reading", resource_id=rec.id, request=request)
    return rec

@router.post("/ingest", response_model=WaterQualityOut)
def ingest_reading(payload: WaterQualityIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    """Authenticated sensor ingestion endpoint. For real gateways, use a service account token/API gateway."""
    rec = WaterQualityReading(**payload.model_dump())
    rec.source = payload.source or "sensor_api"
    db.add(rec); db.commit(); db.refresh(rec)
    evaluate_water_quality(db, rec)
    log_action(db, user_id=current.id, action="ingest", resource_type="water_quality_reading", resource_id=rec.id, detail={"source":rec.source}, request=request)
    return rec
