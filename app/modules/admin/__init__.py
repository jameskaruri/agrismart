"""AgriSmart Admin Module"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_organization_id, set_organization_context
from app.modules.admin.models import AdminUser, AdminSession, SystemLog, SystemSetting, SecurityEvent
from app.modules.users.models import User
from app.modules.farms.models import Farm
from app.modules.crops.models import CropCycle
from app.modules.subscriptions.models import Subscription
from app.modules.tasks.models import Task

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
def get_admin_dashboard(
    db: Session = Depends(get_db),
    organization_id: str = None
):
    """Get admin dashboard statistics"""
    # This would return aggregated statistics across the organization
    dashboard_data = {
        "total_users": db.query(User).filter(User.organization_id == organization_id).count(),
        "active_farms": db.query(Farm).filter(Farm.organization_id == organization_id).count(),
        "total_crops": db.query(CropCycle).filter(
            CropCycle.farm_id.in_(
                db.query(Farm.id).filter(Farm.organization_id == organization_id).subquery()
            )
        ).count(),
        "active_subscriptions": db.query(Subscription).filter(
            Subscription.organization_id == organization_id,
            Subscription.status == "active"
        ).count(),
        "pending_tasks": db.query(Task).filter(
            Task.farm_id.in_(
                db.query(Farm.id).filter(Farm.organization_id == organization_id).subquery()
            ),
            Task.status == "pending"
        ).count(),
        "system_logs_count": db.query(SystemLog).count(),
        "security_events": db.query(SecurityEvent).filter(SecurityEvent.resolved == False).count()
    }

    return dashboard_data


@router.get("/system-logs")
def list_system_logs(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List system logs"""
    logs = db.query(SystemLog).order_by(SystemLog.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": str(log.id),
            "user_id": log.user_id,
            "admin_id": log.admin_id,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "timestamp": log.timestamp
        }
        for log in logs
    ]


@router.get("/security-events")
def list_security_events(
    resolved: bool = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List security events"""
    query = db.query(SecurityEvent)

    if resolved is not None:
        query = query.filter(SecurityEvent.resolved == resolved)

    events = query.order_by(SecurityEvent.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": str(event.id),
            "event_type": event.event_type,
            "severity": event.severity,
            "user_id": event.user_id,
            "ip_address": event.ip_address,
            "description": event.description,
            "resolved": event.resolved,
            "resolved_by": event.resolved_by,
            "resolved_at": event.resolved_at,
            "timestamp": event.timestamp
        }
        for event in events
    ]


@router.put("/security-events/{event_id}/resolve")
def resolve_security_event(
    event_id: str,
    resolved_by: str,
    db: Session = Depends(get_db)
):
    """Resolve a security event"""
    from datetime import datetime

    event = db.query(SecurityEvent).filter(SecurityEvent.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Security event not found"
        )

    event.resolved = True
    event.resolved_by = resolved_by
    event.resolved_at = datetime.now()

    db.commit()
    db.refresh(event)

    return {
        "id": str(event.id),
        "event_type": event.event_type,
        "severity": event.severity,
        "user_id": event.user_id,
        "ip_address": event.ip_address,
        "description": event.description,
        "resolved": event.resolved,
        "resolved_by": event.resolved_by,
        "resolved_at": event.resolved_at,
        "timestamp": event.timestamp
    }


@router.get("/system-settings")
def list_system_settings(
    db: Session = Depends(get_db)
):
    """List system settings"""
    settings = db.query(SystemSetting).all()
    return [
        {
            "id": str(setting.id),
            "setting_key": setting.setting_key,
            "setting_value": setting.setting_value,
            "description": setting.description,
            "is_encrypted": setting.is_encrypted,
            "updated_at": setting.updated_at,
            "updated_by": setting.updated_by
        }
        for setting in settings
    ]


@router.put("/system-settings/{setting_key}")
def update_system_setting(
    setting_key: str,
    setting_value: str,
    updated_by: str,
    is_encrypted: bool = False,
    db: Session = Depends(get_db)
):
    """Update system setting"""
    setting = db.query(SystemSetting).filter(SystemSetting.setting_key == setting_key).first()

    if not setting:
        setting = SystemSetting(
            setting_key=setting_key,
            setting_value=setting_value,
            description="System setting",
            is_encrypted=is_encrypted,
            updated_by=updated_by
        )
        db.add(setting)
    else:
        setting.setting_value = setting_value
        setting.is_encrypted = is_encrypted
        setting.updated_by = updated_by

    db.commit()
    db.refresh(setting)

    return {
        "id": str(setting.id),
        "setting_key": setting.setting_key,
        "setting_value": setting.setting_value,
        "description": setting.description,
        "is_encrypted": setting.is_encrypted,
        "updated_at": setting.updated_at,
        "updated_by": setting.updated_by
    }


@router.post("/admin-users")
def create_admin_user(
    user_id: str,
    permissions: list,
    access_level: str = "standard",
    db: Session = Depends(get_db)
):
    """Create an admin user"""
    existing = db.query(AdminUser).filter(AdminUser.user_id == user_id).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin user already exists for this user"
        )

    admin_user = AdminUser(
        user_id=user_id,
        permissions=permissions,
        access_level=access_level
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)

    return {
        "id": str(admin_user.id),
        "user_id": admin_user.user_id,
        "permissions": admin_user.permissions,
        "access_level": admin_user.access_level
    }