"""AgriSmart Reports Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_report(name: str, report_type: str, farm_id: str = None):
    return {"id": "rep-1", "name": name, "report_type": report_type, "status": "completed"}


@router.get("/")
def list_reports(farm_id: str = None):
    return {"reports": [], "farm_id": farm_id}