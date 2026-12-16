"""AgriSmart Organizations Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_organization_id, set_organization_context
from app.modules.organizations.models import Organization

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=None)
def create_organization(
    name: str,
    country: str,
    currency: str = "KES",
    db: Session = Depends(get_db)
):
    """Create a new organization"""
    # Check if organization already exists
    existing = db.query(Organization).filter(Organization.name == name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organization with this name already exists"
        )

    organization = Organization(
        name=name,
        country=country,
        currency=currency,
        status="active"
    )
    db.add(organization)
    db.commit()
    db.refresh(organization)

    return {
        "id": str(organization.id),
        "name": organization.name,
        "country": organization.country,
        "currency": organization.currency,
        "status": organization.status
    }


@router.get("/", response_model=None)
def list_organizations(
    db: Session = Depends(get_db)
):
    """List all organizations user has access to"""
    organizations = db.query(Organization).all()
    return [
        {
            "id": str(org.id),
            "name": org.name,
            "country": org.country,
            "currency": org.currency,
            "status": org.status
        }
        for org in organizations
    ]