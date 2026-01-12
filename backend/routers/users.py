from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..database import get_session
from ..auth import require_staff
from .. import crud, schemas
from ..models import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[schemas.UserRead])
def list_users(session: Session = Depends(get_session), user: User = Depends(require_staff)):
    """Both Admin and Librarian can view users"""
    return crud.get_users(session)
