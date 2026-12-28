"""AgriSmart Procurement Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/procurement", tags=["Procurement"])


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def create_purchase_order(supplier: str, total_amount: float, farm_id: str = None):
    return {"id": "po-1", "supplier": supplier, "total_amount": total_amount, "status": "pending"}


@router.get("/orders")
def list_purchase_orders(farm_id: str = None):
    return {"orders": [], "farm_id": farm_id}