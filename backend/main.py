from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session
from contextlib import asynccontextmanager
import os

from .database import create_db_and_tables, engine, get_session
from .routers import auth, users, books, loans, reservations
from .models import User, UserRole
from .auth import get_password_hash
from . import crud

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


def seed_admin():
    with Session(engine) as session:
        if not crud.get_user_by_email(session, "admin@university.edu"):
            admin = User(
                email="admin@university.edu",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                matric_or_staff_id="ADMIN001",
                role=UserRole.ADMIN,
                department="IT",
                level_or_position="Administrator"
            )
            session.add(admin)
            session.commit()
            print("[OK] Admin created: admin@university.edu / admin123")


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    seed_admin()
    print("[OK] Database ready")
    yield


app = FastAPI(title="UniLib", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes FIRST
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(books.router, prefix="/api")
app.include_router(loans.router, prefix="/api")
app.include_router(reservations.router, prefix="/api")


@app.get("/api/stats")
def get_stats(session: Session = Depends(get_session)):
    return crud.get_stats(session)


# Static files AFTER API routes
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# Root endpoint - serve HTML
@app.get("/")
async def root():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
