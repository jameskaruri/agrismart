"""AgriSmart Employee Management Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Role(Base):
    """User roles"""
    __tablename__ = "roles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "super_admin", "farm_manager", "field_worker"
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    permissions = relationship("Permission", back_populates="role")
    farm_members = relationship("FarmMember", back_populates="role")


class Permission(Base):
    """Individual permissions"""
    __tablename__ = "permissions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "farm:create", "reports:view"
    code = Column(String(100), nullable=False)  # Unique code
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    role_permissions = relationship("RolePermission", back_populates="permission")


class RolePermission(Base):
    """Role-Permission association"""
    __tablename__ = "role_permissions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    role_id = Column(String(36), ForeignKey("roles.id"), nullable=False)
    permission_id = Column(String(36), ForeignKey("permissions.id"), nullable=False)

    __table_args__ = (
        Index("ix_role_permissions_role_id", "role_id"),
        Index("ix_role_permissions_permission_id", "permission_id"),
    )


class Employee(Base):
    """Employee records"""
    __tablename__ = "employees"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)  # Link to auth user
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String)  # Work email
    phone = Column(String)  # E.164 format
    role_id = Column(String(36), ForeignKey("roles.id"))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=True)
    hire_date = Column(DateTime, nullable=False)
    salary = Column(Numeric(12, 2))  # Monthly salary
    status = Column(String(50), default="active")  # active, inactive, terminated
    employment_type = Column(String(50))  # full_time, part_time, contract
    department = Column(String)  # e.g., "field", "administration", "finance"
    profile_photo = Column(Text)
    emergency_contact_name = Column(String(100))
    emergency_contact_phone = Column(String)
    emergency_contact_relationship = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="employees")
    user = relationship("User", back_populates="employee_profile")
    role = relationship("Role", back_populates="employees")
    farm = relationship("Farm", back_populates="employees")


class Attendance(Base):
    """Employee attendance tracking"""
    __tablename__ = "attendance"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=True)
    date = Column(DateTime, nullable=False)
    check_in = Column(DateTime)  # Actual check-in time
    check_out = Column(DateTime)  # Actual check-out time
    hours_worked = Column(Numeric(5, 2))  # Calculated hours
    status = Column(String(50), default="present")  # present, absent, late, half_day
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="attendance")
    employee = relationship("Employee", back_populates="attendance_records")


class LeaveRequest(Base):
    """Employee leave requests"""
    __tablename__ = "leave_requests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    leave_type = Column(String(50))  # annual, sick, maternity, paternity, unpaid
    days_requested = Column(Numeric(4, 2))
    status = Column(String(50), default="pending")  # pending, approved, rejected
    reason = Column(Text)
    approved_by = Column(String)  # Admin who approved
    approved_at = Column(DateTime)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    employee = relationship("Employee", back_populates="leave_requests")


class Timesheet(Base):
    """Timesheet entries for employees"""
    __tablename__ = "timesheets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    regular_hours = Column(Numeric(5, 2))
    overtime_hours = Column(Numeric(5, 2))
    total_hours = Column(Numeric(5, 2))
    activity = Column(Text)  # What work was done
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    employee = relationship("Employee", back_populates="timesheets")