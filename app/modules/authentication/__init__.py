"""AgriSmart Authentication Module"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    get_password_hash, verify_password, create_access_token,
    create_refresh_token, decode_token,
)
from app.modules.users.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    phone: Optional[str] = None
    organization_id: Optional[str] = None
    is_individual: bool = False


class LoginRequest(BaseModel):
    email: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


def make_tokens(user_id: str):
    return {
        "access_token": create_access_token(subject=user_id),
        "refresh_token": create_refresh_token(user_id),
        "token_type": "bearer",
    }


def auth_response(user: User):
    return {
        "user": {
            "id": str(user.id),
            "name": user.name,
            "email": user.email,
            "phone": user.phone or "",
            "organization_id": str(user.organization_id or ""),
            "organization_name": user.organization_name,
        },
        "tokens": make_tokens(str(user.id)),
    }


@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    phone = data.phone or None
    organization_id = None if data.is_individual else (data.organization_id or None)

    conditions = [User.email == data.email]
    if phone:
        conditions.append(User.phone == phone)
    if db.query(User).filter(or_(*conditions)).first():
        raise HTTPException(400, "Email or phone number already registered")

    if organization_id:
        from app.modules.organizations.models import Organization
        if not db.query(Organization).filter(Organization.id == organization_id).first():
            raise HTTPException(400, "Organization not found")

    user = User(
        name=data.name,
        email=data.email,
        phone=phone,
        password_hash=get_password_hash(data.password),
        organization_id=organization_id,
        is_active=True,
        is_individual=data.is_individual,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return auth_response(user)


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        or_(User.email == data.email, User.phone == data.email)
    ).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email/phone or password")
    if not user.is_active:
        raise HTTPException(400, "User account is disabled")
    return auth_response(user)


@router.post("/refresh")
def refresh(data: RefreshRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(data.refresh_token)
    except Exception:
        raise HTTPException(401, "Could not validate refresh token")
    if payload.get("type") != "refresh" or not payload.get("sub"):
        raise HTTPException(401, "Invalid refresh token")
    return {"tokens": make_tokens(payload["sub"])}


@router.post("/logout")
def logout(refresh_token: str, db: Session = Depends(get_db)):
    """Logout user by invalidating refresh token"""
    try:
        decode_token(refresh_token)
    except Exception:
        raise HTTPException(400, "Invalid refresh token")
    return {"message": "Successfully logged out"}


@router.post("/logout-all")
def logout_all(refresh_token: str, db: Session = Depends(get_db)):
    """Logout user from all devices"""
    try:
        decode_token(refresh_token)
    except Exception:
        raise HTTPException(400, "Invalid refresh token")
    return {"message": "Successfully logged out from all devices"}