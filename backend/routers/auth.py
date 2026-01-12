from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from datetime import timedelta
from ..database import get_session
from ..auth import verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from .. import crud, schemas
from ..models import User, UserRole

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserRead)
def register(data: schemas.UserCreate, session: Session = Depends(get_session)):
    if crud.get_user_by_email(session, data.email):
        raise HTTPException(400, "Email already registered")
    if crud.get_user_by_matric(session, data.matric_or_staff_id):
        raise HTTPException(400, "Matric/Staff ID already registered")
    if data.role not in [UserRole.STUDENT, UserRole.LECTURER]:
        raise HTTPException(403, "Can only register as student or lecturer")
    
    user = crud.create_user(
        session, data.email, data.password, data.full_name,
        data.matric_or_staff_id, data.role, data.department, data.level_or_position
    )
    return user


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = crud.get_user_by_email(session, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(401, "Incorrect email or password")
    if not user.is_active:
        raise HTTPException(403, "Account deactivated")
    
    token = create_access_token(
        {"sub": str(user.id), "role": user.role.value},
        timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
