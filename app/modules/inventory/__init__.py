"""AgriSmart Inventory Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(
    name: str,
    category: str,
    unit: str,
    quantity: float = 0,
    farm_id: str = None,
    db: Session = Depends(None)
):
    """Create a new inventory item"""
    from app.core.database import get_db
    from app.modules.inventory.models import InventoryItem
    db = next(get_db())
    item = InventoryItem(name=name, category=category, unit=unit, quantity=quantity, farm_id=farm_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": str(item.id), "name": item.name, "quantity": item.quantity}


@router.get("/items")
def list_items(farm_id: str = None, category: str = None):
    return {"message": "Inventory items list", "farm_id": farm_id, "category": category}


@router.get("/items/{id}")
def get_item(id: str):
    return {"id": id, "name": "example item"}