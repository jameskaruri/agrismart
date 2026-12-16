"""AgriSmart Users Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_organization_id, set_organization_context
from app.modules.users.models import User, UserSession

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(
    name: str,
    email: str,
    phone: str,
    password: str,
    organization_id: str,
    db: Session = Depends(get_db)
):
    """Create a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == email) | (User.phone == phone)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or phone number already registered"
        )

    from app.core.security import get_password_hash

    user = User(
        name=name,
        email=email,
        phone=phone,
        password_hash=get_password_hash(password),
        organization_id=organization_id,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "organization_id": user.organization_id,
        "is_active": user.is_active
    }


@router.get("/")
def list_users(
    db: Session = Depends(get_db),
    organization_id: str = None
):
    """List all users in organization"""
    users = db.query(User).filter(User.organization_id == organization_id).all()
    return [
        {
            "id": str(user.id),
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "organization_id": user.organization_id,
            "is_active": user.is_active
        }
        for user in users
    ]


@router.get("/{user_id}")
def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    organization_id: str = None
):
    """Get user by ID"""
    user = db.query(User).filter(
        User.id == user_id,
        User.organization_id == organization_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "organization_id": user.organization_id,
        "is_active": user.is_active
    }


@router.put("/{user_id}")
def update_user(
    user_id: str,
    name: str = None,
    email: str = None,
    phone: str = None,
    status: str = None,
    is_active: bool = None,
    db: Session = Depends(get_db),
    organization_id: str = None
):
    """Update user"""
    user = db.query(User).filter(
        User.id == user_id,
        User.organization_id == organization_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if name:
        user.name = name
    if email:
        user.email = email
    if phone:
        user.phone = phone
    if status:
        user.status = status
    if is_active is not None:
        user.is_active = is_active

    db.commit()
    db.refresh(user)

    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "organization_id": user.organization_id,
        "is_active": user.is_active
    }


@router.delete("/{user_id}")
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    organization_id: str = None
):
    """Delete user"""
    user = db.query(User).filter(
        User.id == user_id,
        User.organization_id == organization_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}