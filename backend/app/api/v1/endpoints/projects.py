from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.schemas import ProjectIn, ProjectOut, FieldSurveyIn, FieldSurveyOut
from app.models.models import ConservationProject, FieldSurvey
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("", response_model=List[ProjectOut])
def list_projects(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(ConservationProject).order_by(ConservationProject.created_at.desc()).all()

@router.post("", response_model=ProjectOut)
def create_project(payload: ProjectIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    p = ConservationProject(**payload.model_dump())
    db.add(p); db.commit(); db.refresh(p)
    log_action(db, user_id=current.id, action="create", resource_type="project", resource_id=p.id, request=request)
    return p

@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, payload: ProjectIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist")), request: Request=None):
    p = db.get(ConservationProject, project_id)
    if not p: raise HTTPException(status_code=404, detail="Not found")
    for k,v in payload.model_dump().items(): setattr(p,k,v)
    db.commit(); db.refresh(p)
    log_action(db, user_id=current.id, action="update", resource_type="project", resource_id=p.id, request=request)
    return p

@router.get("/surveys", response_model=List[FieldSurveyOut])
def list_surveys(project_id: int = None, db: Session = Depends(get_db), current=Depends(get_current_user)):
    q = db.query(FieldSurvey)
    if project_id: q = q.filter(FieldSurvey.project_id == project_id)
    return q.order_by(FieldSurvey.survey_date.desc()).limit(500).all()

@router.post("/surveys", response_model=FieldSurveyOut)
def create_survey(payload: FieldSurveyIn, db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    if not db.get(ConservationProject, payload.project_id):
        raise HTTPException(status_code=400, detail="Project not found")
    s = FieldSurvey(**payload.model_dump())
    db.add(s); db.commit(); db.refresh(s)
    log_action(db, user_id=current.id, action="create", resource_type="field_survey", resource_id=s.id, request=request)
    return s
