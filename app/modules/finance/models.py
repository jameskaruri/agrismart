"""AgriSmart Finance Models"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Account(Base):
    """Chart of accounts"""
    __tablename__ = "accounts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    code = Column(String(100), nullable=False)  # Account code
    name = Column(String(100), nullable=False)  # Account name
    type = Column(String(50))  # asset, liability, equity, revenue, expense
    parent_id = Column(String(36), ForeignKey("accounts.id"))  # For hierarchical accounts
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="accounts")
    parent = relationship("Account", remote_side=[id], backref="children")
    transaction_lines = relationship("TransactionLine", back_populates="account")
    budget_items = relationship("BudgetItem", back_populates="account")


class FinancialTransaction(Base):
    """Financial transaction headers (double-entry)"""
    __tablename__ = "financial_transactions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    reference = Column(String(100), nullable=False)  # e.g., "INV-001", "EXP-001"
    description = Column(Text)
    total_amount = Column(Numeric(12, 2))
    status = Column(String(50), default="posted")  # draft, posted, voided
    reference_type = Column(String(50))  # expense, income, invoice, payment

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="financial_transactions")
    lines = relationship("TransactionLine", back_populates="transaction")


class TransactionLine(Base):
    """Debit/credit entries"""
    __tablename__ = "transaction_lines"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    transaction_id = Column(String(36), ForeignKey("financial_transactions.id"), nullable=False)
    account_id = Column(String(36), ForeignKey("accounts.id"), nullable=False)
    debit = Column(Numeric(12, 2), default=0)
    credit = Column(Numeric(12, 2), default=0)
    description = Column(Text)

    __table_args__ = (
        Index("ix_transaction_lines_transaction_id", "transaction_id"),
        Index("ix_transaction_lines_account_id", "account_id"),
    )

    # Relationships
    transaction = relationship("FinancialTransaction", back_populates="lines")
    account = relationship("Account", back_populates="transaction_lines")


class Expense(Base):
    """Expense details"""
    __tablename__ = "expenses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"))
    category = Column(String(50))  # Seeds, fertilizer, pesticides, labor, fuel, etc.
    amount = Column(Numeric(12, 2), nullable=False)
    date = Column(DateTime, nullable=False)
    description = Column(Text)
    reference = Column(String)  # Invoice number, receipt number
    payment_method = Column(String)  # cash, mpesa, bank, etc.
    status = Column(String(50), default="recorded"")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="expenses")


class Income(Base):
    """Income details"""
    __tablename__ = "income"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"))
    source = Column(String)  # Crop sales, milk sales, egg sales, livestock sales, etc.
    amount = Column(Numeric(12, 2), nullable=False)
    date = Column(DateTime, nullable=False)
    description = Column(Text)
    reference = Column(String)
    payment_method = Column(String)
    status = Column(String(50), default="recorded"")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="income")


class Invoice(Base):
    """Customer invoices"""
    __tablename__ = "invoices"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    customer_id = Column(String(36), ForeignKey("customers.id"))
    invoice_number = Column(String, nullable=False)
    invoice_date = Column(DateTime, nullable=False)
    due_date = Column(DateTime)
    total_amount = Column(Numeric(12, 2))
    status = Column(String(50), default="draft")  # draft, sent, paid, overdue, cancelled

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="invoices")
    customer = relationship("Customer", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice")
    payments = relationship("Payment", back_populates="invoice")


class InvoiceItem(Base):
    """Invoice line items"""
    __tablename__ = "invoice_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    invoice_id = Column(String(36), ForeignKey("invoices.id"), nullable=False)
    description = Column(String, nullable=False)
    quantity = Column(Numeric(10, 2))
    unit_price = Column(Numeric(10, 2))
    total_price = Column(Numeric(12, 2))

    # Relationships
    invoice = relationship("Invoice", back_populates="items")


class Payment(Base):
    """Payment records"""
    __tablename__ = "payments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    invoice_id = Column(String(36), ForeignKey("invoices.id"))
    amount = Column(Numeric(12, 2), nullable=False)
    method = Column(String)  # cash, mpesa, bank_transfer, card
    reference = Column(String)  # Transaction reference
    payment_date = Column(DateTime, nullable=False)
    status = Column(String(50), default="completed"")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    invoice = relationship("Invoice", back_populates="payments")


class Budget(Base):
    """Farm budgets"""
    __tablename__ = "budgets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    farm_id = Column(String(36), ForeignKey("farms.id"))
    period = Column(String)  # e.g., "2024-Q1", "2024-Annual"
    amount = Column(Numeric(12, 2))
    status = Column(String(50), default="draft"")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    farm = relationship("Farm", back_populates="budgets")
    items = relationship("BudgetItem", back_populates="budget")


class BudgetItem(Base):
    """Budget categories"""
    __tablename__ = "budget_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    budget_id = Column(String(36), ForeignKey("budgets.id"), nullable=False)
    account_id = Column(String(36), ForeignKey("accounts.id"), nullable=False)
    amount = Column(Numeric(12, 2))

    # Relationships
    budget = relationship("Budget", back_populates="items")
    account = relationship("Account", back_populates="budget_items")


class Customer(Base):
    """Sales customers"""
    __tablename__ = "customers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    contact_person = Column(String)
    phone = Column(String)
    email = Column(String)
    address = Column(Text)
    tax_id = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="customers")
    invoices = relationship("Invoice", back_populates="customer")