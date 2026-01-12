"""
Add sample loans and reservations to test the system.
Run: python add_loans.py
"""
import sys
sys.path.insert(0, '.')

from sqlmodel import Session, select
from backend.database import engine
from backend.models import User, Book, Loan, Reservation, LoanStatus, UserRole
from datetime import date, timedelta
import random

def add_sample_loans():
    with Session(engine) as session:
        # Get students
        students = list(session.exec(select(User).where(User.role == UserRole.STUDENT)).all())
        # Get books with available copies
        books = list(session.exec(select(Book).where(Book.available_copies > 0)).all())
        
        if not students or not books:
            print("No students or books found. Run seed_data.py first!")
            return
        
        print(f"Found {len(students)} students and {len(books)} available books")
        
        # Check existing loans
        existing_loans = len(list(session.exec(select(Loan)).all()))
        if existing_loans > 5:
            print(f"Already have {existing_loans} loans. Skipping.")
            return
        
        loans_created = 0
        reservations_created = 0
        
        # Create active loans (20 loans)
        for i in range(20):
            student = random.choice(students)
            book = random.choice([b for b in books if b.available_copies > 0])
            
            if book.available_copies <= 0:
                continue
                
            # Random issue date in past 1-20 days
            days_ago = random.randint(1, 20)
            issue_date = date.today() - timedelta(days=days_ago)
            
            # Due date is 14 days after issue
            due_date = issue_date + timedelta(days=14)
            
            loan = Loan(
                user_id=student.id,
                book_id=book.id,
                issue_date=issue_date,
                due_date=due_date,
                status=LoanStatus.ACTIVE
            )
            
            book.available_copies -= 1
            session.add(book)
            session.add(loan)
            loans_created += 1
        
        # Create some overdue loans (5 loans)
        for i in range(5):
            student = random.choice(students)
            book = random.choice([b for b in books if b.available_copies > 0])
            
            if book.available_copies <= 0:
                continue
            
            # Issue date was 25-40 days ago (overdue)
            days_ago = random.randint(25, 40)
            issue_date = date.today() - timedelta(days=days_ago)
            due_date = issue_date + timedelta(days=14)
            
            loan = Loan(
                user_id=student.id,
                book_id=book.id,
                issue_date=issue_date,
                due_date=due_date,
                status=LoanStatus.OVERDUE
            )
            
            book.available_copies -= 1
            session.add(book)
            session.add(loan)
            loans_created += 1
        
        # Create some returned loans (10 loans with history)
        for i in range(10):
            student = random.choice(students)
            book = random.choice(books)
            
            days_ago = random.randint(30, 60)
            issue_date = date.today() - timedelta(days=days_ago)
            due_date = issue_date + timedelta(days=14)
            return_date = issue_date + timedelta(days=random.randint(7, 20))
            
            # Calculate fine if returned late
            fine = 0
            if return_date > due_date:
                fine = (return_date - due_date).days * 50
            
            loan = Loan(
                user_id=student.id,
                book_id=book.id,
                issue_date=issue_date,
                due_date=due_date,
                return_date=return_date,
                status=LoanStatus.RETURNED,
                fine_amount=fine
            )
            session.add(loan)
            loans_created += 1
        
        # Create reservations for books with 0 available copies
        unavailable_books = [b for b in session.exec(select(Book)).all() if b.available_copies == 0]
        
        for book in unavailable_books[:10]:  # Max 10 reservations
            # Random students want this book
            num_reservers = random.randint(1, 3)
            for pos in range(num_reservers):
                student = random.choice(students)
                
                # Check if already reserved by this user
                existing = session.exec(
                    select(Reservation).where(
                        Reservation.user_id == student.id,
                        Reservation.book_id == book.id,
                        Reservation.is_active == True
                    )
                ).first()
                
                if existing:
                    continue
                
                reservation = Reservation(
                    user_id=student.id,
                    book_id=book.id,
                    queue_position=pos + 1,
                    is_active=True
                )
                session.add(reservation)
                reservations_created += 1
        
        session.commit()
        
        print(f"\nCreated {loans_created} loans:")
        print("  - 20 active loans")
        print("  - 5 overdue loans")
        print("  - 10 returned loans (history)")
        print(f"\nCreated {reservations_created} reservations")
        
        # Print some sample user IDs for testing
        print("\n--- Sample Users for Testing ---")
        sample_students = students[:5]
        for s in sample_students:
            user_loans = len(list(session.exec(select(Loan).where(Loan.user_id == s.id, Loan.status == LoanStatus.ACTIVE)).all()))
            print(f"User ID {s.id}: {s.full_name} ({s.email}) - {user_loans} active loans")


if __name__ == "__main__":
    add_sample_loans()
