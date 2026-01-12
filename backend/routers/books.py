from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from typing import Optional
from ..database import get_session
from ..auth import get_current_user, require_staff
from .. import crud, schemas
from ..models import User, BookCategory

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/", response_model=list[schemas.BookRead])
def list_books(
    search: Optional[str] = None,
    category: Optional[str] = None,
    session: Session = Depends(get_session)
):
    return crud.get_books(session, search, category)


@router.get("/{book_id}", response_model=schemas.BookRead)
def get_book(book_id: int, session: Session = Depends(get_session)):
    book = crud.get_book(session, book_id)
    if not book:
        raise HTTPException(404, "Book not found")
    return book


@router.post("/", response_model=schemas.BookRead)
def create_book(data: schemas.BookCreate, session: Session = Depends(get_session), 
                user: User = Depends(require_staff)):
    if crud.get_book_by_isbn(session, data.isbn):
        raise HTTPException(400, "ISBN already exists")
    return crud.create_book(
        session, data.title, data.author, data.isbn, data.category,
        data.total_copies, data.shelf_location, data.description
    )


@router.put("/{book_id}", response_model=schemas.BookRead)
def update_book(book_id: int, data: schemas.BookUpdate, 
                session: Session = Depends(get_session), 
                user: User = Depends(require_staff)):
    """Update book details including adding copies"""
    book = crud.get_book(session, book_id)
    if not book:
        raise HTTPException(404, "Book not found")
    
    # Calculate how many new copies are being added
    if data.total_copies is not None:
        copies_diff = data.total_copies - book.total_copies
        book.total_copies = data.total_copies
        book.available_copies = max(0, book.available_copies + copies_diff)
    
    if data.title is not None:
        book.title = data.title
    if data.author is not None:
        book.author = data.author
    if data.shelf_location is not None:
        book.shelf_location = data.shelf_location
    if data.description is not None:
        book.description = data.description
    
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


@router.delete("/{book_id}")
def delete_book(book_id: int, session: Session = Depends(get_session), 
                user: User = Depends(require_staff)):
    if not crud.delete_book(session, book_id):
        raise HTTPException(404, "Book not found")
    return {"message": "Deleted"}
