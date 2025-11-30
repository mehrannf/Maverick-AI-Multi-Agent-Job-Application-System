"""
OAuth authentication routes for Google, Apple, and LinkedIn.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import timedelta
from database import get_db
from models import User
from jwt_auth import (
    create_access_token,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from typing import Optional

router = APIRouter(prefix="/api/auth/oauth", tags=["OAuth"])

security = HTTPBearer()


class OAuthTokenRequest(BaseModel):
    """OAuth token from provider."""
    provider: str  # 'google', 'apple', 'linkedin'
    access_token: str
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    provider_user_id: Optional[str] = None


class OAuthCallbackRequest(BaseModel):
    """OAuth callback data."""
    provider: str
    code: str
    state: Optional[str] = None


@router.post("/callback")
async def oauth_callback(
    callback_data: OAuthCallbackRequest,
    db: Session = Depends(get_db)
):
    """
    Handle OAuth callback from provider.
    
    For LinkedIn, redirects to LinkedIn-specific callback handler.
    For other providers, uses simplified token exchange.
    """
    if callback_data.provider == "linkedin":
        # LinkedIn OAuth is handled by linkedin_routes
        # Redirect to LinkedIn callback endpoint
        from linkedin_routes import linkedin_oauth_callback
        from fastapi import Request
        # Note: This would need proper request forwarding in production
        raise HTTPException(
            status_code=status.HTTP_307_TEMPORARY_REDIRECT,
            detail="Use /api/linkedin/oauth/callback for LinkedIn OAuth"
        )
    else:
        # For other providers, return instructions
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=f"OAuth {callback_data.provider} callback not fully implemented. Use token endpoint for testing."
        )


@router.post("/token")
async def oauth_token(
    token_data: OAuthTokenRequest,
    db: Session = Depends(get_db)
):
    """
    OAuth token-based authentication.
    Accepts OAuth access token from provider and creates/updates user.
    
    Note: In production, you should verify the token with the OAuth provider.
    This is a simplified version for development.
    """
    if token_data.provider not in ['google', 'apple', 'linkedin']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid provider. Supported: google, apple, linkedin"
        )
    
    if not token_data.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is required for OAuth authentication"
        )
    
    # Find or create user
    user = db.query(User).filter(User.email == token_data.email).first()
    
    if user:
        # Update existing user
        if token_data.name:
            user.name = token_data.name
        # Mark as verified if OAuth (OAuth emails are pre-verified)
        user.is_verified = True
        db.commit()
        db.refresh(user)
    else:
        # Create new user
        user = User(
            email=token_data.email,
            name=token_data.name or token_data.email.split('@')[0],
            password_hash=None,  # OAuth users don't have passwords
            is_verified=True  # OAuth emails are pre-verified
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "is_verified": bool(user.is_verified)
        }
    }


@router.get("/providers")
async def get_oauth_providers():
    """Get list of available OAuth providers."""
    return {
        "providers": [
            {
                "name": "google",
                "display_name": "Google",
                "enabled": True,
                "auth_url": "/api/auth/oauth/google"
            },
            {
                "name": "apple",
                "display_name": "Apple",
                "enabled": True,
                "auth_url": "/api/auth/oauth/apple"
            },
            {
                "name": "linkedin",
                "display_name": "LinkedIn",
                "enabled": True,
                "auth_url": "/api/auth/oauth/linkedin"
            }
        ]
    }

