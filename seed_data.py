"""
Seed script to populate the database with sample books and users.
Run: python seed_data.py
"""
import sys
sys.path.insert(0, '.')

from sqlmodel import Session
from backend.database import engine, create_db_and_tables
from backend.models import User, Book, UserRole, BookCategory
from backend.auth import get_password_hash
import random

# Sample data
DEPARTMENTS = ["Computer Science", "Engineering", "Medicine", "Law", "Business", "Arts", "Sciences", "Education"]
LEVELS = ["100", "200", "300", "400", "500"]
POSITIONS = ["Lecturer I", "Lecturer II", "Senior Lecturer", "Professor", "Associate Professor"]

BOOK_TITLES = [
    # Computer Science
    ("Introduction to Algorithms", "Thomas H. Cormen", "textbook", "CS"),
    ("Clean Code", "Robert C. Martin", "textbook", "CS"),
    ("Design Patterns", "Gang of Four", "textbook", "CS"),
    ("The Pragmatic Programmer", "David Thomas", "textbook", "CS"),
    ("Computer Networks", "Andrew S. Tanenbaum", "textbook", "CS"),
    ("Operating System Concepts", "Abraham Silberschatz", "textbook", "CS"),
    ("Database System Concepts", "Abraham Silberschatz", "textbook", "CS"),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell", "textbook", "CS"),
    ("Python Crash Course", "Eric Matthes", "textbook", "CS"),
    ("JavaScript: The Good Parts", "Douglas Crockford", "textbook", "CS"),
    ("Learning Python", "Mark Lutz", "textbook", "CS"),
    ("Head First Java", "Kathy Sierra", "textbook", "CS"),
    ("C Programming Language", "Brian Kernighan", "textbook", "CS"),
    ("Structure and Interpretation of Computer Programs", "Harold Abelson", "textbook", "CS"),
    ("Code Complete", "Steve McConnell", "textbook", "CS"),
    ("The Art of Computer Programming", "Donald Knuth", "reference", "CS"),
    ("Compilers: Principles, Techniques, and Tools", "Alfred Aho", "textbook", "CS"),
    ("Computer Architecture", "John Hennessy", "textbook", "CS"),
    ("Software Engineering", "Ian Sommerville", "textbook", "CS"),
    ("Data Structures and Algorithms", "Michael Goodrich", "textbook", "CS"),
    
    # Engineering
    ("Engineering Mechanics", "R.C. Hibbeler", "textbook", "ENG"),
    ("Thermodynamics", "Yunus Cengel", "textbook", "ENG"),
    ("Fluid Mechanics", "Frank White", "textbook", "ENG"),
    ("Strength of Materials", "R.K. Bansal", "textbook", "ENG"),
    ("Electric Circuits", "James Nilsson", "textbook", "ENG"),
    ("Control Systems Engineering", "Norman Nise", "textbook", "ENG"),
    ("Digital Electronics", "Morris Mano", "textbook", "ENG"),
    ("Signals and Systems", "Alan Oppenheim", "textbook", "ENG"),
    ("Engineering Mathematics", "K.A. Stroud", "textbook", "ENG"),
    ("Machine Design", "Robert Norton", "textbook", "ENG"),
    
    # Medicine
    ("Gray's Anatomy", "Henry Gray", "reference", "MED"),
    ("Harrison's Principles of Internal Medicine", "Dennis Kasper", "reference", "MED"),
    ("Robbins Pathology", "Vinay Kumar", "textbook", "MED"),
    ("Guyton Medical Physiology", "John Hall", "textbook", "MED"),
    ("Clinical Medicine", "Parveen Kumar", "textbook", "MED"),
    ("Pharmacology", "Rang and Dale", "textbook", "MED"),
    ("Medical Microbiology", "Patrick Murray", "textbook", "MED"),
    ("Biochemistry", "Jeremy Berg", "textbook", "MED"),
    ("Human Anatomy", "Marieb", "textbook", "MED"),
    ("First Aid for USMLE", "Tao Le", "reference", "MED"),
    
    # Law
    ("Constitutional Law", "Erwin Chemerinsky", "textbook", "LAW"),
    ("Criminal Law", "Joshua Dressler", "textbook", "LAW"),
    ("Contract Law", "E. Allan Farnsworth", "textbook", "LAW"),
    ("Torts", "Dan Dobbs", "textbook", "LAW"),
    ("Civil Procedure", "Richard Freer", "textbook", "LAW"),
    ("Property Law", "Jesse Dukeminier", "textbook", "LAW"),
    ("Evidence", "Christopher Mueller", "textbook", "LAW"),
    ("Legal Writing", "Richard Wydick", "textbook", "LAW"),
    ("International Law", "Malcolm Shaw", "textbook", "LAW"),
    ("Administrative Law", "Peter Cane", "textbook", "LAW"),
    
    # Business
    ("Principles of Marketing", "Philip Kotler", "textbook", "BUS"),
    ("Financial Accounting", "Walter Harrison", "textbook", "BUS"),
    ("Management", "Stephen Robbins", "textbook", "BUS"),
    ("Microeconomics", "Paul Krugman", "textbook", "BUS"),
    ("Macroeconomics", "N. Gregory Mankiw", "textbook", "BUS"),
    ("Business Law", "Kenneth Clarkson", "textbook", "BUS"),
    ("Operations Management", "Jay Heizer", "textbook", "BUS"),
    ("Human Resource Management", "Gary Dessler", "textbook", "BUS"),
    ("Strategic Management", "Fred David", "textbook", "BUS"),
    ("Entrepreneurship", "Robert Hisrich", "textbook", "BUS"),
    
    # Sciences
    ("University Physics", "Young and Freedman", "textbook", "SCI"),
    ("Chemistry", "Raymond Chang", "textbook", "SCI"),
    ("Biology", "Campbell", "textbook", "SCI"),
    ("Organic Chemistry", "Paula Bruice", "textbook", "SCI"),
    ("Calculus", "James Stewart", "textbook", "SCI"),
    ("Linear Algebra", "Gilbert Strang", "textbook", "SCI"),
    ("Statistics", "David Freedman", "textbook", "SCI"),
    ("Quantum Mechanics", "David Griffiths", "textbook", "SCI"),
    ("Molecular Biology", "Bruce Alberts", "textbook", "SCI"),
    ("Genetics", "Benjamin Pierce", "textbook", "SCI"),
    
    # Fiction (for variety)
    ("Things Fall Apart", "Chinua Achebe", "fiction", "LIT"),
    ("Purple Hibiscus", "Chimamanda Adichie", "fiction", "LIT"),
    ("Half of a Yellow Sun", "Chimamanda Adichie", "fiction", "LIT"),
    ("The Famished Road", "Ben Okri", "fiction", "LIT"),
    ("Americanah", "Chimamanda Adichie", "fiction", "LIT"),
    ("Arrow of God", "Chinua Achebe", "fiction", "LIT"),
    ("No Longer at Ease", "Chinua Achebe", "fiction", "LIT"),
    ("A Man of the People", "Chinua Achebe", "fiction", "LIT"),
    ("The Palm-Wine Drinkard", "Amos Tutuola", "fiction", "LIT"),
    ("Anthills of the Savannah", "Chinua Achebe", "fiction", "LIT"),
    
    # More textbooks
    ("Introduction to Psychology", "James Kalat", "textbook", "PSY"),
    ("Sociology", "John Macionis", "textbook", "SOC"),
    ("Political Science", "Michael Roskin", "textbook", "POL"),
    ("World History", "William Duiker", "textbook", "HIS"),
    ("Philosophy", "Manuel Velasquez", "textbook", "PHI"),
    ("Environmental Science", "G. Tyler Miller", "textbook", "ENV"),
    ("Geology", "Frederick Lutgens", "textbook", "GEO"),
    ("Astronomy", "Eric Chaisson", "textbook", "AST"),
    ("Anthropology", "Conrad Kottak", "textbook", "ANT"),
    ("Communication Studies", "Joseph DeVito", "textbook", "COM"),
]

# Nigerian first names and surnames for realistic data
FIRST_NAMES = ["Chinedu", "Adaeze", "Oluwaseun", "Fatima", "Emeka", "Ngozi", "Ibrahim", "Yetunde", 
               "Chidera", "Amina", "Obinna", "Funke", "Uche", "Blessing", "Tunde", "Chioma",
               "Ahmed", "Bukola", "Ifeanyi", "Kemi", "Oluwatobi", "Zainab", "Chukwuemeka", "Folake",
               "Nnamdi", "Aisha", "Ebuka", "Titilayo", "Okonkwo", "Hadiza", "Chidi", "Ronke",
               "Abdullahi", "Adebola", "Ikechukwu", "Shade", "Musa", "Omolara", "Uchenna", "Jumoke"]

SURNAMES = ["Okonkwo", "Adeyemi", "Bello", "Eze", "Abubakar", "Okafor", "Ibrahim", "Adeleke",
            "Nwosu", "Mohammed", "Obi", "Ogundimu", "Aliyu", "Chukwu", "Yusuf", "Onyekachi",
            "Usman", "Adebayo", "Nwachukwu", "Bakare", "Suleiman", "Okoro", "Afolabi", "Emeka",
            "Danjuma", "Oladipo", "Nwankwo", "Fasasi", "Garba", "Ogbonna", "Oyedepo", "Nnamdi"]


def generate_isbn():
    """Generate a random ISBN-like number"""
    return f"978-{random.randint(0,9)}-{random.randint(10000,99999)}-{random.randint(100,999)}-{random.randint(0,9)}"


def seed_database():
    create_db_and_tables()
    
    with Session(engine) as session:
        # Check if already seeded
        existing_books = session.query(Book).count()
        if existing_books > 10:
            print(f"Database already has {existing_books} books. Skipping seed.")
            return
        
        print("Seeding database...")
        
        # Create users (50 students, 20 lecturers, 5 librarians)
        users_created = 0
        
        # Students
        for i in range(50):
            first = random.choice(FIRST_NAMES)
            last = random.choice(SURNAMES)
            dept = random.choice(DEPARTMENTS)
            level = random.choice(LEVELS)
            
            user = User(
                email=f"{first.lower()}.{last.lower()}{i}@student.university.edu",
                hashed_password=get_password_hash("password123"),
                full_name=f"{first} {last}",
                matric_or_staff_id=f"STU/{random.randint(2020,2024)}/{random.randint(10000,99999)}",
                role=UserRole.STUDENT,
                department=dept,
                level_or_position=f"{level} Level"
            )
            session.add(user)
            users_created += 1
        
        # Lecturers
        for i in range(20):
            first = random.choice(FIRST_NAMES)
            last = random.choice(SURNAMES)
            dept = random.choice(DEPARTMENTS)
            position = random.choice(POSITIONS)
            
            user = User(
                email=f"dr.{last.lower()}{i}@university.edu",
                hashed_password=get_password_hash("password123"),
                full_name=f"Dr. {first} {last}",
                matric_or_staff_id=f"STAFF/{random.randint(1000,9999)}",
                role=UserRole.LECTURER,
                department=dept,
                level_or_position=position
            )
            session.add(user)
            users_created += 1
        
        # Librarians
        for i in range(5):
            first = random.choice(FIRST_NAMES)
            last = random.choice(SURNAMES)
            
            user = User(
                email=f"librarian{i+1}@university.edu",
                hashed_password=get_password_hash("password123"),
                full_name=f"{first} {last}",
                matric_or_staff_id=f"LIB/{random.randint(100,999)}",
                role=UserRole.LIBRARIAN,
                department="Library",
                level_or_position="Librarian"
            )
            session.add(user)
            users_created += 1
        
        print(f"Created {users_created} users")
        
        # Create books (200 books)
        books_created = 0
        shelves = ["A", "B", "C", "D", "E", "F", "G", "H"]
        
        # Use base titles and create variations
        for i, (title, author, category, code) in enumerate(BOOK_TITLES):
            # Create 2 copies of each book
            copies = random.randint(1, 5)
            shelf = f"{random.choice(shelves)}-{random.randint(1,20)}-{random.randint(1,10)}"
            
            book = Book(
                title=title,
                author=author,
                isbn=generate_isbn(),
                category=BookCategory(category),
                description=f"An essential {category} for students studying {code}.",
                shelf_location=shelf,
                total_copies=copies,
                available_copies=copies
            )
            session.add(book)
            books_created += 1
        
        # Add more books to reach 200
        additional_titles = [
            "Advanced Studies in", "Introduction to", "Fundamentals of", 
            "Modern", "Applied", "Theoretical", "Practical", "Essential"
        ]
        subjects = [
            "Data Science", "Machine Learning", "Web Development", "Mobile Computing",
            "Cloud Architecture", "Cybersecurity", "Network Administration", "DevOps",
            "Project Management", "Agile Methods", "Business Analytics", "Digital Marketing",
            "Financial Management", "Investment Banking", "Corporate Finance", "Auditing",
            "Nursing Practice", "Clinical Research", "Public Health", "Epidemiology",
            "Civil Rights", "Corporate Law", "Environmental Law", "Intellectual Property",
            "Renewable Energy", "Sustainable Development", "Urban Planning", "Architecture",
            "African Literature", "World Poetry", "Drama Studies", "Film Analysis",
            "Music Theory", "Art History", "Cultural Studies", "Archaeology"
        ]
        
        while books_created < 200:
            prefix = random.choice(additional_titles)
            subject = random.choice(subjects)
            title = f"{prefix} {subject}"
            author = f"{random.choice(FIRST_NAMES)} {random.choice(SURNAMES)}"
            category = random.choice(list(BookCategory))
            copies = random.randint(1, 4)
            shelf = f"{random.choice(shelves)}-{random.randint(1,20)}-{random.randint(1,10)}"
            
            book = Book(
                title=title,
                author=author,
                isbn=generate_isbn(),
                category=category,
                description=f"A comprehensive guide to {subject.lower()}.",
                shelf_location=shelf,
                total_copies=copies,
                available_copies=copies
            )
            session.add(book)
            books_created += 1
        
        session.commit()
        print(f"Created {books_created} books")
        print("\nSeed complete!")
        print("\nSample login credentials:")
        print("- Admin: admin@university.edu / admin123")
        print("- Librarian: librarian1@university.edu / password123")
        print("- Student: (check database for emails) / password123")


if __name__ == "__main__":
    seed_database()
