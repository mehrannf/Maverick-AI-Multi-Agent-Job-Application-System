"""
Authentication utilities.
Supports both JWT tokens and legacy X-User-ID header for backward compatibility.
"""
from fastapi import Header, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db
from models import User
from jwt_auth import verify_token, get_current_user as jwt_get_current_user

security = HTTPBearer(auto_error=False)


def get_user_from_token_or_header(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    db: Session = Depends(get_db)
) -> User:
    """
    Get user from JWT token (preferred) or X-User-ID header (legacy).
    """
    # Try JWT token first
    if credentials:
        try:
            return jwt_get_current_user(credentials, db)
        except HTTPException:
            pass  # Fall through to header check
    
    # Fallback to X-User-ID header (for backward compatibility)
    if x_user_id:
        try:
            user_id = int(x_user_id)
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                return user
        except (ValueError, TypeError):
            pass
    
    # Default user for development/demo mode (remove in production)
    # Try to get or create a demo user
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        # Create a demo user if it doesn't exist
        user = User(
            id=1,
            email="demo@maverick.ai",
            name="Demo User",
            password_hash="demo",  # Not used for demo mode
            is_verified=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    return user


def get_user_id_int(
    user: User = Depends(get_user_from_token_or_header)
) -> int:
    """
    Extract user_id as integer (backward compatible).
    """
    return user.id


def get_user_id(x_user_id: Optional[str] = Header(None, alias="X-User-ID")) -> str:
    """
    Legacy function for backward compatibility.
    """
    return x_user_id or "1"

