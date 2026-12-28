"""AgriSmart Livestock Production Models"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ProductionType(Base):
    """Production types: Milk, eggs, meat, etc."""
    __tablename__ = "production_types"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "Milk", "Eggs", "Weight gain"
    unit = Column(String(100), nullable=False)  # e.g., "litres", "kg", "pieces"
    description = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    records = relationship("ProductionRecord", back_populates="type")


class ProductionRecord(Base):
    """Production events"""
    __tablename__ = "production_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    animal_id = Column(String(36), ForeignKey("animals.id"))  # Individual animal
    livestock_group_id = Column(String(36), ForeignKey("livestock_groups.id"))  # Or group
    type_id = Column(String(36), ForeignKey("production_types.id"), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)
    date = Column(DateTime, nullable=False)
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="production_records")
    animal = relationship("Animal", back_populates="production_records")
    livestock_group = relationship("LivestockGroup", back_populates="production_records")
    type = relationship("ProductionType", back_populates="records")


class AnimalWeight(Base):
    """Weight history"""
    __tablename__ = "animal_weights"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    weight = Column(Numeric(10, 2), nullable=False)
    recorded_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    notes = Column(Text)

    # Relationships
    animal = relationship("Animal", back_populates="animal_weights")


class FeedType(Base):
    """Feed catalog"""
    __tablename__ = "feed_types"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    category = Column(String(50))  # e.g., "concentrate", "roughage", "mineral"
    nutritional_info = Column(JSON)  # Protein, fiber, etc.
    unit_cost = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    allocations = relationship("FeedAllocation", back_populates="feed")
    consumption_records = relationship("FeedConsumption", back_populates="feed")


class FeedAllocation(Base):
    """Feed allocation to animals/groups"""
    __tablename__ = "feed_allocations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"))
    livestock_group_id = Column(String(36), ForeignKey("livestock_groups.id"))
    feed_id = Column(String(36), ForeignKey("feed_types.id"), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)
    allocation_date = Column(DateTime, nullable=False)
    cost = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="feed_allocations")
    livestock_group = relationship("LivestockGroup", back_populates="feed_allocations")
    feed = relationship("FeedType", back_populates="allocations")


class FeedConsumption(Base):
    """Actual feed consumption"""
    __tablename__ = "feed_consumption"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    feed_id = Column(String(36), ForeignKey("feed_types.id"), nullable=False)
    livestock_group_id = Column(String(36), ForeignKey("livestock_groups.id"))
    quantity = Column(Numeric(10, 2), nullable=False)
    date = Column(DateTime, nullable=False)
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    feed = relationship("FeedType", back_populates="consumption_records")
    livestock_group = relationship("LivestockGroup", back_populates="feed_consumption")