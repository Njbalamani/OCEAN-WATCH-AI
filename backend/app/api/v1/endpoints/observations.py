from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.db.session import get_db
from app.schemas.schemas import ObservationIn, ObservationOut
from app.models.models import MarineObservation
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.storage import save_upload
from app.services.geo import point_geojson

router = APIRouter(prefix="/observations", tags=["observations"])


@router.get("", response_model=List[ObservationOut])
def list_observations(
    observation_type: Optional[str] = None,
    verification_status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    current=Depends(get_current_user),
):
    q = db.query(MarineObservation)
    if observation_type:
        q = q.filter(MarineObservation.observation_type == observation_type)
    if verification_status:
        q = q.filter(MarineObservation.verification_status == verification_status)
    return q.order_by(MarineObservation.observed_at.desc()).limit(min(limit, 500)).all()


@router.post("", response_model=ObservationOut)
def create_observation(payload: ObservationIn, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    obs = MarineObservation(**payload.model_dump(), created_by=current.id)
    obs.location_geojson = point_geojson(obs.latitude, obs.longitude)
    db.add(obs)
    db.commit()
    db.refresh(obs)
    log_action(db, user_id=current.id, action="create", resource_type="observation", resource_id=obs.id, request=request)
    return obs


@router.post("/upload-image")
def upload_observation_image(file: UploadFile = File(...), current=Depends(require_roles("admin", "scientist", "analyst"))):
    path = save_upload(file, kind="images")
    return {"image_path": path}


@router.get("/{obs_id}", response_model=ObservationOut)
def get_observation(obs_id: int, db: Session = Depends(get_db), current=Depends(get_current_user)):
    obs = db.get(MarineObservation, obs_id)
    if not obs:
        raise HTTPException(status_code=404, detail="Not found")
    return obs


@router.patch("/{obs_id}/verify", response_model=ObservationOut)
def verify_observation(obs_id: int, status: str, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist")), request: Request = None):
    if status not in {"unverified", "pending_review", "verified", "rejected"}:
        raise HTTPException(status_code=400, detail="Invalid status")
    obs = db.get(MarineObservation, obs_id)
    if not obs:
        raise HTTPException(status_code=404, detail="Not found")
    obs.verification_status = status
    db.commit()
    db.refresh(obs)
    log_action(db, user_id=current.id, action="verify", resource_type="observation", resource_id=obs.id, detail={"status": status}, request=request)
    return obs
