"""AgriSmart Finance Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/finance", tags=["Finance"])


@router.post("/transactions", status_code=status.HTTP_201_CREATED)
def create_transaction(
    type: str,
    amount: float,
    description: str = None,
    farm_id: str = None
):
    return {"id": "txn-1", "type": type, "amount": amount, "description": description}


@router.get("/transactions")
def list_transactions(farm_id: str = None, type: str = None):
    return {"transactions": [], "farm_id": farm_id, "type": type}