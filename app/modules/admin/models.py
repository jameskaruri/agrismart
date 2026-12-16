"""AgriSmart Admin Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func, func
from app.core.database import Base


class AdminUser(Base):
    """Admin user with elevated permissions"""
    __tablename__ = "admin_users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    permissions = Column(JSON)  # Array of admin permissions
    access_level = Column(String(50), default="standard")  # standard, elevated, super
    last_login = Column(DateTime)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="admin_profile")
    admin_sessions = relationship("AdminSession", back_populates="admin")


class AdminSession(Base):
    """Admin session tracking"""
    __tablename__ = "admin_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    admin_id = Column(String(36), ForeignKey("admin_users.id"), nullable=False)
    session_token = Column(String(100), unique=True, nullable=False)
    ip_address = Column(String)
    device_info = Column(Text)
    last_activity = Column(DateTime(timezone=True), server_default=func.now())

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    admin = relationship("AdminUser", back_populates="admin_sessions")


class SystemLog(Base):
    """System activity logs"""
    __tablename__ = "system_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    admin_id = Column(String(36), ForeignKey("admin_users.id"), nullable=True)
    action = Column(String(100), nullable=False)  # e.g., "user_created", "system_config_updated"
    resource_type = Column(String(50))  # e.g., "user", "organization", "farm"
    resource_id = Column(String)  # ID of the resource affected
    details = Column(Text)  # JSON or detailed description
    ip_address = Column(String)
    user_agent = Column(Text)

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="system_logs")
    admin = relationship("AdminUser", back_populates="system_logs")


class SystemSetting(Base):
    """System-wide settings and configuration"""
    __tablename__ = "system_settings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    setting_key = Column(String(100), unique=True, nullable=False)  # e.g., "mailsender_smtp_host"
    setting_value = Column(Text)  # JSON or string value
    description = Column(Text)
    is_encrypted = Column(Boolean, default=False)  # Whether the value is encrypted

    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    updated_by = Column(String)  # User who last updated


class SecurityEvent(Base):
    """Security events and alerts"""
    __tablename__ = "security_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type = Column(String(100), nullable=False)  # e.g., "failed_login", "unauthorized_access"
    severity = Column(String(50), default="medium")  # low, medium, high, critical
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    ip_address = Column(String)
    description = Column(Text)
    resolved = Column(Boolean, default=False)
    resolved_by = Column(String)  # User who resolved the issue
    resolved_at = Column(DateTime)

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="security_events")