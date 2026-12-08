from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.schemas import HabitatIn, HabitatOut, HabitatAssessmentIn, HabitatAssessmentOut
from app.models.models import MarineHabitat, HabitatAssessment
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action

router = APIRouter(prefix="/habitats", tags=["habitats"])

@router.get("", response_model=List[HabitatOut])
def list_habitats(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(MarineHabitat).order_by(MarineHabitat.name).all()

@router.post("", response_model=HabitatOut)
def create_habitat(payload: HabitatIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    h = MarineHabitat(**payload.model_dump())
    db.add(h); db.commit(); db.refresh(h)
    log_action(db, user_id=current.id, action="create", resource_type="habitat", resource_id=h.id, request=request)
    return h

@router.get("/assessments", response_model=List[HabitatAssessmentOut])
def list_assessments(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(HabitatAssessment).order_by(HabitatAssessment.assessed_at.desc()).limit(500).all()

@router.post("/assessments", response_model=HabitatAssessmentOut)
def create_assessment(payload: HabitatAssessmentIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    if not db.get(MarineHabitat, payload.habitat_id):
        raise HTTPException(status_code=400, detail="Habitat not found")
    a = HabitatAssessment(**payload.model_dump())
    db.add(a); db.commit(); db.refresh(a)
    # update habitat condition label
    hab = db.get(MarineHabitat, payload.habitat_id)
    if hab and payload.condition_label:
        hab.condition = payload.condition_label
        db.commit()
    log_action(db, user_id=current.id, action="create", resource_type="habitat_assessment", resource_id=a.id, request=request)
    return a
