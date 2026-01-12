from sqlmodel import Session, select
from datetime import date, timedelta
from typing import Optional, List
from .models import User, Book, Loan, Reservation, UserRole, LoanStatus, BookCategory
from .auth import get_password_hash

BORROWING_LIMITS = {
    UserRole.STUDENT: {"max_books": 3, "days": 14},
    UserRole.LECTURER: {"max_books": 10, "days": 30},
    UserRole.LIBRARIAN: {"max_books": 5, "days": 21},
    UserRole.ADMIN: {"max_books": 10, "days": 30},
}
FINE_PER_DAY = 50


# ============ USER ============
def get_user_by_email(session: Session, email: str) -> Optional[User]:
    return session.exec(select(User).where(User.email == email)).first()


def get_user_by_matric(session: Session, matric: str) -> Optional[User]:
    return session.exec(select(User).where(User.matric_or_staff_id == matric)).first()


def get_users(session: Session) -> List[User]:
    return list(session.exec(select(User)).all())


def create_user(session: Session, email: str, password: str, full_name: str, 
                matric: str, role: UserRole, department: str, level: str) -> User:
    user = User(
        email=email,
        hashed_password=get_password_hash(password),
        full_name=full_name,
        matric_or_staff_id=matric,
        role=role,
        department=department,
        level_or_position=level
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


# ============ BOOK ============
def get_books(session: Session, search: Optional[str] = None, category: Optional[str] = None) -> List[Book]:
    stmt = select(Book)
    if search:
        search_lower = search.lower()
        stmt = stmt.where(
            Book.title.contains(search) | 
            Book.author.contains(search) |
            Book.isbn.contains(search)
        )
    if category:
        stmt = stmt.where(Book.category == category)
    return list(session.exec(stmt).all())


def get_book(session: Session, book_id: int) -> Optional[Book]:
    return session.get(Book, book_id)


def get_book_by_isbn(session: Session, isbn: str) -> Optional[Book]:
    return session.exec(select(Book).where(Book.isbn == isbn)).first()


def create_book(session: Session, title: str, author: str, isbn: str, 
                category: BookCategory, copies: int, shelf: Optional[str] = None,
                description: Optional[str] = None) -> Book:
    book = Book(
        title=title, author=author, isbn=isbn, category=category,
        total_copies=copies, available_copies=copies,
        shelf_location=shelf, description=description
    )
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


def delete_book(session: Session, book_id: int) -> bool:
    book = session.get(Book, book_id)
    if book:
        session.delete(book)
        session.commit()
        return True
    return False


# ============ LOAN ============
def get_user_loans(session: Session, user_id: int) -> List[Loan]:
    return list(session.exec(select(Loan).where(Loan.user_id == user_id)).all())


def get_active_loans(session: Session, user_id: int) -> List[Loan]:
    return list(session.exec(
        select(Loan).where(Loan.user_id == user_id, Loan.status != LoanStatus.RETURNED)
    ).all())


def get_all_loans(session: Session) -> List[Loan]:
    return list(session.exec(select(Loan)).all())


def issue_book(session: Session, user_id: int, book_id: int) -> Optional[Loan]:
    user = session.get(User, user_id)
    book = session.get(Book, book_id)
    
    if not user or not book or book.available_copies < 1:
        return None
    
    active = get_active_loans(session, user_id)
    limit = BORROWING_LIMITS.get(user.role, BORROWING_LIMITS[UserRole.STUDENT])
    
    if len(active) >= limit["max_books"]:
        return None
    
    due = date.today() + timedelta(days=limit["days"])
    loan = Loan(user_id=user_id, book_id=book_id, due_date=due)
    
    book.available_copies -= 1
    session.add(book)
    session.add(loan)
    session.commit()
    session.refresh(loan)
    return loan


def return_book(session: Session, loan_id: int) -> Optional[Loan]:
    loan = session.get(Loan, loan_id)
    if not loan or loan.status == LoanStatus.RETURNED:
        return None
    
    today = date.today()
    if today > loan.due_date:
        loan.fine_amount = (today - loan.due_date).days * FINE_PER_DAY
    
    loan.return_date = today
    loan.status = LoanStatus.RETURNED
    
    book = session.get(Book, loan.book_id)
    if book:
        book.available_copies += 1
        session.add(book)
    
    session.add(loan)
    session.commit()
    session.refresh(loan)
    return loan


def renew_loan(session: Session, loan_id: int, user_id: int) -> Optional[Loan]:
    """Extend loan due date by 7 days. Users can only renew their own loans."""
    loan = session.get(Loan, loan_id)
    if not loan or loan.user_id != user_id or loan.status == LoanStatus.RETURNED:
        return None
    
    # Can't renew if already overdue
    if date.today() > loan.due_date:
        return None
    
    loan.due_date = loan.due_date + timedelta(days=7)
    session.add(loan)
    session.commit()
    session.refresh(loan)
    return loan


# ============ RESERVATION ============
def get_user_reservations(session: Session, user_id: int) -> List[Reservation]:
    return list(session.exec(
        select(Reservation).where(Reservation.user_id == user_id, Reservation.is_active == True)
    ).all())


def create_reservation(session: Session, user_id: int, book_id: int) -> Optional[Reservation]:
    book = session.get(Book, book_id)
    if not book or book.available_copies > 0:
        return None
    
    existing = session.exec(
        select(Reservation).where(
            Reservation.user_id == user_id, 
            Reservation.book_id == book_id,
            Reservation.is_active == True
        )
    ).first()
    if existing:
        return None
    
    count = len(list(session.exec(
        select(Reservation).where(Reservation.book_id == book_id, Reservation.is_active == True)
    ).all()))
    
    res = Reservation(user_id=user_id, book_id=book_id, queue_position=count + 1)
    session.add(res)
    session.commit()
    session.refresh(res)
    return res


def cancel_reservation(session: Session, res_id: int, user_id: int) -> bool:
    res = session.get(Reservation, res_id)
    if res and res.user_id == user_id:
        res.is_active = False
        session.add(res)
        session.commit()
        return True
    return False


# ============ STATS ============
def get_stats(session: Session) -> dict:
    books = len(list(session.exec(select(Book)).all()))
    users = len(list(session.exec(select(User)).all()))
    active = len(list(session.exec(select(Loan).where(Loan.status == LoanStatus.ACTIVE)).all()))
    overdue = len(list(session.exec(select(Loan).where(Loan.status == LoanStatus.OVERDUE)).all()))
    return {"total_books": books, "total_users": users, "active_loans": active, "overdue_loans": overdue}
