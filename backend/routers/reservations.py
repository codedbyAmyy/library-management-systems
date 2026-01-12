from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..database import get_session
from ..auth import get_current_user, require_staff
from .. import crud, schemas
from ..models import User, Reservation

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.get("/my", response_model=list[schemas.ReservationRead])
def my_reservations(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    reservations = crud.get_user_reservations(session, user.id)
    result = []
    for res in reservations:
        book = crud.get_book(session, res.book_id)
        result.append(schemas.ReservationRead(
            id=res.id, user_id=res.user_id, book_id=res.book_id,
            reserved_at=res.reserved_at, queue_position=res.queue_position,
            is_active=res.is_active, book_title=book.title if book else None,
            available_copies=book.available_copies if book else 0
        ))
    return result


@router.get("/", response_model=list[schemas.ReservationRead])
def all_reservations(session: Session = Depends(get_session), user: User = Depends(require_staff)):
    """Staff can see all active reservations"""
    reservations = list(session.exec(select(Reservation).where(Reservation.is_active == True)).all())
    result = []
    for res in reservations:
        book = crud.get_book(session, res.book_id)
        res_user = session.get(User, res.user_id)
        result.append(schemas.ReservationRead(
            id=res.id, user_id=res.user_id, book_id=res.book_id,
            reserved_at=res.reserved_at, queue_position=res.queue_position,
            is_active=res.is_active, 
            book_title=book.title if book else None,
            user_name=res_user.full_name if res_user else None,
            user_email=res_user.email if res_user else None,
            available_copies=book.available_copies if book else 0
        ))
    return result


@router.post("/", response_model=schemas.ReservationRead)
def create_reservation(book_id: int, session: Session = Depends(get_session), 
                       user: User = Depends(get_current_user)):
    res = crud.create_reservation(session, user.id, book_id)
    if not res:
        raise HTTPException(400, "Cannot reserve - book available or already reserved")
    book = crud.get_book(session, res.book_id)
    return schemas.ReservationRead(
        id=res.id, user_id=res.user_id, book_id=res.book_id,
        reserved_at=res.reserved_at, queue_position=res.queue_position,
        is_active=res.is_active, book_title=book.title if book else None,
        available_copies=book.available_copies if book else 0
    )


@router.delete("/{res_id}")
def cancel_reservation(res_id: int, session: Session = Depends(get_session), 
                       user: User = Depends(get_current_user)):
    if not crud.cancel_reservation(session, res_id, user.id):
        raise HTTPException(404, "Reservation not found")
    return {"message": "Cancelled"}
