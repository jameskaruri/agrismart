"""AgriSmart Crop Management Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class CropType(Base):
    """Crop catalog"""
    __tablename__ = "crop_types"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "Maize", "Beans", "Dairy"
    category = Column(String(50))  # e.g., " cereal", "vegetable", "fruit"
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    varieties = relationship("CropVariety", back_populates="crop_type")


class CropVariety(Base):
    """Crop varieties"""
    __tablename__ = "crop_varieties"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_type_id = Column(String(36), ForeignKey("crop_types.id"), nullable=False)
    name = Column(String(100), nullable=False)  # e.g., "H614", "H513"
    maturity_days = Column(Integer)  # Days to maturity
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_type = relationship("CropType", back_populates="varieties")
    crop_cycles = relationship("CropCycle", back_populates="variety")


class CropCycle(Base):
    """Planting cycles"""
    __tablename__ = "crop_cycles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    plot_id = Column(String(36), ForeignKey("plots.id"), nullable=False)
    variety_id = Column(String(36), ForeignKey("crop_varieties.id"), nullable=False)
    planting_date = Column(DateTime, nullable=False)
    expected_harvest_date = Column(DateTime)
    expected_production = Column(Numeric(10, 2))  # Expected yield
    actual_production = Column(Numeric(10, 2))  # Actual yield harvested
    status = Column(String(50), default="active")  # active, completed, abandoned
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="crop_cycles")
    plot = relationship("Plot", back_populates="crop_cycles")
    variety = relationship("CropVariety", back_populates="crop_cycles")
    crop_stages = relationship("CropStageLog", back_populates="crop_cycle")
    crop_activities = relationship("CropActivity", back_populates="crop_cycle")
    spray_records = relationship("SprayRecord", back_populates="crop_cycle")
    harvest_records = relationship("HarvestRecord", back_populates="crop_cycle")
    crop_losses = relationship("CropLoss", back_populates="crop_cycle")


class CropStage(Base):
    """Crop stage definitions"""
    __tablename__ = "crop_stages"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_type_id = Column(String(36), ForeignKey("crop_types.id"), nullable=False)
    stage_name = Column(String(100), nullable=False)  # e.g., " vegetative", " flowering"
    description = Column(Text)
    order_index = Column(Integer)  # Sequential stage order

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_type = relationship("CropType", back_populates="stages")


class CropStageLog(Base):
    """Recorded growth stages"""
    __tablename__ = "crop_cycle_stage_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_cycle_id = Column(String(36), ForeignKey("crop_cycles.id"), nullable=False)
    stage_id = Column(String(36), ForeignKey("crop_stages.id"), nullable=False)
    observed_at = Column(DateTime, nullable=False)
    findings = Column(Text)

    # Relationships
    crop_cycle = relationship("CropCycle", back_populates="crop_stages")
    stage = relationship("CropStage", back_populates="stage_logs")


class CropActivity(Base):
    """Field activities"""
    __tablename__ = "crop_activities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_cycle_id = Column(String(36), ForeignKey("crop_cycles.id"), nullable=False)
    activity_type = Column(String(100), nullable=False)  # planting, weeding, spraying, harvesting, etc.
    date = Column(DateTime, nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"))  # Fertilizer, pesticide, etc.
    quantity = Column(Numeric(10, 2))
    rate = Column(String)  # Application rate
    observations = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_cycle = relationship("CropCycle", back_populates="crop_activities")
    product = relationship("Product", back_populates="crop_activities")


class SprayRecord(Base):
    """Spraying events"""
    __tablename__ = "spray_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_cycle_id = Column(String(36), ForeignKey("crop_cycles.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    application_date = Column(DateTime, nullable=False)
    application_rate = Column(String)
    quantity_used = Column(Numeric(10, 2))
    water_volume = Column(Numeric(10, 2))
    weather_conditions = Column(Text)
    operator = Column(String)
    pre_harvest_interval = Column(String)  # Days
    re_entry_interval = Column(String)  # Days
    follow_up_date = Column(DateTime)
    target = Column(String)  # Target pest, disease or weed
    target_pest = Column(String)
    target_disease = Column(String)
    target_weed = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_cycle = relationship("CropCycle", back_populates="spray_records")
    product = relationship("Product", back_populates="spray_records")


class HarvestRecord(Base):
    """Harvest data"""
    __tablename__ = "harvest_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_cycle_id = Column(String(36), ForeignKey("crop_cycles.id"), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)  # Actual quantity harvested
    harvest_date = Column(DateTime, nullable=False)
    quality_grade = Column(String)  # e.g., "Grade A", "Standard"
    losses = Column(Numeric(10, 2))  # Quantity lost
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_cycle = relationship("CropCycle", back_populates="harvest_records")


class CropLoss(Base):
    """Production losses"""
    __tablename__ = "crop_losses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    crop_cycle_id = Column(String(36), ForeignKey("crop_cycles.id"), nullable=False)
    loss_type = Column(String(50))  # e.g., "pest", "disease", "weather", "theft"
    quantity = Column(Numeric(10, 2))
    date_recorded = Column(DateTime, nullable=False)
    cause_description = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    crop_cycle = relationship("CropCycle", back_populates="crop_losses")