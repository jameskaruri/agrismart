"""AgriSmart Employees Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_employee(name: str, email: str, farm_id: str, role: str = None):
    return {"id": "emp-1", "name": name, "email": email, "farm_id": farm_id, "role": role}


@router.get("/")
def list_employees(farm_id: str = None):
    return {"employees": [], "farm_id": farm_id}