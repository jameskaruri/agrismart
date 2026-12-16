"""AgriSmart Inventory and Procurement Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Product(Base):
    """Product catalog"""
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    category = Column(String(50))  # Seeds, fertilizers, pesticides, animal feeds, etc.
    unit_of_measure = Column(String)  # e.g., "bags", "kg", "litres"
    description = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="products")
    stock_batches = relationship("StockBatch", back_populates="product")
    crop_activities = relationship("CropActivity", back_populates="product")
    spray_records = relationship("SprayRecord", back_populates="product")
    treatment_records = relationship("TreatmentRecord", back_populates="medicine")
    vaccination_records = relationship("VaccinationRecord", back_populates="vaccine")
    purchase_order_items = relationship("PurchaseOrderItem", back_populates="product")


class Warehouse(Base):
    """Storage locations"""
    __tablename__ = "warehouses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    location = Column(Text)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="warehouses")
    organization = relationship("Organization", back_populates="warehouses")
    stock_transactions = relationship("StockTransaction", back_populates="warehouse")


class StockBatch(Base):
    """Batch records"""
    __tablename__ = "stock_batches"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    batch_number = Column(String, nullable=False)
    expiry_date = Column(DateTime)
    quantity_received = Column(Numeric(10, 2))
    quantity_remaining = Column(Numeric(10, 2))
    warehouse_id = Column(String(36), ForeignKey("warehouses.id"))
    received_date = Column(DateTime(timezone=True), server_default=func.now())

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    product = relationship("Product", back_populates="stock_batches")
    warehouse = relationship("Warehouse", back_populates="stock_batches")
    stock_transactions = relationship("StockTransaction", back_populates="stock_batch")


class StockTransaction(Base):
    """Stock movements"""
    __tablename__ = "stock_transactions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    warehouse_id = Column(String(36), ForeignKey("warehouses.id"))
    stock_batch_id = Column(String(36), ForeignKey("stock_batches.id"))
    quantity = Column(Numeric(10, 2), nullable=False)
    type = Column(String(100), nullable=False)  # "purchase", "issue", "transfer", "adjustment"
    reference_type = Column(String(50))  # e.g., "purchase_order", "issue_to_farm"
    reference_id = Column(String)  # ID of referencing record
    from_warehouse_id = Column(String(36), ForeignKey("warehouses.id"))
    to_warehouse_id = Column(String(36), ForeignKey("warehouses.id"))
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
    recorded_by = Column(String)

    __table_args__ = (
        Index("ix_stock_transactions_product_id", "product_id"),
        Index("ix_stock_transactions_warehouse_id", "warehouse_id"),
    )

    # Relationships
    product = relationship("Product", back_populates="stock_transactions")
    warehouse = relationship("Warehouse", back_populates="stock_transactions")
    stock_batch = relationship("StockBatch", back_populates="stock_transactions")


class PurchaseOrder(Base):
    """Purchase orders"""
    __tablename__ = "purchase_orders"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    supplier_id = Column(String(36), ForeignKey("suppliers.id"), nullable=False)
    order_date = Column(DateTime, nullable=False)
    expected_delivery = Column(DateTime)
    status = Column(String(50), default="pending")  # pending, approved, delivered, cancelled
    total_amount = Column(Numeric(12, 2))
    notes = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="purchase_orders")
    supplier = relationship("Supplier", back_populates="purchase_orders")
    items = relationship("PurchaseOrderItem", back_populates="purchase_order")


class PurchaseOrderItem(Base):
    """Purchase order details"""
    __tablename__ = "purchase_order_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    purchase_order_id = Column(String(36), ForeignKey("purchase_orders.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    quantity = Column(Numeric(10, 2), nullable=False)
    unit_cost = Column(Numeric(10, 2), nullable=False)
    total_cost = Column(Numeric(12, 2))
    received_quantity = Column(Numeric(10, 2), default=0)
    status = Column(String(50), default="pending")  # pending, received, partial

    __table_args__ = (
        Index("ix_purchase_order_items_order_id", "purchase_order_id"),
    )

    # Relationships
    purchase_order = relationship("PurchaseOrder", back_populates="items")
    product = relationship("Product", back_populates="purchase_order_items")


class Supplier(Base):
    """Supplier records"""
    __tablename__ = "suppliers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    contact_person = Column(String)
    phone = Column(String)
    email = Column(String)
    address = Column(Text)
    tax_id = Column(String)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="suppliers")
    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")