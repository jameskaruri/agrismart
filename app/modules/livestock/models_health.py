"""AgriSmart Livestock Health Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class AnimalHealthRecord(Base):
    """Animal health history"""
    __tablename__ = "animal_health_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    diagnosis = Column(String)  # Disease or condition
    date = Column(DateTime, nullable=False)
    description = Column(Text)
    veterinarian = Column(String)
    cost = Column(Numeric(10, 2))
    follow_up_date = Column(DateTime)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="animal_health_records")


class TreatmentRecord(Base):
    """Medication history"""
    __tablename__ = "treatments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    medicine_id = Column(String(36), ForeignKey("products.id"))  # Product/Veterinary medicine
    dosage = Column(String)  # e.g., "10ml", "500mg"
    administration_date = Column(DateTime, nullable=False)
    responsible_person = Column(String)
    veterinarian = Column(String)
    follow_up_date = Column(DateTime)
    withdrawal_period = Column(String)  # Days until safe for produce
    cost = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="treatments")
    medicine = relationship("Product", back_populates="treatments")


class VaccinationRecord(Base):
    """Vaccination records"""
    __tablename__ = "vaccinations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    vaccine_id = Column(String(36), ForeignKey("products.id"))  # Vaccine product
    date = Column(DateTime, nullable=False)
    administered_by = Column(String)
    batch_number = Column(String)
    next_due_date = Column(DateTime)
    cost = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="vaccinations")


class BreedingRecord(Base):
    """Breeding events"""
    __tablename__ = "breeding_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    sire_id = Column(String(36), ForeignKey("animals.id"))  # Father
    breeding_date = Column(DateTime)
    insemination_date = Column(DateTime)
    expected_delivery = Column(DateTime)
    actual_delivery = Column(DateTime)
    pregnancy_confirmation = Column(DateTime)
    outcome = Column(String)  # live, stillbirth, abortion, infertile
    offspring_id = Column(String)  # System-generated ID of offspring
    cost = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="breeding_records_as_sire")
    sire = relationship("Animal", foreign_keys=[sire_id])
    mother = relationship("Animal", foreign_keys=[animal_id])
    offspring = relationship("Animal", foreign_keys=[offspring_id])


class PregnancyRecord(Base):
    """Pregnancy tracking"""
    __tablename__ = "pregnancy_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    expected_delivery = Column(DateTime)
    actual_delivery = Column(DateTime)
    days_to_delivery = Column(Integer)
    confirmed_at = Column(DateTime)
    confirmed_by = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="pregnancy_records")


class MortalityRecord(Base):
    """Death records"""
    __tablename__ = "mortality_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    animal_id = Column(String(36), ForeignKey("animals.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    cause = Column(String)  # e.g., "disease", "old age", "predator", "unknown"
    description = Column(Text)
    cost_loss = Column(Numeric(10, 2))  # Economic loss

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="mortality_records")