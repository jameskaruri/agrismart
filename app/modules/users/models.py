"""AgriSmart Users Models"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class User(Base):
    """User account - shared across all modules"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    status = Column(String(20), default="active")
    role = Column(String(50), default="farm_worker")
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    is_individual = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="users")
    farm_assignments = relationship("FarmMember", back_populates="user")
    tasks = relationship("Task", back_populates="assigned_user")
    attendance = relationship("Attendance", back_populates="user")
    ai_conversations = relationship("AIConversation", back_populates="user")
    ai_messages = relationship("AIMessage", back_populates="user")
    employee_profile = relationship("Employee", back_populates="user", uselist=False)
    sessions = relationship("UserSession", back_populates="user")


class UserSession(Base):
    """User session for token validation"""
    __tablename__ = "user_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    refresh_token = Column(Text, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)

    user = relationship("User", back_populates="sessions")