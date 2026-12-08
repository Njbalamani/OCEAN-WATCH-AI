from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.models.models import ResearchDocument, ConservationProject
from app.core.security import get_current_user, require_roles
from app.services.audit import log_action
from app.services.storage import save_upload

router = APIRouter(prefix="/documents", tags=["documents"])

@router.get("")
def list_documents(project_id: Optional[int] = None, db: Session = Depends(get_db), current=Depends(get_current_user)):
    q = db.query(ResearchDocument)
    if project_id: q = q.filter(ResearchDocument.project_id == project_id)
    rows = q.order_by(ResearchDocument.uploaded_at.desc()).limit(500).all()
    return [{"id":r.id,"project_id":r.project_id,"title":r.title,"file_path":r.file_path,"uploaded_by":r.uploaded_by,"uploaded_at":r.uploaded_at} for r in rows]

@router.post("")
def upload_document(title: str, project_id: Optional[int] = None, file: UploadFile = File(...), db: Session = Depends(get_db), current=Depends(require_roles("admin","scientist","analyst")), request: Request=None):
    if project_id and not db.get(ConservationProject, project_id):
        raise HTTPException(status_code=400, detail="Project not found")
    path = save_upload(file, kind="docs")
    doc = ResearchDocument(project_id=project_id, title=title, file_path=path, uploaded_by=current.id)
    db.add(doc); db.commit(); db.refresh(doc)
    log_action(db, user_id=current.id, action="upload", resource_type="research_document", resource_id=doc.id, request=request)
    return {"id":doc.id,"title":doc.title,"file_path":doc.file_path}
