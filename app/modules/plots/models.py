"""AgriSmart Plot Management Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func, func
from app.core.database import Base


class Plot(Base):
    """Plot boundaries"""
    __tablename__ = "plots"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    plot_number = Column(Integer, nullable=False)  # Plot number within farm
    plot_name = Column(String(100))  # Optional plot name
    area = Column(Numeric(10, 2), nullable=False)  # Plot area in hectares
    area_unit = Column(String(50), default="hectares")  # Note: spec uses hectares for yield
    soil_type = Column(String(50))  # e.g., "sandy clay", "loam", etc.
    soil_fertility = Column(String)  # High, medium, low
    soil_ph_level = Column(Numeric(3, 2))  # pH level
    boundaries = Column(Text)  # GPS boundary points: [{"lat": ..., "lng": ...}]
    elevation = Column(Numeric(10, 2))  # Elevation in meters
    microclimate = Column(String)  # e.g., "shaded", "windy", "well-drained"
    status = Column(String(50), default="available")  # available, planted, fallow

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="plots")
    crop_cycles = relationship("CropCycle", back_populates="plot")
