"""AgriSmart Crops Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_organization_id, set_organization_context
from app.modules.crops.models import (
    CropType, CropVariety, CropCycle, CropStage, CropStageLog,
    CropActivity, SprayRecord, HarvestRecord, CropLoss
)

router = APIRouter(prefix="/crops", tags=["Crops"])


# Crop Types
@router.post("/types", status_code=status.HTTP_201_CREATED)
def create_crop_type(
    name: str,
    category: str = None,
    description: str = None,
    db: Session = Depends(get_db)
):
    """Create a new crop type"""
    crop_type = CropType(name=name, category=category, description=description)
    db.add(crop_type)
    db.commit()
    db.refresh(crop_type)
    return {"id": str(crop_type.id), "name": crop_type.name, "category": crop_type.category}


@router.get("/types")
def list_crop_types(db: Session = Depends(get_db)):
    """List all crop types"""
    types = db.query(CropType).filter(CropType.is_active == True).all()
    return [{"id": str(t.id), "name": t.name, "category": t.category, "description": t.description} for t in types]


# Crop Varieties
@router.post("/varieties", status_code=status.HTTP_201_CREATED)
def create_crop_variety(
    crop_type_id: str,
    name: str,
    maturity_days: int = None,
    description: str = None,
    db: Session = Depends(get_db)
):
    """Create a new crop variety"""
    variety = CropVariety(
        crop_type_id=crop_type_id,
        name=name,
        maturity_days=maturity_days,
        description=description
    )
    db.add(variety)
    db.commit()
    db.refresh(variety)
    return {"id": str(variety.id), "name": variety.name, "crop_type_id": variety.crop_type_id}


@router.get("/varieties")
def list_crop_varieties(crop_type_id: str = None, db: Session = Depends(get_db)):
    """List crop varieties"""
    query = db.query(CropVariety).filter(CropVariety.is_active == True)
    if crop_type_id:
        query = query.filter(CropVariety.crop_type_id == crop_type_id)
    varieties = query.all()
    return [{"id": str(v.id), "name": v.name, "crop_type_id": v.crop_type_id, "maturity_days": v.maturity_days} for v in varieties]


# Crop Cycles
@router.post("/cycles", status_code=status.HTTP_201_CREATED)
def create_crop_cycle(
    farm_id: str,
    plot_id: str,
    variety_id: str,
    planting_date: str,
    expected_harvest_date: str = None,
    expected_production: float = None,
    notes: str = None,
    db: Session = Depends(get_db)
):
    """Create a new crop cycle"""
    from datetime import datetime
    cycle = CropCycle(
        farm_id=farm_id,
        plot_id=plot_id,
        variety_id=variety_id,
        planting_date=datetime.fromisoformat(planting_date),
        expected_harvest_date=datetime.fromisoformat(expected_harvest_date) if expected_harvest_date else None,
        expected_production=expected_production,
        notes=notes
    )
    db.add(cycle)
    db.commit()
    db.refresh(cycle)
    return {"id": str(cycle.id), "farm_id": cycle.farm_id, "status": cycle.status}


@router.get("/cycles")
def list_crop_cycles(farm_id: str = None, plot_id: str = None, status: str = None, db: Session = Depends(get_db)):
    """List crop cycles"""
    query = db.query(CropCycle)
    if farm_id:
        query = query.filter(CropCycle.farm_id == farm_id)
    if plot_id:
        query = query.filter(CropCycle.plot_id == plot_id)
    if status:
        query = query.filter(CropCycle.status == status)
    cycles = query.all()
    return [
        {
            "id": str(c.id),
            "farm_id": c.farm_id,
            "plot_id": c.plot_id,
            "variety_id": c.variety_id,
            "planting_date": c.planting_date,
            "status": c.status
        }
        for c in cycles
    ]


# Crop Activities
@router.post("/activities", status_code=status.HTTP_201_CREATED)
def create_crop_activity(
    crop_cycle_id: str,
    activity_type: str,
    date: str,
    product_id: str = None,
    quantity: float = None,
    rate: str = None,
    observations: str = None,
    db: Session = Depends(get_db)
):
    """Record a crop activity"""
    from datetime import datetime
    activity = CropActivity(
        crop_cycle_id=crop_cycle_id,
        activity_type=activity_type,
        date=datetime.fromisoformat(date),
        product_id=product_id,
        quantity=quantity,
        rate=rate,
        observations=observations
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return {"id": str(activity.id), "activity_type": activity.activity_type, "date": activity.date}


@router.get("/cycles/{cycle_id}/activities")
def list_crop_activities(cycle_id: str, db: Session = Depends(get_db)):
    """List activities for a crop cycle"""
    activities = db.query(CropActivity).filter(CropActivity.crop_cycle_id == cycle_cycle_id).all()
    return [
        {
            "id": str(a.id),
            "activity_type": a.activity_type,
            "date": a.date,
            "product_id": a.product_id,
            "quantity": a.quantity
        }
        for a in activities
    ]


# Spray Records
@router.post("/spray-records", status_code=status.HTTP_201_CREATED)
def create_spray_record(
    crop_cycle_id: str,
    product_id: str,
    application_date: str,
    application_rate: str = None,
    quantity_used: float = None,
    water_volume: float = None,
    weather_conditions: str = None,
    operator: str = None,
    target_pest: str = None,
    target_disease: str = None,
    target_weed: str = None,
    db: Session = Depends(get_db)
):
    """Record a spray event"""
    from datetime import datetime
    spray = SprayRecord(
        crop_cycle_id=crop_cycle_id,
        product_id=product_id,
        application_date=datetime.fromisoformat(application_date),
        application_rate=application_rate,
        quantity_used=quantity_used,
        water_volume=water_volume,
        weather_conditions=weather_conditions,
        operator=operator,
        target_pest=target_pest,
        target_disease=target_disease,
        target_weed=target_weed
    )
    db.add(spray)
    db.commit()
    db.refresh(spray)
    return {"id": str(spray.id), "application_date": spray.application_date}


@router.get("/cycles/{cycle_id}/spray-records")
def list_spray_records(cycle_id: str, db: Session = Depends(get_db)):
    """List spray records for a crop cycle"""
    records = db.query(SprayRecord).filter(SprayRecord.crop_cycle_id == cycle_id).all()
    return [
        {
            "id": str(r.id),
            "application_date": r.application_date,
            "product_id": r.product_id,
            "quantity_used": r.quantity_used,
            "target_pest": r.target_pest,
            "target_disease": r.target_disease
        }
        for r in records
    ]


# Harvest Records
@router.post("/harvest-records", status_code=status.HTTP_201_CREATED)
def create_harvest_record(
    crop_cycle_id: str,
    quantity: float,
    harvest_date: str,
    quality_grade: str = None,
    losses: float = None,
    notes: str = None,
    db: Session = Depends(get_db)
):
    """Record harvest data"""
    from datetime import datetime
    harvest = HarvestRecord(
        crop_cycle_id=crop_cycle_id,
        quantity=quantity,
        harvest_date=datetime.fromisoformat(harvest_date),
        quality_grade=quality_grade,
        losses=losses,
        notes=notes
    )
    db.add(harvest)
    db.commit()
    db.refresh(harvest)
    return {"id": str(harvest.id), "quantity": harvest.quantity, "harvest_date": harvest.harvest_date}


@router.get("/cycles/{cycle_id}/harvest-records")
def list_harvest_records(cycle_id: str, db: Session = Depends(get_db)):
    """List harvest records for a crop cycle"""
    records = db.query(HarvestRecord).filter(HarvestRecord.crop_cycle_id == cycle_id).all()
    return [
        {
            "id": str(r.id),
            "quantity": r.quantity,
            "harvest_date": r.harvest_date,
            "quality_grade": r.quality_grade
        }
        for r in records
    ]