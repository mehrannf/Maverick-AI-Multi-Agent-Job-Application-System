"""
JWT Authentication utilities.
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import warnings
import sys
import io
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from models import User
import os

# Secret key for JWT (in production, use environment variable)
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production-min-32-chars")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# Password hashing
# Use pbkdf2_sha256 instead of bcrypt to avoid compilation issues
# pbkdf2_sha256 is secure and doesn't require C extensions
pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto",
    pbkdf2_sha256__default_rounds=29000
)

# Try to create a bcrypt context for legacy password verification
# If bcrypt is not available, this will fail gracefully
# Suppress passlib's bcrypt version warning (harmless - bcrypt still works)
HAS_BCRYPT = False
bcrypt_context = None

# Suppress stderr during bcrypt context creation to hide passlib's version warning
_old_stderr = sys.stderr
try:
    sys.stderr = io.StringIO()
    try:
        bcrypt_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto"
        )
        # Test if bcrypt works
        _ = bcrypt_context.hash("test")
        HAS_BCRYPT = True
    except Exception:
        HAS_BCRYPT = False
        bcrypt_context = None
finally:
    sys.stderr = _old_stderr

# HTTP Bearer token scheme
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash. Supports both pbkdf2_sha256 and bcrypt (if available)."""
    try:
        if isinstance(plain_password, bytes):
            plain_password = plain_password.decode('utf-8')
        
        # Check if this is a bcrypt hash (starts with $2)
        if hashed_password.startswith('$2'):
            # Try to verify with bcrypt if available
            if HAS_BCRYPT and bcrypt_context:
                try:
                    return bcrypt_context.verify(plain_password, hashed_password)
                except Exception:
                    pass
            # If bcrypt is not available, we can't verify old bcrypt hashes
            print("Warning: Cannot verify bcrypt hash - bcrypt not available. User needs to reset password.")
            return False
        
        # Try pbkdf2_sha256 verification
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        # Log error but don't expose details
        print(f"Password verification error: {type(e).__name__}: {str(e)}")
        return False


def get_password_hash(password: str) -> str:
    """Hash a password."""
    if isinstance(password, bytes):
        password = password.decode('utf-8')
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get the current authenticated user from JWT token."""
    token = credentials.credentials
    payload = verify_token(token)
    user_id_str = payload.get("sub")
    
    if user_id_str is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Convert string to int (JWT 'sub' must be string)
    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> int:
    """Get the current user ID from JWT token (for backward compatibility)."""
    user = get_current_user(credentials, db)
    return user.id


# Optional dependency for endpoints that can work with or without auth
def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get the current user if authenticated, otherwise return None."""
    if not credentials:
        return None
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None

