"""AgriSmart Farm Management API - Main Entry Point"""
import importlib
import importlib.util
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.core.database import init_db

MODULES = [
    "authentication", "organizations", "users", "farms", "crops",
    "livestock", "inventory", "finance", "plots", "subscriptions",
    "employees", "ai", "tasks", "admin", "procurement", "reports",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.BACKEND_CORS_ORIGINS.split(",")],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Load each module's models, and its router if it has one
for name in MODULES:
    package = f"app.modules.{name}"
    module = importlib.import_module(package)
    if importlib.util.find_spec(f"{package}.models"):
        importlib.import_module(f"{package}.models")
    # Also import models_production submodules for modules that have them
    if name == "livestock" and importlib.util.find_spec(f"{package}.models_production"):
        importlib.import_module(f"{package}.models_production")
    if hasattr(module, "router"):
        app.include_router(module.router)
    else:
        print(f"Skipped {name}: no router yet")


@app.get("/")
async def root():
    return {"name": settings.APP_NAME, "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}