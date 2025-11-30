"""
LinkedIn integration routes.

This module provides endpoints for:
- LinkedIn OAuth authentication
- LinkedIn profile extraction
- HR profile lookup
- Job posting URL parsing
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from database import get_db
from models import User, UserProfile
from auth import get_user_id_int
from utils.linkedin_integration import LinkedInIntegration, create_linkedin_integration
from utils.profile_parser import profile_parser
from utils.email_composer import email_composer
import httpx
import json
from config import settings

router = APIRouter(prefix="/api/linkedin", tags=["LinkedIn"])


class LinkedInOAuthRequest(BaseModel):
    """Request model for LinkedIn OAuth."""
    code: str  # OAuth authorization code
    state: Optional[str] = None


class LinkedInProfileRequest(BaseModel):
    """Request model for LinkedIn profile extraction."""
    profile_url: Optional[str] = None
    profile_text: Optional[str] = None  # For manual paste
    access_token: Optional[str] = None  # Optional: if user has LinkedIn API access


class HRProfileLookupRequest(BaseModel):
    """Request model for HR profile lookup."""
    company_name: str
    job_title: Optional[str] = None
    location: Optional[str] = None
    access_token: Optional[str] = None


class JobURLParseRequest(BaseModel):
    """Request model for job URL parsing."""
    job_url: str


@router.get("/oauth/authorize")
async def linkedin_oauth_authorize():
    """
    Get LinkedIn OAuth authorization URL.
    
    Returns the URL where users should be redirected to authorize the application.
    """
    if not settings.LINKEDIN_CLIENT_ID:
        raise HTTPException(
            status_code=503,
            detail="LinkedIn OAuth not configured. Please set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET in environment variables."
        )
    
    # LinkedIn OAuth 2.0 authorization URL
    auth_url = (
        "https://www.linkedin.com/oauth/v2/authorization?"
        f"response_type=code&"
        f"client_id={settings.LINKEDIN_CLIENT_ID}&"
        f"redirect_uri={settings.LINKEDIN_REDIRECT_URI}&"
        f"scope=r_liteprofile%20r_emailaddress%20w_member_social"
    )
    
    return {
        "auth_url": auth_url,
        "client_id": settings.LINKEDIN_CLIENT_ID,
        "redirect_uri": settings.LINKEDIN_REDIRECT_URI
    }


@router.post("/oauth/callback")
async def linkedin_oauth_callback(
    request: LinkedInOAuthRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Handle LinkedIn OAuth callback.
    
    Exchanges authorization code for access token and retrieves user profile.
    """
    if not settings.LINKEDIN_CLIENT_ID or not settings.LINKEDIN_CLIENT_SECRET:
        raise HTTPException(
            status_code=503,
            detail="LinkedIn OAuth not configured"
        )
    
    try:
        # Exchange code for access token
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data={
                    "grant_type": "authorization_code",
                    "code": request.code,
                    "redirect_uri": settings.LINKEDIN_REDIRECT_URI,
                    "client_id": settings.LINKEDIN_CLIENT_ID,
                    "client_secret": settings.LINKEDIN_CLIENT_SECRET
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            if token_response.status_code != 200:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to exchange code for token: {token_response.text}"
                )
            
            token_data = token_response.json()
            access_token = token_data.get("access_token")
            
            if not access_token:
                raise HTTPException(
                    status_code=400,
                    detail="No access token received from LinkedIn"
                )
            
            # Get user profile from LinkedIn
            profile_response = await client.get(
                "https://api.linkedin.com/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if profile_response.status_code != 200:
                # Fallback: try v2 API
                profile_response = await client.get(
                    "https://api.linkedin.com/v2/me",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
            
            if profile_response.status_code == 200:
                linkedin_profile = profile_response.json()
                
                # Get or create user profile
                profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
                if not profile:
                    user = db.query(User).filter(User.id == user_id).first()
                    if not user:
                        raise HTTPException(status_code=404, detail="User not found")
                    profile = UserProfile(user_id=user_id)
                    db.add(profile)
                
                # Update profile with LinkedIn data
                email = linkedin_profile.get("email", linkedin_profile.get("emailAddress", ""))
                name = linkedin_profile.get("name", linkedin_profile.get("localizedFirstName", ""))
                
                profile.linkedin_url = f"https://www.linkedin.com/in/{linkedin_profile.get('sub', '')}"
                profile.linkedin_data = linkedin_profile
                profile.full_name = name or profile.full_name
                
                db.commit()
                db.refresh(profile)
                
                return {
                    "access_token": access_token,
                    "linkedin_profile": linkedin_profile,
                    "profile_updated": True,
                    "message": "LinkedIn profile connected successfully"
                }
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to get LinkedIn profile: {profile_response.text}"
                )
                
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error connecting to LinkedIn API: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing LinkedIn OAuth: {str(e)}"
        )


@router.post("/profile/extract")
async def extract_linkedin_profile(
    request: LinkedInProfileRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Extract LinkedIn profile data.
    
    Supports:
    - Profile URL (if access_token provided)
    - Profile text (manual paste, uses Profile Manager Agent)
    """
    try:
        # If profile URL and access token provided, use API
        if request.profile_url and request.access_token:
            linkedin = create_linkedin_integration(access_token=request.access_token)
            profile_data = await linkedin.get_profile_data(profile_url=request.profile_url)
            
            # Parse using Profile Manager Agent
            if isinstance(profile_data, dict):
                profile_text = json.dumps(profile_data, indent=2)
            else:
                profile_text = str(profile_data)
            
            parsed_data = await profile_parser.parse_linkedin_profile(profile_text)
            
        # If profile text provided, parse directly
        elif request.profile_text:
            parsed_data = await profile_parser.parse_linkedin_profile(request.profile_text)
        
        # If only URL provided, extract basic info
        elif request.profile_url:
            linkedin = create_linkedin_integration()
            parsed = linkedin.parse_linkedin_url(request.profile_url)
            parsed_data = {
                "linkedin_url": request.profile_url,
                "username": parsed.get("username"),
                "type": parsed.get("type")
            }
        else:
            raise HTTPException(
                status_code=400,
                detail="Either profile_url with access_token, profile_text, or profile_url required"
            )
        
        # Update user profile if requested
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if profile:
            if "full_name" in parsed_data:
                profile.full_name = parsed_data.get("full_name")
            if "linkedin_url" in parsed_data:
                profile.linkedin_url = parsed_data.get("linkedin_url")
            if "skills" in parsed_data:
                profile.skills = parsed_data.get("skills", [])
            if "experience_summary" in parsed_data:
                profile.experience_summary = parsed_data.get("experience_summary", [])
            if "education_summary" in parsed_data:
                profile.education_summary = parsed_data.get("education_summary", [])
            if "professional_summary" in parsed_data:
                profile.professional_summary = parsed_data.get("professional_summary")
            
            profile.linkedin_data = parsed_data
            db.commit()
            db.refresh(profile)
        
        return {
            "parsed_data": parsed_data,
            "profile_updated": profile is not None,
            "message": "LinkedIn profile extracted successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error extracting LinkedIn profile: {str(e)}"
        )


@router.post("/hr/lookup")
async def lookup_hr_profile(
    request: HRProfileLookupRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Lookup HR/recruiter profiles for a company.
    
    Returns list of potential HR contacts.
    """
    try:
        if request.access_token:
            linkedin = create_linkedin_integration(access_token=request.access_token)
            hr_profiles = await linkedin.lookup_hr_profile(
                company_name=request.company_name,
                job_title=request.job_title,
                location=request.location
            )
        else:
            # Return empty list if no access token
            # In production, would use stored user's LinkedIn token
            hr_profiles = []
        
        return {
            "company_name": request.company_name,
            "hr_profiles": hr_profiles,
            "count": len(hr_profiles),
            "message": f"Found {len(hr_profiles)} HR profiles"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error looking up HR profiles: {str(e)}"
        )


@router.post("/jobs/parse-url")
async def parse_job_url(
    request: JobURLParseRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Parse LinkedIn job posting URL.
    
    Extracts job ID and basic information from URL.
    """
    try:
        linkedin = create_linkedin_integration()
        job_data = linkedin.extract_job_from_url(request.job_url)
        
        return {
            "job_url": request.job_url,
            "job_data": job_data,
            "message": "Job URL parsed successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error parsing job URL: {str(e)}"
        )


@router.post("/jobs/extract-from-url")
async def extract_job_from_url(
    job_url: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Extract job description from LinkedIn job URL.
    
    Parses URL and optionally fetches job description if access token available.
    """
    try:
        linkedin = create_linkedin_integration()
        
        # Parse URL
        parsed = linkedin.parse_linkedin_url(job_url)
        
        if parsed["type"] != "job":
            raise HTTPException(
                status_code=400,
                detail="URL is not a LinkedIn job posting URL"
            )
        
        job_id = parsed.get("identifier")
        
        # For now, return parsed data
        # In production with LinkedIn API access, would fetch full job description
        return {
            "job_url": job_url,
            "job_id": job_id,
            "parsed_data": parsed,
            "message": "Job URL parsed. Use job_id to fetch full description with LinkedIn API access."
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error extracting job from URL: {str(e)}"
        )

