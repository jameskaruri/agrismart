"""AgriSmart Tasks Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func, func
from app.core.database import Base


class Task(Base):
    """Task/assignment record"""
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    assigned_user_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    task_type = Column(String(50))  # e.g., "harvesting", "spraying", "feeding", "maintenance"
    priority = Column(String(50), default="medium")  # low, medium, high, urgent
    status = Column(String(50), default="pending")  # pending, in_progress, completed, cancelled, deferred
    due_date = Column(DateTime)  # Optional deadline
    start_date = Column(DateTime)  # When task was started
    completion_date = Column(DateTime)  # When task was completed
    estimated_hours = Column(Numeric(5, 2))  # Estimated time to complete
    actual_hours = Column(Numeric(5, 2))  # Actual time spent
    assigned_by = Column(String)  # User who assigned the task
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="tasks")
    assigned_user = relationship("User", back_populates="tasks")


class TaskActivity(Base):
    """Task activity log"""
    __tablename__ = "task_activities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    activity_type = Column(String(50))  # e.g., "status_change", "note_added", "time_logged"
    description = Column(Text)
    previous_value = Column(String)  # Previous value for status changes
    new_value = Column(String)  # New value for status changes

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    task = relationship("Task", back_populates="activities")
    user = relationship("User", back_populates="task_activities")


class TaskComment(Base):
    """Task comments"""
    __tablename__ = "task_comments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    comment = Column(Text, nullable=False)

    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    task = relationship("Task", back_populates="comments")
    user = relationship("User", back_populates="task_comments")


class TaskChecklist(Base):
    """Task checklist items"""
    __tablename__ = "task_checklists"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    is_completed = Column(Boolean, default=False)
    completed_by = Column(String)  # User who completed it
    completed_at = Column(DateTime)
    order = Column(Integer, default=0)  # For ordering

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    task = relationship("Task", back_populates="checklist_items")