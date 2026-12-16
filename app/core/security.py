"""AgriSmart Security Module"""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# Password hashing with Argon2id as recommended in the specification
pwd_context = CryptContext(
    schemes=["argon2"],
    default="argon2",
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password using Argon2id"""
    return pwd_context.hash(password)

def create_access_token(
    subject: str,
    expires_delta: timedelta = None,
) -> str:
    """Create a JWT access token"""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {"exp": expire, "sub": subject, "type": "access"}
    encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded

def create_refresh_token(subject: str) -> str:
    """Create a JWT refresh token"""
    to_encode = {"exp": datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                 "sub": subject, "type": "refresh"}
    encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded

def decode_token(token: str) -> dict:
    """Decode and validate a JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return {}


# Organization context for multi-tenant support
import contextvars

_organization_context: contextvars.ContextVar[str | None] = contextvars.ContextVar("organization_context", default=None)


def get_organization_id() -> str | None:
    """Get current organization ID from context"""
    return _organization_context.get()


def set_organization_context(organization_id: str | None) -> None:
    """Set organization ID in context for multi-tenant isolation"""
    _organization_context.set(organization_id)