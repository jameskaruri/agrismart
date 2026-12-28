"""AgriSmart Subscriptions Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_subscription(user_id: str, plan_type: str, price: float):
    return {"id": "sub-1", "user_id": user_id, "plan_type": plan_type, "price": price}


@router.get("/")
def list_subscriptions():
    return {"subscriptions": []}