"""AgriSmart Farm Management API - Main Entry Point"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.modules.organizations import router as organizations_router
from app.modules.users import router as users_router
from app.modules.authentication import router as auth_router
from app.modules.farms import router as farms_router
from app.modules.crops import router as crops_router
from app.modules.livestock import router as livestock_router
from app.modules.inventory import router as inventory_router
from app.modules.finance import router as finance_router
from app.modules.plots import router as plots_router
from app.modules.subscriptions import router as subscriptions_router
from app.modules.employees import router as employees_router
from app.modules.ai import router as ai_router
from app.modules.tasks import router as tasks_router
from app.modules.admin import router as admin_router
from app.modules.procurement import router as procurement_router
from app.modules.reports import router as reports_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    init_db()
    yield
    # Shutdown (if needed)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AgriSmart Farm Management API - Multi-tenant farm management system",
    lifespan=lifespan,
)

# Security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if settings.DEBUG else ["localhost", "127.0.0.1"]
)

# CORS middleware
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.BACKEND_CORS_ORIGINS.split(",")],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Gzip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Include routers
app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(users_router)
app.include_router(farms_router)
app.include_router(crops_router)
app.include_router(livestock_router)
app.include_router(inventory_router)
app.include_router(finance_router)
app.include_router(plots_router)
app.include_router(subscriptions_router)
app.include_router(employees_router)
app.include_router(ai_router)
app.include_router(tasks_router)
app.include_router(admin_router)
app.include_router(procurement_router)
app.include_router(reports_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}