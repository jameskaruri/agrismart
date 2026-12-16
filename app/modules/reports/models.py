"""AgriSmart Reports Models"""
import uuid
from uuid import uuid4
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ReportTemplate(Base):
    """Report templates for generating standard reports"""
    __tablename__ = "report_templates"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    report_type = Column(String(100), nullable=False)  # financial, crop, livestock, inventory, employee, compliance
    template_config = Column(JSON)  # Configuration for report generation
    is_system = Column(Boolean, default=False)  # Built-in vs custom
    is_active = Column(Boolean, default=True)
    created_by = Column(String)  # user_id
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="report_templates")
    generated_reports = relationship("GeneratedReport", back_populates="template")


class GeneratedReport(Base):
    """Generated report instances"""
    __tablename__ = "generated_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    template_id = Column(String(36), ForeignKey("report_templates.id"))
    name = Column(String, nullable=False)
    report_type = Column(String, nullable=False)
    status = Column(String(50), default="pending")  # pending, generating, completed, failed
    file_path = Column(String)  # Path to generated file (PDF, Excel, CSV)
    file_format = Column(String)  # pdf, excel, csv, json
    parameters = Column(JSON)  # Parameters used for generation
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    generated_by = Column(String)  # user_id
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime)

    # Relationships
    organization = relationship("Organization", back_populates="generated_reports")
    template = relationship("ReportTemplate", back_populates="generated_reports")


class ReportSchedule(Base):
    """Scheduled report generation"""
    __tablename__ = "report_schedules"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    template_id = Column(String(36), ForeignKey("report_templates.id"), nullable=False)
    name = Column(String, nullable=False)
    frequency = Column(String(100), nullable=False)  # daily, weekly, monthly, quarterly, annually
    day_of_week = Column(Integer)  # 0-6 for weekly
    day_of_month = Column(Integer)  # 1-31 for monthly
    time_of_day = Column(String)  # HH:MM format
    recipients = Column(JSON)  # List of email addresses or user_ids
    parameters = Column(JSON)  # Default parameters
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime)
    next_run = Column(DateTime)
    created_by = Column(String)  # user_id
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="report_schedules")
    template = relationship("ReportTemplate")


class DashboardWidget(Base):
    """Dashboard widgets for real-time KPIs"""
    __tablename__ = "dashboard_widgets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String)  # If null, visible to all
    name = Column(String, nullable=False)
    widget_type = Column(String(100), nullable=False)  # metric, chart, table, gauge, list
    data_source = Column(String(100), nullable=False)  # API endpoint or query
    config = Column(JSON)  # Chart/widget configuration
    position = Column(Integer, default=0)  # Order on dashboard
    width = Column(Integer, default=6)  # Grid width (1-12)
    height = Column(Integer, default=4)  # Grid height
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="dashboard_widgets")


class KPIMetric(Base):
    """Key Performance Indicator metrics"""
    __tablename__ = "kpi_metrics"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    metric_key = Column(String(100), nullable=False)  # Unique key for identification
    category = Column(String(50))  # financial, operational, productivity, sustainability
    description = Column(Text)
    calculation_formula = Column(Text)  # SQL or expression for calculation
    unit = Column(String)  # kg, heads, KES, %, etc.
    target_value = Column(Numeric(12, 2))
    warning_threshold = Column(Numeric(12, 2))
    critical_threshold = Column(Numeric(12, 2))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="kpi_metrics")
    values = relationship("KPIValue", back_populates="metric")


class KPIValue(Base):
    """KPI calculated values over time"""
    __tablename__ = "kpi_values"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    metric_id = Column(String(36), ForeignKey("kpi_metrics.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    farm_id = Column(String(36), ForeignKey("farms.id"))
    period = Column(String(100), nullable=False)  # e.g., "2024-01", "2024-Q1", "2024"
    value = Column(Numeric(12, 2), nullable=False)
    target_value = Column(Numeric(12, 2))
    variance = Column(Numeric(12, 2))  # value - target
    variance_percent = Column(Numeric(8, 2))
    status = Column(String(20))  # on_track, warning, critical
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    metric = relationship("KPIMetric", back_populates="values")
    organization = relationship("Organization", back_populates="kpi_values")
    farm = relationship("Farm")


class ComplianceReport(Base):
    """Regulatory compliance reports"""
    __tablename__ = "compliance_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    farm_id = Column(String(36), ForeignKey("farms.id"))
    report_type = Column(String(100), nullable=False)  # environmental, food_safety, labor, organic_cert
    regulation = Column(String)  # e.g., "NEMA", "KEBS", "CODEX"
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    status = Column(String(50), default="draft")  # draft, submitted, approved, rejected
    findings = Column(JSON)
    corrective_actions = Column(JSON)
    submitted_at = Column(DateTime)
    approved_at = Column(DateTime)
    approved_by = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="compliance_reports")
    farm = relationship("Farm")


class ExportJob(Base):
    """Data export jobs for large dataset exports"""
    __tablename__ = "export_jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    requested_by = Column(String)  # user_id
    export_type = Column(String(100), nullable=False)  # full_backup, crop_data, livestock_data, financial_data
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    file_path = Column(String)
    file_format = Column(String)  # csv, excel, json, pdf
    filters = Column(JSON)  # Export filters
    record_count = Column(Integer, default=0)
    file_size = Column(Integer)  # bytes
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    # Relationships
    organization = relationship("Organization", back_populates="export_jobs")