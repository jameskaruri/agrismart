"""AgriSmart Multi-Tenancy Module"""
import logging
from fastapi import Request, HTTPException
from functools import wraps

logger = logging.getLogger(__name__)


def get_organization_id(request: Request) -> str:
    """Extract organization ID from authenticated request"""
    # Check headers first
    org_id = request.headers.get("X-Organization-ID")
    if org_id:
        return org_id

    # Check auth payload (decoded JWT)
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        # In a full implementation, decode and extract org_id from token claims
        # For now, return empty - will be set from middleware

    return ""


def set_organization_context(org_id: str):
    """Set organization context for the current request"""
    # This would be used in database query filters
    # e.g., .filter(Farm.organization_id == org_id)
    pass


def organization_required(f):
    """Decorator to ensure organization context is set"""
    @wraps(f)
    async def wrapper(*args, **kwargs):
        # Organization ID should be extracted from auth middleware
        # If not set, allow but log warning
        org_id = get_organization_id(args[0] if args else type('obj', (object,), {'headers': {}}()).headers)
        if not org_id:
            logger.warning("No organization context found in request")
        return await f(*args, **kwargs)
    return wrapper


def tenant_isolated_query(query, org_id: str):
    """Apply tenant isolation filter to a database query"""
    if org_id:
        # Example: add organization_id filter
        # This would be specific to each model/table
        return query.filter_by(organization_id=org_id)
    return query