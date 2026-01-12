from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from .models import UserRole, LoanStatus, BookCategory


# ============ Auth Schemas ============
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============ User Schemas ============
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    matric_or_staff_id: str
    role: UserRole = UserRole.STUDENT
    department: str
    level_or_position: str


class UserRead(BaseModel):
    id: int
    email: str
    full_name: str
    matric_or_staff_id: str
    role: UserRole
    department: str
    level_or_position: str
    is_active: bool

    class Config:
        from_attributes = True


# ============ Book Schemas ============
class BookCreate(BaseModel):
    title: str
    author: str
    isbn: str
    category: BookCategory = BookCategory.TEXTBOOK
    description: Optional[str] = None
    shelf_location: Optional[str] = None
    total_copies: int = 1
    available_copies: int = 1


class BookRead(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    category: BookCategory
    description: Optional[str]
    shelf_location: Optional[str]
    total_copies: int
    available_copies: int

    class Config:
        from_attributes = True


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None
    shelf_location: Optional[str] = None
    total_copies: Optional[int] = None


# ============ Loan Schemas ============
class LoanCreate(BaseModel):
    user_id: int
    book_id: int


class LoanRead(BaseModel):
    id: int
    user_id: int
    book_id: int
    issue_date: date
    due_date: date
    return_date: Optional[date]
    status: LoanStatus
    fine_amount: int
    fine_paid: bool = False
    ready_to_return: bool = False
    user_name: Optional[str] = None
    book_title: Optional[str] = None

    class Config:
        from_attributes = True


# ============ Reservation Schemas ============
class ReservationRead(BaseModel):
    id: int
    user_id: int
    book_id: int
    reserved_at: datetime
    queue_position: int
    is_active: bool
    book_title: Optional[str] = None
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    available_copies: int = 0

    class Config:
        from_attributes = True
