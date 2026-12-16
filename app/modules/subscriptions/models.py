"""AgriSmart Subscription Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class SubscriptionPlan(Base):
    """Subscription plan catalog"""
    __tablename__ = "subscription_plans"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)  # e.g., "Basic", "Pro", "Enterprise"
    tier = Column(String(100), nullable=False)  # Basic, Pro, Enterprise
    price = Column(Numeric(10, 2), nullable=False)  # Monthly price
    currency = Column(String(50), default="USD")  # ISO 4217 currency code
    billing_interval = Column(String(50), default="monthly")  # monthly, yearly
    features = Column(JSON)  # List of features included
    limits = Column(JSON)  # Resource limits per tier
    is_active = Column(Boolean, default=True)
    trial_period_days = Column(Integer)  # Days of trial period
    sort_order = Column(Integer, default=0)  # For ordering in UI

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Subscription(Base):
    """Active subscriptions"""
    __tablename__ = "subscriptions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    subscription_plan_id = Column(String(36), ForeignKey("subscription_plans.id"), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime)  # Null if perpetual/annual
    status = Column(String(50), default="active")  # active, cancelled, expired, trial, paused
    auto_renew = Column(Boolean, default=True)
    cancelled_at = Column(DateTime)

    # Generated from plan
    trial_end_date = Column(DateTime)  # When trial ends
    monthly_price_at_signup = Column(Numeric(10, 2))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="subscriptions")
    subscription_plan = relationship("SubscriptionPlan", back_populates="subscriptions")


class SubscriptionUsage(Base):
    """Usage tracking against limits"""
    __tablename__ = "subscription_usage"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    subscription_id = Column(String(36), ForeignKey("subscriptions.id"), nullable=False)
    usage_date = Column(DateTime, nullable=False)
    resources_used = Column(JSON)  # e.g., {"api_calls": 150, "storage_gb": 5}
    resources_limit = Column(JSON)  # e.g., {"api_calls": 1000, "storage_gb": 100}

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    subscription = relationship("Subscription", back_populates="usage_records")


class SubscriptionHistory(Base):
    """Subscription change history"""
    __tablename__ = "subscription_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    subscription_id = Column(String(36), ForeignKey("subscriptions.id"), nullable=False)
    changed_at = Column(DateTime, nullable=False)
    change_type = Column(String(50))  # plan_changed, status_changed, price_changed
    old_value = Column(String)
    new_value = Column(String)
    reason = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="subscription_history")
    subscription = relationship("Subscription", back_populates="history_records")
