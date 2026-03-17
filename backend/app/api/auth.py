from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.get_started import GetStarted
from app.schemas.user_schema import UserCreate, UserLogin, UserOut
import hashlib

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password, hashed_password):
    return hash_password(plain_password) == hashed_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # 1. Check if user exists (Standard Logic)
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pw = hash_password(user.password)

    # 2. Create User (Standard Logic)
    new_user = User(
        email=user.email,
        hashed_password=hashed_pw,
        company_name=user.company_name,
        website=user.website
    )
    db.add(new_user)
    
    # 3. Save to get_started table (User Requirement)
    try:
        new_get_started = GetStarted(
            email=user.email,
            password=hashed_pw,
            company_name=user.company_name,
            website=user.website
        )
        db.add(new_get_started)
        print(f"[AUTH] Saved details to 'get_started' table for {user.email}")
    except Exception as e:
        print(f"[AUTH] Warning: Failed to save to 'get_started' table: {e}")

    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=UserOut)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    return db_user
