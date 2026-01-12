from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from ..database import get_session
from ..auth import get_current_user, require_staff
from .. import crud, schemas
from ..models import User, Loan, LoanStatus

router = APIRouter(prefix="/loans", tags=["loans"])


@router.get("/my", response_model=list[schemas.LoanRead])
def my_loans(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    loans = crud.get_user_loans(session, user.id)
    result = []
    for loan in loans:
        book = crud.get_book(session, loan.book_id)
        result.append(schemas.LoanRead(
            id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
            issue_date=loan.issue_date, due_date=loan.due_date,
            return_date=loan.return_date, status=loan.status,
            fine_amount=loan.fine_amount, fine_paid=loan.fine_paid,
            ready_to_return=loan.ready_to_return,
            book_title=book.title if book else None
        ))
    return result


@router.get("/", response_model=list[schemas.LoanRead])
def all_loans(session: Session = Depends(get_session), user: User = Depends(require_staff)):
    loans = crud.get_all_loans(session)
    result = []
    for loan in loans:
        book = crud.get_book(session, loan.book_id)
        u = session.get(User, loan.user_id)
        result.append(schemas.LoanRead(
            id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
            issue_date=loan.issue_date, due_date=loan.due_date,
            return_date=loan.return_date, status=loan.status,
            fine_amount=loan.fine_amount, fine_paid=loan.fine_paid,
            ready_to_return=loan.ready_to_return,
            book_title=book.title if book else None,
            user_name=u.full_name if u else None
        ))
    return result


@router.post("/issue", response_model=schemas.LoanRead)
def issue_book(data: schemas.LoanCreate, session: Session = Depends(get_session), 
               user: User = Depends(require_staff)):
    """Staff can issue books to any user"""
    loan = crud.issue_book(session, data.user_id, data.book_id)
    if not loan:
        raise HTTPException(400, "Cannot issue book - limit reached or unavailable")
    book = crud.get_book(session, loan.book_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, book_title=book.title if book else None
    )


@router.post("/borrow/{book_id}", response_model=schemas.LoanRead)
def borrow_book(book_id: int, session: Session = Depends(get_session), 
                user: User = Depends(get_current_user)):
    """Self-service: Any user can borrow a book for themselves"""
    loan = crud.issue_book(session, user.id, book_id)
    if not loan:
        raise HTTPException(400, "Cannot borrow - you may have reached your limit or book is unavailable")
    book = crud.get_book(session, loan.book_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, book_title=book.title if book else None
    )


@router.post("/return/{loan_id}", response_model=schemas.LoanRead)
def return_book(loan_id: int, session: Session = Depends(get_session), 
                user: User = Depends(require_staff)):
    loan = crud.return_book(session, loan_id)
    if not loan:
        raise HTTPException(400, "Cannot return book")
    book = crud.get_book(session, loan.book_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, book_title=book.title if book else None
    )


@router.post("/renew/{loan_id}", response_model=schemas.LoanRead)
def renew_loan(loan_id: int, session: Session = Depends(get_session), 
               user: User = Depends(get_current_user)):
    """Users can renew their own loans (extends by 7 days). Cannot renew if overdue."""
    loan = crud.renew_loan(session, loan_id, user.id)
    if not loan:
        raise HTTPException(400, "Cannot renew - loan may be overdue or already returned")
    book = crud.get_book(session, loan.book_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, fine_paid=loan.fine_paid,
        ready_to_return=loan.ready_to_return, book_title=book.title if book else None
    )


@router.post("/mark-paid/{loan_id}", response_model=schemas.LoanRead)
def mark_fine_paid(loan_id: int, session: Session = Depends(get_session),
                   user: User = Depends(require_staff)):
    """Staff marks a fine as paid after collecting payment."""
    loan = session.get(Loan, loan_id)
    if not loan:
        raise HTTPException(404, "Loan not found")
    
    loan.fine_paid = True
    session.add(loan)
    session.commit()
    session.refresh(loan)
    
    book = crud.get_book(session, loan.book_id)
    u = session.get(User, loan.user_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, fine_paid=loan.fine_paid,
        ready_to_return=loan.ready_to_return,
        book_title=book.title if book else None,
        user_name=u.full_name if u else None
    )


@router.post("/ready-to-return/{loan_id}", response_model=schemas.LoanRead)
def mark_ready_to_return(loan_id: int, session: Session = Depends(get_session),
                         user: User = Depends(get_current_user)):
    """Student marks they are ready to return a book (notifies library)."""
    loan = session.get(Loan, loan_id)
    if not loan or loan.user_id != user.id:
        raise HTTPException(404, "Loan not found")
    if loan.status == LoanStatus.RETURNED:
        raise HTTPException(400, "Book already returned")
    
    loan.ready_to_return = True
    session.add(loan)
    session.commit()
    session.refresh(loan)
    
    book = crud.get_book(session, loan.book_id)
    return schemas.LoanRead(
        id=loan.id, user_id=loan.user_id, book_id=loan.book_id,
        issue_date=loan.issue_date, due_date=loan.due_date,
        return_date=loan.return_date, status=loan.status,
        fine_amount=loan.fine_amount, fine_paid=loan.fine_paid,
        ready_to_return=loan.ready_to_return,
        book_title=book.title if book else None
    )
