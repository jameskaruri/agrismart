"""AgriSmart Farms Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

router = APIRouter(prefix="/farms", tags=["Farms"])

from app.core.database import get_db
from app.core.security import get_organization_id
from app.modules.farms.models import Farm, FarmMember
from app.modules.organizations.models import Organization


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_farm(
    name: str,
    organization_id: str,
    location: str = None,
    area: float = None,
    area_unit: str = "acre",
    ownership_type: str = None,
    farm_type: str = None,
    db: Session = Depends(get_db)
):
    """Create a new farm"""
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

    farm = Farm(
        name=name,
        organization_id=organization_id,
        location=location,
        area=area,
        area_unit=area_unit,
        ownership_type=ownership_type,
        farm_type=farm_type
    )
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return {
        "id": str(farm.id),
        "name": farm.name,
        "organization_id": farm.organization_id,
        "location": farm.location,
        "area": str(farm.area) if farm.area else None
    }


@router.get("/")
def list_farms(organization_id: str = None, db: Session = Depends(get_db)):
    """List all farms for an organization"""
    query = db.query(Farm)
    if organization_id:
        query = query.filter(Farm.organization_id == organization_id)
    farms = query.all()
    return [
        {
            "id": str(f.id),
            "name": f.name,
            "organization_id": f.organization_id,
            "location": f.location,
            "area": str(f.area) if f.area else None,
            "status": f.status
        }
        for f in farms
    ]


@router.get("/{id}")
def get_farm(id: str, db: Session = Depends(get_db)):
    """Get farm by ID"""
    farm = db.query(Farm).filter(Farm.id == id).first()
    if not farm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")
    return {
        "id": str(farm.id),
        "name": farm.name,
        "organization_id": farm.organization_id,
        "location": farm.location,
        "area": str(farm.area) if farm.area else None,
        "farm_type": farm.farm_type,
        "status": farm.status
    }


@router.put("/{id}")
def update_farm(id: str, db: Session = Depends(get_db), **kwargs):
    """Update farm"""
    farm = db.query(Farm).filter(Farm.id == id).first()
    if not farm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")
    for field, value in kwargs.items():
        if value is not None and hasattr(farm, field):
            setattr(farm, field, value)
    db.commit()
    db.refresh(farm)
    return {"id": str(farm.id), "name": farm.name}