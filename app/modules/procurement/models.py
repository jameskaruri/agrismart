"""AgriSmart Procurement Models"""
import uuid
from uuid import uuid4
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ProcurementPlan(Base):
    """Procurement plans and strategies"""
    __tablename__ = "procurement_plans"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    period = Column(String)  # e.g., "2024-Q1", "2024-Annual"
    status = Column(String(50), default="draft")  # draft, approved, executed, cancelled
    total_budget = Column(Numeric(12, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="procurement_plans")
    plan_items = relationship("ProcurementPlanItem", back_populates="plan")


class ProcurementPlanItem(Base):
    """Individual items in a procurement plan"""
    __tablename__ = "procurement_plan_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    plan_id = Column(String(36), ForeignKey("procurement_plans.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    quantity_needed = Column(Numeric(10, 2), nullable=False)
    unit_cost = Column(Numeric(10, 2))
    estimated_total = Column(Numeric(12, 2))
    priority = Column(String(50), default="medium")  # low, medium, high
    status = Column(String(50), default="pending")  # pending, approved, purchased
    notes = Column(Text)

    # Relationships
    plan = relationship("ProcurementPlan", back_populates="plan_items")
    product = relationship("Product", back_populates="plan_items")


class PurchaseRequisition(Base):
    """Purchase requisitions (internal requests)"""
    __tablename__ = "purchase_requisitions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    requested_by = Column(String(100), nullable=False)  # user_id
    purpose = Column(String)  # e.g., "land preparation", "seed purchase"
    status = Column(String(50), default="pending")  # pending, approved, rejected
    approval_date = Column(DateTime)
    approved_by = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    requester = relationship("User", foreign_keys=[requested_by])


class PurchaseOrder(Base):
    """Purchase orders - extending the existing inventory model"""
    __tablename__ = "purchase_orders_procurement"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    supplier_id = Column(String(36), ForeignKey("suppliers.id"), nullable=False)
    requisition_id = Column(String(36), ForeignKey("purchase_requisitions.id"))
    order_date = Column(DateTime, nullable=False)
    expected_delivery = Column(DateTime)
    status = Column(String(50), default="pending")  # pending, approved, delivered, cancelled
    total_amount = Column(Numeric(12, 2))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="purchase_orders_procurement")
    supplier = relationship("Supplier", back_populates="purchase_orders_procurement")
    items = relationship("PurchaseOrderItemProcurement", back_populates="purchase_order")


class PurchaseOrderItemProcurement(Base):
    """Purchase order line items - procurement specific"""
    __tablename__ = "purchase_order_items_procurement"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    purchase_order_id = Column(String(36), ForeignKey("purchase_orders_procurement.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    quantity_ordered = Column(Numeric(10, 2), nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(12, 2))
    quantity_received = Column(Numeric(10, 2), default=0)
    status = Column(String(50), default="pending")  # pending, received, partial

    # Relationships
    purchase_order = relationship("PurchaseOrder", back_populates="items_procurement")
    product = relationship("Product", back_populates="order_items")


class SupplierPerformance(Base):
    """Supplier performance tracking"""
    __tablename__ = "supplier_performance"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    supplier_id = Column(String(36), ForeignKey("suppliers.id"), nullable=False)
    period = Column(String)  # e.g., "2024-Q1"
    on_time_delivery_rate = Column(Numeric(5, 2))  # percentage
    quality_rating = Column(Numeric(5, 2))  # 1-5 scale
    total_orders = Column(Integer, default=0)
    total_spent = Column(Numeric(12, 2))
    avg_lead_time = Column(Integer)  # days
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    supplier = relationship("Supplier", back_populates="performance_records")


# Update Supplier to include performance relationship
# Note: The existing Supplier model in inventory/models.py already exists,
# so we extend it with additional procurement-specific models