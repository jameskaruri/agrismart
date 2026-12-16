"""AgriSmart Farms Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Farm(Base):
    """Farm record"""
    __tablename__ = "farms"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String(100), nullable=False)
    location = Column(String(200))
    area = Column(Numeric(10, 2))
    area_unit = Column(String(20), default="acre")
    ownership_type = Column(String(50))
    farm_type = Column(String(50))
    main_activities = Column(Text)
    status = Column(String(20), default="active")
    image_url = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="farms")
    farm_members = relationship("FarmMember", back_populates="farm")
    plots = relationship("Plot", back_populates="farm")
    crop_cycles = relationship("CropCycle", back_populates="farm")
    livestock_groups = relationship("LivestockGroup", back_populates="farm")
    expenses = relationship("Expense", back_populates="farm")
    income_records = relationship("Income", back_populates="farm")
    production_records = relationship("ProductionRecord", back_populates="farm")
    tasks = relationship("Task", back_populates="farm")
    budgets = relationship("Budget", back_populates="farm")
    warehouses = relationship("Warehouse", back_populates="farm")


class FarmMember(Base):
    """Farm access membership"""
    __tablename__ = "farm_members"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    role_id = Column(String(36), ForeignKey("roles.id"), nullable=False)
    status = Column(String(20), default="active")

    __table_args__ = (
        Index("ix_farm_members_farm_id", "farm_id"),
        Index("ix_farm_members_user_id", "user_id"),
        Index("ix_farm_members_role_id", "role_id"),
    )

    # Relationships
    farm = relationship("Farm", back_populates="farm_members")
    user = relationship("User", back_populates="farm_assignments")
    role = relationship("Role", back_populates="farm_members")


class LivestockGroup(Base):
    """Herd/flock records"""
    __tablename__ = "livestock_groups"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="active")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="livestock_groups")
    animals = relationship("Animal", back_populates="livestock_group")