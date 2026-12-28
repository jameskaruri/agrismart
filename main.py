"""AgriSmart Farm Management API - Main FastAPI Application"""
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from app.core.database import engine, Base, get_db
from app.core.config import settings

# Import all models to ensure they're registered with SQLAlchemy
from app.modules.organizations.models import Organization
from app.modules.users.models import User
from app.modules.farms.models import Farm, FarmMember
from app.modules.crops.models import CropType, CropVariety, CropCycle, CropStage, CropStageLog, CropActivity, SprayRecord, HarvestRecord, CropLoss
from app.modules.livestock.models import LivestockGroup, Animal, AnimalSpecies, AnimalBreed
from app.modules.livestock.models_production import ProductionType, ProductionRecord, AnimalWeight, FeedType, FeedAllocation, FeedConsumption
from app.modules.inventory.models import Product, Warehouse, StockBatch, StockTransaction, PurchaseOrder, PurchaseOrderItem, Supplier
from app.modules.finance.models import Expense, Income, Budget
from app.modules.plots.models import Plot
from app.modules.subscriptions.models import Subscription, SubscriptionPlan
from app.modules.employees.models import Role, Permission, Employee, Attendance, LeaveRequest, Timesheet
from app.modules.tasks.models import Task
from app.modules.ai.models import AIInteraction
from app.modules.admin.models import AdminUser, AdminSession, SystemSetting, SecurityEvent
# Procurement models imported directly to avoid conflicts
from app.modules.reports.models import ReportTemplate, GeneratedReport, DashboardWidget, KPIMetric, KPIValue, ComplianceReport, ExportJob

# Import all module routers
from app.modules.organizations import router as organizations_router
from app.modules.authentication import router as auth_router
from app.modules.farms import router as farms_router
from app.modules.crops import router as crops_router
from app.modules.livestock import router as livestock_router
from app.modules.inventory import router as inventory_router
from app.modules.finance import router as finance_router
from app.modules.plots import router as plots_router
from app.modules.subscriptions import router as subscriptions_router
from app.modules.employees import router as employees_router
from app.modules.tasks import router as tasks_router
from app.modules.ai import router as ai_router
from app.modules.admin import router as admin_router
from app.modules.users import router as users_router
from app.modules.procurement import router as procurement_router
from app.modules.reports import router as reports_router

# Database error handling
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas for better performance"""
    if settings.DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode = WAL")
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("PRAGMA synchronous = NORMAL")
        cursor.execute("PRAGMA cache_size = -32768")
        cursor.execute("PRAGMA temp_store = MEMORY")
        cursor.execute("PRAGMA mmap_size = 67108864")
        cursor.execute("PRAGMA busy_timeout = 30000")
        cursor.close()

def create_app():
    """Create and configure FastAPI application"""
    app = FastAPI(
        title=settings.APP_NAME,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"],
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=["*"],
    )

    # Global exception handler
    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        return JSONResponse(
            status_code=500,
            content={"detail": "Database error", "error": str(exc)}
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "error": str(exc)}
        )

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT
        }

    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with API info"""
        return {
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "description": settings.APP_DESCRIPTION,
            "docs": "/docs",
            "health": "/health",
            "features": [
                "Multi-tenant farm management",
                "Crop production management",
                "Livestock management",
                "Inventory control",
                "Financial management",
                "Employee management",
                "Task management",
                "AI assistant",
                "Subscription management",
                "Real-time monitoring"
            ]
        }

    # Database startup event - create all tables
    @app.on_event("startup")
    async def startup_event():
        """Initialize database tables on startup"""
        print(f"Initializing database for {settings.APP_NAME}...")
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")

    # Include all module routers
    app.include_router(organizations_router)
    app.include_router(auth_router)
    app.include_router(farms_router)
    app.include_router(crops_router)
    app.include_router(livestock_router)
    app.include_router(inventory_router)
    app.include_router(finance_router)
    app.include_router(plots_router)
    app.include_router(subscriptions_router)
    app.include_router(employees_router)
    app.include_router(tasks_router)
    app.include_router(ai_router)
    app.include_router(admin_router)
    app.include_router(users_router)
    app.include_router(procurement_router)
    app.include_router(reports_router)

    return app

# Create app instance
app = create_app()

if __name__ == "__main__":
    # This block is for development only
    import uvicorn

    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"Database URL: {'sqlite' if settings.DATABASE_URL.startswith('sqlite') else 'PostgreSQL'}")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"Host: {settings.HOST}:{settings.PORT}")
    print(f"API Docs: http://{settings.HOST}:{settings.PORT}/docs")

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        access_log=settings.LOG_LEVEL.lower() == "debug"
    )