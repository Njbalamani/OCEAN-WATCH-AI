from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.schemas import SensorIn, SensorOut, SensorEventIn, SensorEventOut
from app.models.models import MonitoringSensor, SensorEvent
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.geo import point_geojson
from app.services.alerts import evaluate_sensor_event

router = APIRouter(prefix="/sensors", tags=["sensors"])

@router.get("", response_model=List[SensorOut])
def list_sensors(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(MonitoringSensor).order_by(MonitoringSensor.name).all()

@router.post("", response_model=SensorOut)
def create_sensor(payload: SensorIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    s = MonitoringSensor(**payload.model_dump())
    if s.latitude is not None and s.longitude is not None:
        s.location_geojson = point_geojson(s.latitude, s.longitude)
    db.add(s); db.commit(); db.refresh(s)
    log_action(db, user_id=current.id, action="create", resource_type="sensor", resource_id=s.id, request=request)
    return s

@router.patch("/{sensor_id}", response_model=SensorOut)
def update_sensor(sensor_id: int, payload: SensorIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    s = db.get(MonitoringSensor, sensor_id)
    if not s: raise HTTPException(status_code=404, detail="Not found")
    for k,v in payload.model_dump().items(): setattr(s,k,v)
    if s.latitude is not None and s.longitude is not None:
        s.location_geojson = point_geojson(s.latitude, s.longitude)
    db.commit(); db.refresh(s)
    log_action(db, user_id=current.id, action="update", resource_type="sensor", resource_id=s.id, request=request)
    return s

@router.get("/events", response_model=List[SensorEventOut])
def list_events(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(SensorEvent).order_by(SensorEvent.created_at.desc()).limit(500).all()

@router.post("/events", response_model=SensorEventOut)
def create_event(payload: SensorEventIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    if not db.get(MonitoringSensor, payload.sensor_id):
        raise HTTPException(status_code=400, detail="Sensor not found")
    ev = SensorEvent(**payload.model_dump())
    db.add(ev); db.commit(); db.refresh(ev)
    evaluate_sensor_event(db, ev)
    log_action(db, user_id=current.id, action="create", resource_type="sensor_event", resource_id=ev.id, request=request)
    return ev
