from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import date, datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    LIBRARIAN = "librarian"
    STUDENT = "student"
    LECTURER = "lecturer"


class LoanStatus(str, Enum):
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"


class BookCategory(str, Enum):
    TEXTBOOK = "textbook"
    JOURNAL = "journal"
    THESIS = "thesis"
    FICTION = "fiction"
    REFERENCE = "reference"
    OTHER = "other"


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    full_name: str
    matric_or_staff_id: str = Field(unique=True)
    role: UserRole = Field(default=UserRole.STUDENT)
    department: str
    level_or_position: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    author: str
    isbn: str = Field(unique=True)
    category: BookCategory = Field(default=BookCategory.TEXTBOOK)
    description: Optional[str] = None
    shelf_location: Optional[str] = None
    total_copies: int = Field(default=1)
    available_copies: int = Field(default=1)
    added_at: datetime = Field(default_factory=datetime.utcnow)


class Loan(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    book_id: int = Field(foreign_key="book.id")
    issue_date: date = Field(default_factory=date.today)
    due_date: date
    return_date: Optional[date] = None
    status: LoanStatus = Field(default=LoanStatus.ACTIVE)
    fine_amount: int = Field(default=0)
    fine_paid: bool = Field(default=False)
    ready_to_return: bool = Field(default=False)  # Student marks when ready to return


class Reservation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    book_id: int = Field(foreign_key="book.id")
    reserved_at: datetime = Field(default_factory=datetime.utcnow)
    queue_position: int = Field(default=1)
    is_active: bool = Field(default=True)
