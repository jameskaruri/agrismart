"""AgriSmart Livestock Management Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class AnimalSpecies(Base):
    """Species catalog"""
    __tablename__ = "animal_species"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "Dairy cattle", "Goats", "Poultry"
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    breeds = relationship("AnimalBreed", back_populates="species")


class AnimalBreed(Base):
    """Breed catalog"""
    __tablename__ = "animal_breeds"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    species_id = Column(String(36), ForeignKey("animal_species.id"), nullable=False)
    name = Column(String(100), nullable=False)  # e.g., "Friesian", "Holstein", "Kenyan local"
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    species = relationship("AnimalSpecies", back_populates="breeds")
    breeds = relationship("Animal", back_populates="breed")


class LivestockGroup(Base):
    """Herd/flock records"""
    __tablename__ = "livestock_groups"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String(50), default="active")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="livestock_groups")
    animals = relationship("Animal", back_populates="livestock_group")
    production_records = relationship("ProductionRecord", back_populates="livestock_group")
    feed_allocations = relationship("FeedAllocation", back_populates="livestock_group")
    feed_consumption = relationship("FeedConsumption", back_populates="livestock_group")


class Animal(Base):
    """Individual animals"""
    __tablename__ = "animals"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"), nullable=False)
    livestock_group_id = Column(String(36), ForeignKey("livestock_groups.id"))
    tag_number = Column(String, nullable=False, unique=True)  # Physical identification
    breed_id = Column(String(36), ForeignKey("animal_breeds.id"))
    name = Column(String(100))  # Optional animal name
    sex = Column(String)  # Male or female
    date_of_birth = Column(DateTime)  # Actual or estimated
    acquisition_date = Column(DateTime)  # Date purchased or acquired
    acquisition_cost = Column(Numeric(10, 2))  # Purchase cost
    weight = Column(Numeric(10, 2))  # Recorded body weight
    health_status = Column(String(20))  # Current health status
    production_status = Column(String(20))  # Dairy, breeding, meat, etc.
    assigned_farm = relationship("Farm", foreign_keys=[farm_id])

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    livestock_group = relationship("LivestockGroup", back_populates="animals")
    breed = relationship("AnimalBreed", back_populates="breeds")
    animal_health_records = relationship("AnimalHealthRecord", back_populates="animal")
    animal_weights = relationship("AnimalWeight", back_populates="animal")
    feed_allocations = relationship("FeedAllocation", back_populates="animal")
    animal_movements_from = relationship(
        "AnimalMovement", foreign_keys=["from_animal_id"]
    )
    animal_movements_to = relationship(
        "AnimalMovement", foreign_keys=["to_animal_id"]
    )
    production_records = relationship("ProductionRecord", back_populates="animal")
    vaccinations = relationship("VaccinationRecord", back_populates="animal")
    breeding_records_as_sire = relationship(
        "BreedingRecord", foreign_keys=["sire_id"]
    )
    breeding_records_as_mother = relationship(
        "BreedingRecord", foreign_keys=["mother_id"]
    )