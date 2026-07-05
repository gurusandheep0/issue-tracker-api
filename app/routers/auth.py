import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from ..database import get_db
from ..models import Session, User
from ..schemas import LoginRequest, TokenOut, UserCreate, UserOut
from ..security import hash_password, hash_token, new_token, verify_password


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: DBSession = Depends(get_db)):
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Email is already registered")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
async def login(payload: LoginRequest, db: DBSession = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = new_token()
    hours = int(os.getenv("TOKEN_EXPIRE_HOURS", "24"))
    db.add(Session(token_hash=hash_token(token), user_id=user.id,
                   expires_at=datetime.now(timezone.utc) + timedelta(hours=hours)))
    db.commit()
    return TokenOut(access_token=token)
