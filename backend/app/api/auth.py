from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schemas import LoginIn, TokenOut, UserOut
from app.security import verify_password, create_token, current_user, hash_password
from app.core.config import settings

router = APIRouter()

@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower().strip()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return {"access_token": create_token(user)}

@router.post("/register", response_model=TokenOut)
def register(data: dict, db: Session = Depends(get_db)):
    email = str(data.get("email", "")).lower().strip()
    password = str(data.get("password", ""))
    full_name = str(data.get("full_name", "")).strip()
    phone = str(data.get("phone", "")).strip() or None
    if not email or not password or not full_name:
        raise HTTPException(400, "Заполните ФИО, email и пароль")
    if len(password) < 8:
        raise HTTPException(400, "Пароль должен содержать минимум 8 символов")
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Пользователь с таким email уже зарегистрирован")
    role = "admin" if email == settings.owner_email.lower().strip() else "mentor"
    user = User(email=email, password_hash=hash_password(password),
                full_name=full_name, phone=phone, role=role, active=True)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(user)}

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user

@router.patch("/me", response_model=UserOut)
def update_me(data: dict, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if "full_name" in data: user.full_name = str(data["full_name"]).strip()
    if "phone" in data: user.phone = str(data["phone"]).strip()
    db.commit(); db.refresh(user)
    return user
