# University Library Management System

A full-stack library management system built with **FastAPI** (Python) backend and **Vanilla HTML/CSS/JavaScript** frontend.

## Features

### User Roles
| Role | Capabilities |
|------|-------------|
| **Student** | Browse books, borrow (3 max), reserve, renew loans |
| **Lecturer** | Browse books, borrow (10 max), reserve, renew loans |
| **Librarian** | All above + manage loans, view all reservations, issue/return books |
| **Admin** | Full system access including user management |

### Core Features
- 📚 **Book Management**: Add, edit, delete books with categories and copy tracking
- 📖 **Loan System**: Issue, return, renew books with automatic due date calculation
- 💰 **Fine Calculation**: Automatic ₦50/day fine for overdue books with payment tracking
- 🔖 **Reservation Queue**: Reserve unavailable books, get notified when available
- 📊 **Dashboard**: Role-specific stats and activity notifications
- 🔐 **JWT Authentication**: Secure login with role-based access control

## Tech Stack

- **Backend**: Python 3.10+, FastAPI, SQLModel, SQLite
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6+)
- **Auth**: JWT tokens with bcrypt password hashing

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/library-management-systems.git
cd library-management-systems
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Seed the database (optional)**
```bash
python seed_data.py
python add_loans.py
```

5. **Run the server**
```bash
uvicorn backend.main:app --reload --port 8000
```

6. **Open in browser**
```
http://localhost:8000
```

## Default Login Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@university.edu | admin123 |
| Librarian | librarian1@university.edu | password123 |
| Student | (any student email) | password123 |

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
library-management-system/
├── backend/
│   ├── main.py          # FastAPI app entry
│   ├── models.py        # SQLModel database models
│   ├── schemas.py       # Pydantic schemas
│   ├── crud.py          # Database operations
│   ├── auth.py          # JWT authentication
│   ├── database.py      # Database connection
│   └── routers/         # API route handlers
│       ├── auth.py
│       ├── books.py
│       ├── loans.py
│       ├── reservations.py
│       └── users.py
├── frontend/
│   ├── index.html       # Single-page app
│   ├── style.css        # Styling
│   └── app.js           # Frontend logic
├── seed_data.py         # Sample data generator
├── add_loans.py         # Sample loans generator
└── requirements.txt     # Python dependencies
```

## License

MIT License
