from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.schemas.schemas import SpeciesIn, SpeciesOut, SpeciesObservationIn, SpeciesObservationOut
from app.models.models import Species, SpeciesObservation, AIClassificationResult, MarineObservation
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.storage import save_upload
from app.ai.species_classifier import classify_species_image

router = APIRouter(prefix="/species", tags=["species"])


@router.get("", response_model=List[SpeciesOut])
def list_species(q: Optional[str] = None, db: Session = Depends(get_db), current=Depends(get_current_user)):
    query = db.query(Species)
    if q:
        like = f"%{q}%"
        query = query.filter((Species.scientific_name.ilike(like)) | (Species.common_name.ilike(like)))
    return query.order_by(Species.scientific_name).limit(500).all()


@router.post("", response_model=SpeciesOut)
def create_species(payload: SpeciesIn, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist")), request: Request = None):
    if db.query(Species).filter(Species.scientific_name == payload.scientific_name).first():
        raise HTTPException(status_code=400, detail="Species already exists")
    sp = Species(**payload.model_dump())
    db.add(sp)
    db.commit()
    db.refresh(sp)
    log_action(db, user_id=current.id, action="create", resource_type="species", resource_id=sp.id, request=request)
    return sp


@router.get("/observations", response_model=List[SpeciesObservationOut])
def list_species_observations(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(SpeciesObservation).order_by(SpeciesObservation.created_at.desc()).limit(500).all()


@router.post("/observations", response_model=SpeciesObservationOut)
def create_species_observation(payload: SpeciesObservationIn, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    if not db.get(MarineObservation, payload.observation_id):
        raise HTTPException(status_code=400, detail="Observation not found")
    if payload.species_id and not db.get(Species, payload.species_id):
        raise HTTPException(status_code=400, detail="Species not found")
    rec = SpeciesObservation(**payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    log_action(db, user_id=current.id, action="create", resource_type="species_observation", resource_id=rec.id, request=request)
    return rec


@router.post("/identify")
async def identify_species(observation_id: Optional[int] = None, file: UploadFile = File(...), db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist", "analyst")), request: Request = None):
    content = await file.read()
    # save bytes to a managed path
    from pathlib import Path as _P
    import uuid, os
    from app.core.config import settings
    ext = os.path.splitext(file.filename or '')[1].lower() or '.bin'
    _dir = _P(settings.UPLOAD_DIR) / 'images'
    _dir.mkdir(parents=True, exist_ok=True)
    path = str(_dir / f"{uuid.uuid4().hex}{ext}").replace('\\','/')
    with open(path, 'wb') as f: f.write(content)
    result = classify_species_image(content)
    ai = AIClassificationResult(
        observation_id=observation_id,
        task_type="species_classification",
        model_name=result["model_name"],
        model_version=result.get("model_version"),
        input_image_path=path,
        predictions=result["predictions"],
        top_label=result.get("top_label"),
        top_confidence=result.get("top_confidence"),
        verification_status="unverified",
        created_by=current.id,
    )
    db.add(ai)
    db.commit()
    db.refresh(ai)
    log_action(db, user_id=current.id, action="ai_classify", resource_type="ai_classification", resource_id=ai.id, detail={"task": "species"}, request=request)
    return {"result": result, "record_id": ai.id, "image_path": path, "verification_status": "unverified"}


@router.get("/classifications")
def list_classifications(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(AIClassificationResult).filter(AIClassificationResult.task_type == "species_classification").order_by(AIClassificationResult.created_at.desc()).limit(200).all()
    return [
        {"id": r.id, "observation_id": r.observation_id, "model_name": r.model_name, "model_version": r.model_version,
         "top_label": r.top_label, "top_confidence": r.top_confidence, "verification_status": r.verification_status,
         "input_image_path": r.input_image_path, "predictions": r.predictions, "created_at": r.created_at}
        for r in rows
    ]


@router.patch("/classifications/{rec_id}/verify")
def verify_classification(rec_id: int, status: str, species_id: Optional[int] = None, db: Session = Depends(get_db), current=Depends(require_roles("admin", "scientist")), request: Request = None):
    rec = db.get(AIClassificationResult, rec_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Not found")
    if status not in {"unverified", "pending_review", "verified", "rejected"}:
        raise HTTPException(status_code=400, detail="Invalid status")
    rec.verification_status = status
    # if verified and linked to observation, create a species observation record
    if status == "verified" and rec.observation_id:
        so = SpeciesObservation(observation_id=rec.observation_id, species_id=species_id,
                                predicted_label=rec.top_label, confidence=rec.top_confidence,
                                verification_status="verified", verified_by=current.id,
                                notes="Verified from AI classification result")
        db.add(so)
    db.commit()
    log_action(db, user_id=current.id, action="verify", resource_type="ai_classification", resource_id=rec.id, detail={"status": status}, request=request)
    return {"ok": True}
