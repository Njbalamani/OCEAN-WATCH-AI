from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import LoginRequest, Token, UserCreate, UserOut
from app.models.models import User
from app.core.security import verify_password, get_password_hash, create_access_token, get_current_user, require_roles
from app.services.audit import log_action

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db), request: Request = None):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token(subject=user.email, role=user.role)
    log_action(db, user_id=user.id, action="login", resource_type="user", resource_id=user.id, request=request)
    return Token(access_token=token, role=user.role, full_name=user.full_name)


@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Session = Depends(get_db), current=Depends(require_roles("admin")), request: Request = None):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=payload.email, full_name=payload.full_name,
                hashed_password=get_password_hash(payload.password),
                role=payload.role, organization_id=payload.organization_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    log_action(db, user_id=current.id, action="create", resource_type="user", resource_id=user.id, detail={"email": user.email}, request=request)
    return user


@router.get("/me", response_model=UserOut)
def me(current=Depends(get_current_user)):
    return current
