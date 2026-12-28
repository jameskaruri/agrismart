"""AgriSmart Plots Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

router = APIRouter(prefix="/plots", tags=["Plots"])

from app.core.database import get_db
from app.modules.plots.models import Plot


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_plot(
    name: str,
    farm_id: str,
    area: float,
    area_unit: str = "acre",
    soil_type: str = None,
    boundaries: str = None,
    db: Session = Depends(get_db)
):
    """Create a new plot"""
    plot = Plot(
        name=name,
        farm_id=farm_id,
        area=area,
        area_unit=area_unit,
        soil_type=soil_type,
        boundaries=boundaries
    )
    db.add(plot)
    db.commit()
    db.refresh(plot)
    return {"id": str(plot.id), "name": plot.name, "area": str(plot.area)}


@router.get("/")
def list_plots(farm_id: str = None, db: Session = Depends(get_db)):
    """List all plots"""
    query = db.query(Plot)
    if farm_id:
        query = query.filter(Plot.farm_id == farm_id)
    plots = query.all()
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "farm_id": p.farm_id,
            "area": str(p.area),
            "soil_type": p.soil_type,
            "status": p.status
        }
        for p in plots
    ]


@router.get("/{id}")
def get_plot(id: str, db: Session = Depends(get_db)):
    """Get plot by ID"""
    plot = db.query(Plot).filter(Plot.id == id).first()
    if not plot:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plot not found")
    return {"id": str(plot.id), "name": plot.name, "farm_id": plot.farm_id}