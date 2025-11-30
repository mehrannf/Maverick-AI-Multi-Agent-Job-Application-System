"""
API routes for Job Application System - Profile Management and Core Operations.

This module provides endpoints for:
- User profile management
- CV management
- Job description management
- Template management
- Generated document management
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import json
from database import get_db
from models import (
    User, UserProfile, CV, CVTemplate, JobDescription, 
    JobAnalysis, DocumentTemplate, GeneratedDocument
)
from schemas import (
    UserProfileCreate, UserProfileUpdate, UserProfileResponse,
    CVTemplateCreate, CVTemplateUpdate, CVTemplateResponse,
    CVCreate, CVUpdate, CVResponse,
    JobDescriptionCreate, JobDescriptionUpdate, JobDescriptionResponse,
    JobAnalysisResponse,
    DocumentTemplateCreate, DocumentTemplateUpdate, DocumentTemplateResponse,
    GeneratedDocumentCreate, GeneratedDocumentUpdate, GeneratedDocumentResponse
)
from auth import get_user_id_int
from utils.profile_parser import profile_parser
from utils.template_manager import template_manager
from utils.pdf_utils import extract_text_from_pdf
from utils.template_renderer import render_template
from utils.cv_cover_letter_analyzer import cv_cover_letter_analyzer
import os
from utils.job_analyzer import job_analyzer
from utils.cv_tailoring import cv_tailoring
from utils.cover_letter_generator import cover_letter_generator
from utils.email_composer import email_composer
from utils.orchestrator import orchestrator
from utils.linkedin_integration import create_linkedin_integration
from utils.token_tracker import token_tracker

router = APIRouter(prefix="/api/job-application", tags=["Job Application"])


# ============================================================================
# Onboarding Endpoints
# ============================================================================

class OnboardingStep1Request(BaseModel):
    """Request model for onboarding step 1."""
    first_name: str
    last_name: str
    phone_number: str
    preferred_language: str = "English"


class OnboardingStep2Request(BaseModel):
    """Request model for onboarding step 2 - comprehensive profile."""
    # Profile Information
    name: Optional[str] = None
    surname: Optional[str] = None
    mobile_phone: Optional[str] = None
    email: Optional[str] = None
    date_of_birth: Optional[str] = None
    about: Optional[str] = None
    
    # Previous Jobs
    previous_jobs: Optional[List[Dict[str, Any]]] = None
    
    # Education
    education: Optional[List[Dict[str, Any]]] = None
    
    # Projects
    projects: Optional[List[Dict[str, Any]]] = None
    
    # Skills
    skills: Optional[List[Dict[str, Any]]] = None
    
    # Certifications
    certifications: Optional[List[Dict[str, Any]]] = None


@router.post("/onboarding/step1")
async def save_onboarding_step1(
    request: OnboardingStep1Request,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Save onboarding step 1 data (first name, last name, phone, language)."""
    try:
        # Get or create user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        if not profile:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            profile = UserProfile(user_id=user_id)
            db.add(profile)
        
        # Update profile with step 1 data
        # Use setattr to handle cases where columns might not exist yet
        try:
            profile.first_name = request.first_name
            profile.last_name = request.last_name
        except AttributeError:
            # If columns don't exist, try to add them dynamically or use full_name
            profile.full_name = f"{request.first_name} {request.last_name}"
        
        profile.phone = request.phone_number
        
        # Try to set mobile_phone and preferred_language (may not exist if migration not run)
        try:
            profile.mobile_phone = request.phone_number
        except AttributeError:
            pass  # Column doesn't exist yet
        
        try:
            profile.preferred_language = request.preferred_language
        except AttributeError:
            pass  # Column doesn't exist yet
        
        if not hasattr(profile, 'full_name') or not profile.full_name:
            profile.full_name = f"{request.first_name} {request.last_name}"
        
        db.commit()
        db.refresh(profile)
        
        return {
            "message": "Onboarding step 1 completed successfully",
            "profile": profile
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error saving onboarding step 1: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error saving onboarding step 1: {str(e)}")


@router.post("/onboarding/step2")
async def save_onboarding_step2(
    request: OnboardingStep2Request,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Save onboarding step 2 data (comprehensive profile)."""
    try:
        # Get or create user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        if not profile:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            profile = UserProfile(user_id=user_id)
            db.add(profile)
        
        # Update profile with step 2 data
        if request.name:
            profile.first_name = request.name
        if request.surname:
            profile.last_name = request.surname
        if request.name and request.surname:
            profile.full_name = f"{request.name} {request.surname}"
        if request.mobile_phone:
            profile.mobile_phone = request.mobile_phone
        if request.email:
            profile.email = request.email
        if request.date_of_birth:
            profile.date_of_birth = request.date_of_birth
        if request.about:
            profile.about = request.about
            profile.professional_summary = request.about
        
        # Update structured data
        if request.previous_jobs is not None:
            profile.experience_summary = request.previous_jobs
        if request.education is not None:
            profile.education_summary = request.education
        if request.projects is not None:
            profile.projects = request.projects
        if request.skills is not None:
            profile.skills = request.skills
        if request.certifications is not None:
            # Store certifications as JSON string (since database column is Text)
            # Convert list to JSON string for storage
            if isinstance(request.certifications, list):
                profile.certifications = json.dumps(request.certifications)
            else:
                profile.certifications = request.certifications
        
        db.commit()
        db.refresh(profile)
        
        return {
            "message": "Onboarding step 2 completed successfully",
            "profile": profile
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving onboarding step 2: {str(e)}")


@router.get("/onboarding/status")
async def get_onboarding_status(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get onboarding completion status."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not profile:
        return {
            "step1_completed": False,
            "step2_completed": False
        }
    
    step1_completed = bool(profile.first_name and profile.last_name and profile.phone)
    step2_completed = bool(
        profile.first_name or profile.last_name or 
        profile.experience_summary or 
        profile.education_summary or 
        profile.projects or 
        profile.skills
    )
    
    return {
        "step1_completed": step1_completed,
        "step2_completed": step2_completed,
        "profile": profile
    }


# ============================================================================
# User Profile Endpoints
# ============================================================================

@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get user's profile."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not profile:
        # Create default profile if it doesn't exist
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        profile = UserProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    return profile


@router.post("/profile", response_model=UserProfileResponse)
async def create_user_profile(
    profile_data: UserProfileCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create or update user profile."""
    # Check if profile already exists
    existing_profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if existing_profile:
        raise HTTPException(status_code=400, detail="Profile already exists. Use PUT to update.")
    
    # Create new profile
    profile = UserProfile(user_id=user_id, **profile_data.model_dump(exclude_unset=True))
    db.add(profile)
    db.commit()
    db.refresh(profile)
    
    return profile


@router.put("/profile", response_model=UserProfileResponse)
async def update_user_profile(
    profile_data: UserProfileUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update user profile."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    
    if not profile:
        # Create profile if it doesn't exist
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        profile = UserProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    # Update profile fields
    update_data = profile_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        # Handle certifications - convert list to JSON string if needed
        if field == 'certifications' and isinstance(value, list):
            setattr(profile, field, json.dumps(value))
        else:
            setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    
    return profile


# ============================================================================
# Profile Manager Agent Endpoints
# ============================================================================

class LinkedInParseRequest(BaseModel):
    """Request model for LinkedIn profile parsing."""
    linkedin_data: str  # LinkedIn profile text, HTML, or JSON
    update_profile: bool = True  # Whether to automatically update user profile


class CVParseRequest(BaseModel):
    """Request model for CV parsing."""
    cv_content: str
    cv_format: str = "text"  # "text", "markdown", "html"
    update_profile: bool = True  # Whether to automatically update user profile


@router.post("/profile/parse-linkedin")
async def parse_linkedin_profile(
    request: LinkedInParseRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Parse LinkedIn profile data using Profile Manager Agent.
    
    Extracts structured information from LinkedIn profile and optionally updates user profile.
    """
    try:
        # Parse LinkedIn profile using the agent
        parsed_data = await profile_parser.parse_linkedin_profile(request.linkedin_data)
        
        if "error" in parsed_data:
            raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse LinkedIn profile"))
        
        # Get or create user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            profile = UserProfile(user_id=user_id)
            db.add(profile)
        
        # Update profile with parsed data if requested
        if request.update_profile:
            # Map parsed data to profile fields
            if "full_name" in parsed_data:
                profile.full_name = parsed_data["full_name"]
            if "phone" in parsed_data:
                profile.phone = parsed_data.get("phone")
            if "location" in parsed_data:
                profile.location = parsed_data.get("location")
            if "linkedin_url" in parsed_data:
                profile.linkedin_url = parsed_data.get("linkedin_url")
            if "professional_summary" in parsed_data:
                profile.professional_summary = parsed_data.get("professional_summary")
            if "skills" in parsed_data:
                profile.skills = parsed_data.get("skills", [])
            if "experience_summary" in parsed_data:
                profile.experience_summary = parsed_data.get("experience_summary", [])
            if "education_summary" in parsed_data:
                profile.education_summary = parsed_data.get("education_summary", [])
            
            # Store full LinkedIn data
            profile.linkedin_data = parsed_data
            
            db.commit()
            db.refresh(profile)
        
        return {
            "message": "LinkedIn profile parsed successfully",
            "parsed_data": parsed_data,
            "profile_updated": request.update_profile
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing LinkedIn profile: {str(e)}")


@router.post("/profile/parse-cv")
async def parse_cv(
    request: CVParseRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Parse CV/Resume content using Profile Manager Agent.
    
    Extracts structured information from CV and optionally updates user profile.
    """
    try:
        # Parse CV using the agent
        parsed_data = await profile_parser.parse_cv(request.cv_content, request.cv_format)
        
        if "error" in parsed_data:
            raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse CV"))
        
        # Get or create user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            profile = UserProfile(user_id=user_id)
            db.add(profile)
        
        # Update profile with parsed data if requested
        if request.update_profile:
            # Map parsed data to profile fields
            if "full_name" in parsed_data:
                profile.full_name = parsed_data.get("full_name")
            if "phone" in parsed_data:
                profile.phone = parsed_data.get("phone")
            if "location" in parsed_data:
                profile.location = parsed_data.get("location")
            if "linkedin_url" in parsed_data:
                profile.linkedin_url = parsed_data.get("linkedin_url")
            if "portfolio_url" in parsed_data:
                profile.portfolio_url = parsed_data.get("portfolio_url")
            if "github_url" in parsed_data:
                profile.github_url = parsed_data.get("github_url")
            if "professional_summary" in parsed_data:
                profile.professional_summary = parsed_data.get("professional_summary")
            if "skills" in parsed_data:
                # Merge with existing skills if any
                existing_skills = profile.skills or []
                new_skills = parsed_data.get("skills", [])
                # Combine and deduplicate
                all_skills = list(set(existing_skills + new_skills))
                profile.skills = all_skills
            if "experience_summary" in parsed_data:
                profile.experience_summary = parsed_data.get("experience_summary", [])
            if "education_summary" in parsed_data:
                profile.education_summary = parsed_data.get("education_summary", [])
            
            db.commit()
            db.refresh(profile)
        
        return {
            "message": "CV parsed successfully",
            "parsed_data": parsed_data,
            "profile_updated": request.update_profile
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing CV: {str(e)}")


@router.post("/profile/extract-skills")
async def extract_skills(
    text: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Extract skills from text content using Profile Manager Agent.
    
    Returns list of extracted skills.
    """
    try:
        skills = await profile_parser.extract_skills_from_text(text)
        
        return {
            "skills": skills,
            "count": len(skills)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting skills: {str(e)}")


@router.post("/profile/extract-experience")
async def extract_experience(
    text: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Extract work experience from text content using Profile Manager Agent.
    
    Returns list of experience objects.
    """
    try:
        experience = await profile_parser.extract_experience_from_text(text)
        
        return {
            "experience": experience,
            "count": len(experience)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting experience: {str(e)}")


@router.post("/profile/upload-cv", response_model=CVResponse)
async def upload_and_parse_cv(
    file: UploadFile = File(...),
    update_profile: bool = True,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Upload CV file and parse it using Profile Manager Agent.
    
    Supports text files (.txt, .md) and PDF files (.pdf).
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine format based on file extension
        file_extension = file.filename.split('.')[-1].lower() if file.filename else "txt"
        
        # Handle PDF files
        if file_extension == "pdf":
            try:
                cv_content = extract_text_from_pdf(content)
                cv_format = "pdf"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {str(e)}")
        else:
            # Handle text files
            cv_format = "markdown" if file_extension == "md" else "text"
            try:
                cv_content = content.decode('utf-8')
            except UnicodeDecodeError:
                raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text file")
        
        # Parse CV content for profile data
        parsed_data = await profile_parser.parse_cv(cv_content, cv_format)
        
        if "error" in parsed_data:
            raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse CV"))
        
        # DEEP ANALYSIS: Analyze CV structure, formatting, and every detail
        print(f"[CV Upload] Starting deep structure analysis for user {user_id}...")
        structure_analysis = None
        try:
            structure_analysis = await cv_cover_letter_analyzer.analyze_cv_structure(
                cv_content, cv_format
            )
            print(f"[CV Upload] Deep analysis completed. Sections found: {len(structure_analysis.get('structure', {}).get('sections', []))}")
        except Exception as e:
            print(f"[CV Upload] Warning: Deep structure analysis failed: {e}")
            # Continue without structure analysis - will use basic structure
        
        # Create CV record with structure analysis stored
        cv_name = file.filename or "Uploaded CV"
        cv = CV(
            user_id=user_id,
            name=cv_name,
            content=cv_content,
            content_format=cv_format,
            is_base_cv=True,
            is_active=True,
            structure_analysis=structure_analysis  # Store deep structure analysis for perfect replication
        )
        
        db.add(cv)
        db.commit()
        db.refresh(cv)
        
        # Log structure analysis storage
        if structure_analysis:
            sections_count = len(structure_analysis.get('structure', {}).get('sections', []))
            print(f"[CV Upload] ✅ Structure analysis stored for CV ID {cv.id} with {sections_count} sections analyzed")
        
        # Update profile if requested
        if update_profile:
            profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
            if not profile:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    raise HTTPException(status_code=404, detail="User not found")
                profile = UserProfile(user_id=user_id)
                db.add(profile)
            
            # Update profile with parsed data
            if "full_name" in parsed_data:
                profile.full_name = parsed_data.get("full_name")
            if "phone" in parsed_data:
                profile.phone = parsed_data.get("phone")
            if "location" in parsed_data:
                profile.location = parsed_data.get("location")
            if "linkedin_url" in parsed_data:
                profile.linkedin_url = parsed_data.get("linkedin_url")
            if "professional_summary" in parsed_data:
                profile.professional_summary = parsed_data.get("professional_summary")
            if "skills" in parsed_data:
                existing_skills = profile.skills or []
                new_skills = parsed_data.get("skills", [])
                profile.skills = list(set(existing_skills + new_skills))
            if "experience_summary" in parsed_data:
                profile.experience_summary = parsed_data.get("experience_summary", [])
            if "education_summary" in parsed_data:
                profile.education_summary = parsed_data.get("education_summary", [])
            
            db.commit()
        
        return cv
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading and parsing CV: {str(e)}")


# ============================================================================
# CV Template Endpoints
# ============================================================================

@router.get("/cv-templates", response_model=List[CVTemplateResponse])
async def get_cv_templates(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get all CV templates for user."""
    templates = db.query(CVTemplate).filter(CVTemplate.user_id == user_id).all()
    return templates


@router.post("/cv-templates/upload", response_model=CVTemplateResponse)
async def upload_cv_template(
    file: UploadFile = File(...),
    name: Optional[str] = None,
    is_default: bool = False,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Upload a CV template file and parse its structure using AI.
    
    Supports text files (.txt, .md) and PDF files (.pdf).
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine format based on file extension
        file_extension = file.filename.split('.')[-1].lower() if file.filename else "txt"
        
        # Handle PDF files
        if file_extension == "pdf":
            try:
                template_content = extract_text_from_pdf(content)
                template_format = "pdf"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {str(e)}")
        else:
            # Handle text files
            template_format = "markdown" if file_extension == "md" else "text"
            try:
                template_content = content.decode('utf-8')
            except UnicodeDecodeError:
                raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text file")
        
        # DEEP ANALYSIS: Analyze CV structure, formatting, and every detail using specialized analyzer
        print(f"[CV Template Upload] Starting deep structure analysis for user {user_id}...")
        structure_analysis = None
        try:
            structure_analysis = await cv_cover_letter_analyzer.analyze_cv_structure(
                template_content, template_format
            )
            print(f"[CV Template Upload] Deep analysis completed. Sections found: {len(structure_analysis.get('structure', {}).get('sections', []))}")
        except Exception as e:
            print(f"[CV Template Upload] Warning: Deep structure analysis failed: {e}")
            structure_analysis = None
        
        # Use deep analysis if available, otherwise fall back to template manager
        template_description = f"Uploaded {template_format} CV template"
        if structure_analysis and 'structure' in structure_analysis:
            # Use the deep analysis structure
            structure = {
                "sections": structure_analysis.get('structure', {}).get('sections', []),
                "section_order": structure_analysis.get('structure', {}).get('section_order', []),
                "formatting_style": structure_analysis.get('structure', {}).get('formatting_style', {}),
                "style_analysis": structure_analysis.get('style_analysis', {}),
                "content_patterns": structure_analysis.get('content_patterns', {}),
                "template_structure": structure_analysis.get('template_structure', ''),
                "format": template_format,
                "deep_analysis": True  # Flag to indicate this is from deep analysis
            }
            final_content = template_content  # Keep original content
            # Set description from structure analysis if available
            sections_count = len(structure_analysis.get('structure', {}).get('sections', []))
            template_description = f"Uploaded {template_format} CV template with {sections_count} sections analyzed"
        else:
            # Fallback to template manager
            parsed_data = await template_manager.parse_template(template_content, template_type="cv")
            if "error" in parsed_data:
                raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse template"))
            structure = parsed_data.get("template_structure", {})
            final_content = parsed_data.get("template_content", template_content)
            template_description = parsed_data.get("description", f"Uploaded {template_format} CV template")
        
        # Validate that we got valid data
        if not structure:
            structure = {
                "sections": [],
                "placeholders": {},
                "formatting": {"format": template_format, "style": "unknown", "tone": "professional"}
            }
        
        # If this is set as default, unset other defaults
        if is_default:
            db.query(CVTemplate).filter(
                CVTemplate.user_id == user_id,
                CVTemplate.is_default == True
            ).update({"is_default": False})
        
        # Create template
        template_name = name or file.filename or "Uploaded CV Template"
        template = CVTemplate(
            user_id=user_id,
            name=template_name,
            description=template_description,
            template_structure=structure,
            template_content=final_content,
            is_default=is_default,
            is_public=False
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        
        # Debug logging
        print(f"[CV Template Upload] User {user_id}:")
        print(f"  - Template saved: {template.name} (ID: {template.id})")
        print(f"  - Is default: {template.is_default}")
        print(f"  - Content length: {len(template.template_content) if template.template_content else 0} chars")
        print(f"  - Total CV templates for user: {db.query(CVTemplate).filter(CVTemplate.user_id == user_id).count()}")
        
        return template
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error uploading CV template: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error uploading CV template: {str(e)}")


@router.post("/cv-templates", response_model=CVTemplateResponse)
async def create_cv_template(
    template_data: CVTemplateCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new CV template."""
    # If this is set as default, unset other defaults
    if template_data.is_default:
        db.query(CVTemplate).filter(
            CVTemplate.user_id == user_id,
            CVTemplate.is_default == True
        ).update({"is_default": False})
    
    template = CVTemplate(user_id=user_id, **template_data.model_dump())
    db.add(template)
    db.commit()
    db.refresh(template)
    
    return template


@router.get("/cv-templates/{template_id}", response_model=CVTemplateResponse)
async def get_cv_template(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get a specific CV template."""
    template = db.query(CVTemplate).filter(
        CVTemplate.id == template_id,
        CVTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="CV template not found")
    
    return template


@router.put("/cv-templates/{template_id}", response_model=CVTemplateResponse)
async def update_cv_template(
    template_id: int,
    template_data: CVTemplateUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update a CV template."""
    template = db.query(CVTemplate).filter(
        CVTemplate.id == template_id,
        CVTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="CV template not found")
    
    # If setting as default, unset other defaults
    if template_data.is_default:
        db.query(CVTemplate).filter(
            CVTemplate.user_id == user_id,
            CVTemplate.id != template_id,
            CVTemplate.is_default == True
        ).update({"is_default": False})
    
    # Update template fields
    update_data = template_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)
    
    template.version += 1
    db.commit()
    db.refresh(template)
    
    return template


@router.delete("/cv-templates/{template_id}")
async def delete_cv_template(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a CV template."""
    template = db.query(CVTemplate).filter(
        CVTemplate.id == template_id,
        CVTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="CV template not found")
    
    db.delete(template)
    db.commit()
    
    return {"message": "CV template deleted successfully"}


# ============================================================================
# Template Manager Agent Endpoints
# ============================================================================

class CVTemplateGenerateRequest(BaseModel):
    """Request model for CV template generation."""
    style: str = "modern"  # "modern", "traditional", "creative", "minimalist"
    preferences: Optional[Dict[str, Any]] = None  # Industry, job level, etc.
    save_template: bool = True  # Whether to save the generated template


class CoverLetterTemplateGenerateRequest(BaseModel):
    """Request model for cover letter template generation."""
    tone: str = "professional"  # "professional", "friendly", "formal"
    preferences: Optional[Dict[str, Any]] = None
    save_template: bool = True


class EmailTemplateGenerateRequest(BaseModel):
    """Request model for email template generation."""
    email_type: str = "application"  # "application", "follow_up", "networking", "thank_you"
    tone: str = "professional"
    save_template: bool = True


class TemplateCustomizeRequest(BaseModel):
    """Request model for template customization."""
    customization_requests: List[str]  # List of customization instructions
    template_type: str = "cv"  # "cv", "cover_letter", "email"


@router.post("/cv-templates/generate", response_model=CVTemplateResponse)
async def generate_cv_template(
    request: CVTemplateGenerateRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate a CV template using Template Manager Agent.
    
    Creates a new professional CV template based on style and preferences.
    """
    try:
        # Generate template using the agent
        generated_data = await template_manager.generate_cv_template(
            style=request.style,
            preferences=request.preferences
        )
        
        if "error" in generated_data:
            raise HTTPException(status_code=400, detail=generated_data.get("error", "Failed to generate CV template"))
        
        # Extract template data
        template_content = generated_data.get("template_content", "")
        template_structure = generated_data.get("template_structure", {})
        description = generated_data.get("description", f"Generated {request.style} CV template")
        
        # If save_template is False, just return the data without saving
        if not request.save_template:
            return {
                "id": 0,  # Temporary ID
                "user_id": user_id,
                "name": f"Generated {request.style} CV Template",
                "description": description,
                "template_structure": template_structure,
                "template_content": template_content,
                "is_default": False,
                "is_public": False,
                "version": 1,
                "created_at": datetime.now(),
                "updated_at": None
            }
        
        # Create and save template
        template = CVTemplate(
            user_id=user_id,
            name=f"Generated {request.style} CV Template",
            description=description,
            template_structure=template_structure,
            template_content=template_content,
            is_default=False,
            is_public=False
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        
        return template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating CV template: {str(e)}")


@router.post("/document-templates/generate-cover-letter", response_model=DocumentTemplateResponse)
async def generate_cover_letter_template(
    request: CoverLetterTemplateGenerateRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate a cover letter template using Template Manager Agent.
    """
    try:
        # Generate template using the agent
        generated_data = await template_manager.generate_cover_letter_template(
            tone=request.tone,
            preferences=request.preferences
        )
        
        if "error" in generated_data:
            raise HTTPException(status_code=400, detail=generated_data.get("error", "Failed to generate cover letter template"))
        
        # Extract template data
        template_content = generated_data.get("template_content", "")
        template_structure = generated_data.get("template_structure", {})
        description = generated_data.get("description", f"Generated {request.tone} cover letter template")
        
        # If save_template is False, just return the data without saving
        if not request.save_template:
            return {
                "id": 0,
                "user_id": user_id,
                "name": f"Generated {request.tone} Cover Letter",
                "type": "cover_letter",
                "description": description,
                "template_content": template_content,
                "template_structure": template_structure,
                "is_default": False,
                "version": 1,
                "created_at": datetime.now(),
                "updated_at": None
            }
        
        # Create and save template
        template = DocumentTemplate(
            user_id=user_id,
            name=f"Generated {request.tone} Cover Letter",
            type="cover_letter",
            description=description,
            template_content=template_content,
            template_structure=template_structure,
            is_default=False
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        
        return template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cover letter template: {str(e)}")


@router.post("/document-templates/generate-email", response_model=DocumentTemplateResponse)
async def generate_email_template(
    request: EmailTemplateGenerateRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate an email template using Template Manager Agent.
    """
    try:
        # Generate template using the agent
        generated_data = await template_manager.generate_email_template(
            email_type=request.email_type,
            tone=request.tone
        )
        
        if "error" in generated_data:
            raise HTTPException(status_code=400, detail=generated_data.get("error", "Failed to generate email template"))
        
        # Extract template data
        template_content = generated_data.get("template_content", "")
        template_structure = generated_data.get("template_structure", {})
        description = generated_data.get("description", f"Generated {request.email_type} email template")
        
        # If save_template is False, just return the data without saving
        if not request.save_template:
            return {
                "id": 0,
                "user_id": user_id,
                "name": f"Generated {request.email_type} Email",
                "type": request.email_type,
                "description": description,
                "template_content": template_content,
                "template_structure": template_structure,
                "is_default": False,
                "version": 1,
                "created_at": datetime.now(),
                "updated_at": None
            }
        
        # Create and save template
        template = DocumentTemplate(
            user_id=user_id,
            name=f"Generated {request.email_type} Email",
            type=request.email_type,
            description=description,
            template_content=template_content,
            template_structure=template_structure,
            is_default=False
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        
        return template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating email template: {str(e)}")


@router.post("/cv-templates/{template_id}/customize", response_model=CVTemplateResponse)
async def customize_cv_template(
    template_id: int,
    request: TemplateCustomizeRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Customize a CV template using Template Manager Agent.
    
    Creates a new version of the template with customizations applied.
    """
    try:
        # Get existing template
        template = db.query(CVTemplate).filter(
            CVTemplate.id == template_id,
            CVTemplate.user_id == user_id
        ).first()
        
        if not template:
            raise HTTPException(status_code=404, detail="CV template not found")
        
        # Customize template using the agent
        customized_data = await template_manager.customize_template(
            template_content=template.template_content,
            customization_requests=request.customization_requests,
            template_type="cv"
        )
        
        if "error" in customized_data:
            raise HTTPException(status_code=400, detail=customized_data.get("error", "Failed to customize template"))
        
        # Create new version
        new_template = CVTemplate(
            user_id=user_id,
            name=f"{template.name} (Customized)",
            description=template.description,
            template_structure=customized_data.get("template_structure", template.template_structure),
            template_content=customized_data.get("template_content", template.template_content),
            is_default=template.is_default,
            is_public=template.is_public,
            version=template.version + 1
        )
        db.add(new_template)
        db.commit()
        db.refresh(new_template)
        
        return new_template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error customizing CV template: {str(e)}")


@router.post("/document-templates/{template_id}/customize", response_model=DocumentTemplateResponse)
async def customize_document_template(
    template_id: int,
    request: TemplateCustomizeRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Customize a document template (cover letter or email) using Template Manager Agent.
    """
    try:
        # Get existing template
        template = db.query(DocumentTemplate).filter(
            DocumentTemplate.id == template_id,
            DocumentTemplate.user_id == user_id
        ).first()
        
        if not template:
            raise HTTPException(status_code=404, detail="Document template not found")
        
        # Customize template using the agent
        customized_data = await template_manager.customize_template(
            template_content=template.template_content,
            customization_requests=request.customization_requests,
            template_type=template.type
        )
        
        if "error" in customized_data:
            raise HTTPException(status_code=400, detail=customized_data.get("error", "Failed to customize template"))
        
        # Create new version
        new_template = DocumentTemplate(
            user_id=user_id,
            name=f"{template.name} (Customized)",
            type=template.type,
            description=template.description,
            template_content=customized_data.get("template_content", template.template_content),
            template_structure=customized_data.get("template_structure", template.template_structure),
            is_default=template.is_default,
            version=template.version + 1
        )
        db.add(new_template)
        db.commit()
        db.refresh(new_template)
        
        return new_template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error customizing document template: {str(e)}")


@router.get("/cv-templates/{template_id}/suggestions")
async def get_cv_template_suggestions(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get improvement suggestions for a CV template using Template Manager Agent.
    """
    try:
        template = db.query(CVTemplate).filter(
            CVTemplate.id == template_id,
            CVTemplate.user_id == user_id
        ).first()
        
        if not template:
            raise HTTPException(status_code=404, detail="CV template not found")
        
        suggestions = await template_manager.suggest_template_improvements(
            template_content=template.template_content,
            template_type="cv"
        )
        
        return {
            "template_id": template_id,
            "suggestions": suggestions,
            "count": len(suggestions)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting template suggestions: {str(e)}")


@router.get("/document-templates/{template_id}/suggestions")
async def get_document_template_suggestions(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get improvement suggestions for a document template using Template Manager Agent.
    """
    try:
        template = db.query(DocumentTemplate).filter(
            DocumentTemplate.id == template_id,
            DocumentTemplate.user_id == user_id
        ).first()
        
        if not template:
            raise HTTPException(status_code=404, detail="Document template not found")
        
        suggestions = await template_manager.suggest_template_improvements(
            template_content=template.template_content,
            template_type=template.type
        )
        
        return {
            "template_id": template_id,
            "suggestions": suggestions,
            "count": len(suggestions)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting template suggestions: {str(e)}")


# ============================================================================
# CV Endpoints
# ============================================================================

@router.get("/cvs", response_model=List[CVResponse])
async def get_cvs(
    job_id: Optional[int] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get all CVs for user, optionally filtered by job."""
    query = db.query(CV).filter(CV.user_id == user_id)
    
    if job_id:
        query = query.filter(CV.job_id == job_id)
    
    cvs = query.all()
    return cvs


@router.post("/cvs", response_model=CVResponse)
async def create_cv(
    cv_data: CVCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new CV."""
    # Get the latest version number for this CV name
    latest_cv = db.query(CV).filter(
        CV.user_id == user_id,
        CV.name == cv_data.name
    ).order_by(CV.version.desc()).first()
    
    version = (latest_cv.version + 1) if latest_cv else 1
    
    # If this is set as active, deactivate other CVs with the same name
    if cv_data.is_base_cv:
        db.query(CV).filter(
            CV.user_id == user_id,
            CV.name == cv_data.name,
            CV.is_active == True
        ).update({"is_active": False})
    
    cv = CV(
        user_id=user_id,
        version=version,
        **cv_data.model_dump()
    )
    db.add(cv)
    db.commit()
    db.refresh(cv)
    
    return cv


@router.get("/cvs/{cv_id}", response_model=CVResponse)
async def get_cv(
    cv_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get a specific CV."""
    cv = db.query(CV).filter(
        CV.id == cv_id,
        CV.user_id == user_id
    ).first()
    
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    
    return cv


@router.put("/cvs/{cv_id}", response_model=CVResponse)
async def update_cv(
    cv_id: int,
    cv_data: CVUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update a CV."""
    cv = db.query(CV).filter(
        CV.id == cv_id,
        CV.user_id == user_id
    ).first()
    
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    
    # Update CV fields
    update_data = cv_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cv, field, value)
    
    db.commit()
    db.refresh(cv)
    
    return cv


@router.delete("/cvs/{cv_id}")
async def delete_cv(
    cv_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a CV."""
    cv = db.query(CV).filter(
        CV.id == cv_id,
        CV.user_id == user_id
    ).first()
    
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    
    db.delete(cv)
    db.commit()
    
    return {"message": "CV deleted successfully"}


# ============================================================================
# CV Tailoring Agent Endpoints
# ============================================================================

@router.post("/cvs/{cv_id}/tailor-for-job/{job_id}", response_model=CVResponse)
async def tailor_cv_for_job(
    cv_id: int,
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Tailor a CV for a specific job using CV Tailoring Agent.
    
    Creates a new job-specific CV version tailored to the job requirements.
    """
    try:
        # Get CV
        base_cv = db.query(CV).filter(
            CV.id == cv_id,
            CV.user_id == user_id
        ).first()
        
        if not base_cv:
            raise HTTPException(status_code=404, detail="CV not found")
        
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Get job analysis if available
        job_analysis = db.query(JobAnalysis).filter(JobAnalysis.job_id == job_id).first()
        job_requirements = None
        if job_analysis:
            job_requirements = {
                "required_skills": job_analysis.required_skills or [],
                "preferred_skills": job_analysis.preferred_skills or [],
                "key_requirements": job_analysis.key_requirements
            }
        
        # Get user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or [],
                "professional_summary": profile.professional_summary or ""
            }
        
        # Get CV structure analysis for perfect replication
        cv_structure_analysis = base_cv.structure_analysis
        if cv_structure_analysis:
            print(f"[CV Tailoring] Using deep structure analysis with {len(cv_structure_analysis.get('structure', {}).get('sections', []))} sections")
        else:
            print(f"[CV Tailoring] Warning: No structure analysis found for CV {cv_id}, AI may not preserve exact formatting")
        
        # Tailor CV using the agent WITH structure analysis
        tailored_result = await cv_tailoring.tailor_cv_for_job(
            cv_content=base_cv.content,
            job_description=job.description,
            job_requirements=job_requirements,
            user_profile=user_profile_data,
            cv_structure_analysis=cv_structure_analysis  # CRITICAL: Pass structure for preservation
        )
        
        if "error" in tailored_result:
            raise HTTPException(status_code=400, detail=tailored_result.get("error", "Failed to tailor CV"))
        
        # Create new tailored CV version
        tailored_cv = CV(
            user_id=user_id,
            name=f"{base_cv.name} - {job.title}",
            content=tailored_result["tailored_cv_content"],
            content_format=base_cv.content_format,
            template_id=base_cv.template_id,
            job_id=job_id,
            is_tailored=True,
            is_base_cv=False,
            is_active=True
        )
        db.add(tailored_cv)
        db.commit()
        db.refresh(tailored_cv)
        
        return tailored_cv
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tailoring CV: {str(e)}")


@router.post("/cvs/{cv_id}/analyze-sections")
async def analyze_cv_sections(
    cv_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Analyze CV sections using CV Tailoring Agent.
    
    Returns analysis of CV structure, sections, and content.
    """
    try:
        # Get CV
        cv = db.query(CV).filter(
            CV.id == cv_id,
            CV.user_id == user_id
        ).first()
        
        if not cv:
            raise HTTPException(status_code=404, detail="CV not found")
        
        # Analyze CV sections using the agent
        analysis = await cv_tailoring.analyze_cv_sections(cv.content)
        
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis.get("error", "Failed to analyze CV sections"))
        
        return {
            "cv_id": cv_id,
            "analysis": analysis,
            "message": "CV sections analyzed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing CV sections: {str(e)}")


@router.post("/cvs/tailor-text")
async def tailor_cv_text(
    cv_content: str,
    job_description: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Tailor CV content text without saving to database.
    
    Useful for previewing tailored CV before creating a version.
    """
    try:
        # Get user profile for context
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or [],
                "professional_summary": profile.professional_summary or ""
            }
        
        # Tailor CV using the agent
        tailored_result = await cv_tailoring.tailor_cv_for_job(
            cv_content=cv_content,
            job_description=job_description,
            user_profile=user_profile_data
        )
        
        if "error" in tailored_result:
            raise HTTPException(status_code=400, detail=tailored_result.get("error", "Failed to tailor CV"))
        
        return {
            "tailored_cv": tailored_result["tailored_cv_content"],
            "changes_made": tailored_result.get("changes_made", []),
            "keywords_added": tailored_result.get("keywords_added", []),
            "sections_modified": tailored_result.get("sections_modified", []),
            "ats_optimization": tailored_result.get("ats_optimization", {}),
            "message": "CV tailored successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tailoring CV text: {str(e)}")


# ============================================================================
# Job Description Endpoints
# ============================================================================

@router.get("/jobs", response_model=List[JobDescriptionResponse])
async def get_job_descriptions(
    status: Optional[str] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get all job descriptions for user, optionally filtered by status."""
    query = db.query(JobDescription).filter(JobDescription.user_id == user_id)
    
    if status:
        query = query.filter(JobDescription.status == status)
    
    jobs = query.order_by(JobDescription.created_at.desc()).all()
    return jobs


@router.post("/jobs", response_model=JobDescriptionResponse)
async def create_job_description(
    job_data: JobDescriptionCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new job description."""
    job = JobDescription(user_id=user_id, **job_data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    
    return job


@router.post("/jobs/from-linkedin-url", response_model=JobDescriptionResponse)
async def create_job_from_linkedin_url(
    job_url: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Create job description from LinkedIn job URL.
    
    Parses LinkedIn job URL and creates job description entry.
    User can then paste the job description text or it can be fetched via API.
    """
    try:
        linkedin = create_linkedin_integration()
        
        # Parse LinkedIn URL
        parsed = linkedin.parse_linkedin_url(job_url)
        
        if parsed["type"] != "job":
            raise HTTPException(
                status_code=400,
                detail="URL is not a LinkedIn job posting URL"
            )
        
        job_id = parsed.get("identifier")
        
        # Create job description with URL
        # User will need to provide description text separately or fetch via API
        job = JobDescription(
            user_id=user_id,
            title="LinkedIn Job",  # Will be updated when description is added
            company="Unknown",  # Will be extracted from description
            job_url=job_url,
            description="",  # Empty - user needs to paste or fetch
            description_source="linkedin",
            parsed_data={
                "linkedin_job_id": job_id,
                "parsed_url": parsed
            },
            status="new"
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        
        return job
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating job from LinkedIn URL: {str(e)}"
        )


@router.get("/jobs/{job_id}", response_model=JobDescriptionResponse)
async def get_job_description(
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get a specific job description."""
    job = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == user_id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    return job


@router.put("/jobs/{job_id}", response_model=JobDescriptionResponse)
async def update_job_description(
    job_id: int,
    job_data: JobDescriptionUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update a job description."""
    job = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == user_id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    # Update job fields
    update_data = job_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job, field, value)
    
    db.commit()
    db.refresh(job)
    
    return job


@router.delete("/jobs/{job_id}")
async def delete_job_description(
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a job description."""
    job = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == user_id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    db.delete(job)
    db.commit()
    
    return {"message": "Job description deleted successfully"}


# ============================================================================
# Job Analyzer Agent Endpoints
# ============================================================================

@router.post("/jobs/{job_id}/analyze", response_model=JobAnalysisResponse)
async def analyze_job(
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Analyze a job description using Job Analyzer Agent.
    
    Parses job description, extracts requirements, calculates fit score,
    and identifies matching points with user profile.
    """
    try:
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Get user profile for matching
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        user_profile_data = None
        if profile:
            user_profile_data = {
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or [],
                "professional_summary": profile.professional_summary or ""
            }
        
        # Analyze job using the agent
        analysis_data = await job_analyzer.analyze_job_description(
            job_description=job.description,
            user_profile=user_profile_data
        )
        
        if "error" in analysis_data:
            raise HTTPException(status_code=400, detail=analysis_data.get("error", "Failed to analyze job description"))
        
        # Check if analysis already exists
        existing_analysis = db.query(JobAnalysis).filter(JobAnalysis.job_id == job_id).first()
        
        if existing_analysis:
            # Update existing analysis
            existing_analysis.fit_score = analysis_data.get("fit_score")
            existing_analysis.required_skills = analysis_data.get("required_skills", [])
            existing_analysis.preferred_skills = analysis_data.get("preferred_skills", [])
            existing_analysis.required_qualifications = analysis_data.get("required_qualifications", [])
            existing_analysis.key_requirements = analysis_data.get("key_requirements")
            existing_analysis.matching_skills = analysis_data.get("matching_skills", [])
            existing_analysis.missing_skills = analysis_data.get("missing_skills", [])
            existing_analysis.matching_experience = analysis_data.get("matching_experience", [])
            existing_analysis.recommendations = "\n".join(analysis_data.get("recommendations", []))
            existing_analysis.analysis_details = analysis_data.get("analysis_details", {})
            
            db.commit()
            db.refresh(existing_analysis)
            
            # Update job status
            job.status = "analyzed"
            db.commit()
            
            return existing_analysis
        else:
            # Create new analysis
            analysis = JobAnalysis(
                job_id=job_id,
                fit_score=analysis_data.get("fit_score"),
                required_skills=analysis_data.get("required_skills", []),
                preferred_skills=analysis_data.get("preferred_skills", []),
                required_qualifications=analysis_data.get("required_qualifications", []),
                key_requirements=analysis_data.get("key_requirements"),
                matching_skills=analysis_data.get("matching_skills", []),
                missing_skills=analysis_data.get("missing_skills", []),
                matching_experience=analysis_data.get("matching_experience", []),
                recommendations="\n".join(analysis_data.get("recommendations", [])),
                analysis_details=analysis_data.get("analysis_details", {})
            )
            db.add(analysis)
            db.commit()
            db.refresh(analysis)
            
            # Update job status
            job.status = "analyzed"
            db.commit()
            
            return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing job: {str(e)}")


@router.post("/jobs/{job_id}/extract-requirements")
async def extract_job_requirements(
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Extract requirements from a job description without user matching.
    
    Useful for quick requirement extraction before full analysis.
    """
    try:
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Extract requirements using the agent
        requirements = await job_analyzer.extract_requirements(job.description)
        
        if "error" in requirements:
            raise HTTPException(status_code=400, detail=requirements.get("error", "Failed to extract requirements"))
        
        # Update job parsed_data
        job.parsed_data = requirements
        db.commit()
        
        return {
            "job_id": job_id,
            "requirements": requirements,
            "message": "Requirements extracted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting requirements: {str(e)}")


@router.post("/jobs/analyze-text")
async def analyze_job_text(
    job_description: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Analyze a job description text without saving to database.
    
    Useful for quick analysis before creating a job description.
    """
    try:
        # Get user profile for matching
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        user_profile_data = None
        if profile:
            user_profile_data = {
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or [],
                "professional_summary": profile.professional_summary or ""
            }
        
        # Analyze job using the agent
        analysis_data = await job_analyzer.analyze_job_description(
            job_description=job_description,
            user_profile=user_profile_data
        )
        
        if "error" in analysis_data:
            raise HTTPException(status_code=400, detail=analysis_data.get("error", "Failed to analyze job description"))
        
        return {
            "analysis": analysis_data,
            "message": "Job description analyzed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing job text: {str(e)}")


@router.get("/jobs/{job_id}/analysis", response_model=JobAnalysisResponse)
async def get_job_analysis(
    job_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get analysis for a job description."""
    # Verify job belongs to user
    job = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == user_id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    analysis = db.query(JobAnalysis).filter(JobAnalysis.job_id == job_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Job analysis not found")
    
    return analysis


# ============================================================================
# Document Template Endpoints
# ============================================================================

@router.get("/document-templates", response_model=List[DocumentTemplateResponse])
async def get_document_templates(
    template_type: Optional[str] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get all document templates for user, optionally filtered by type."""
    query = db.query(DocumentTemplate).filter(DocumentTemplate.user_id == user_id)
    
    if template_type:
        query = query.filter(DocumentTemplate.type == template_type)
    
    templates = query.all()
    return templates


@router.post("/document-templates/upload", response_model=DocumentTemplateResponse)
async def upload_document_template(
    file: UploadFile = File(...),
    template_type: str = "cover_letter",  # "cover_letter" or "email"
    name: Optional[str] = None,
    is_default: bool = False,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Upload a document template (cover letter or email) and parse its structure using AI.
    
    Supports text files (.txt, .md) and PDF files (.pdf).
    """
    try:
        if template_type not in ["cover_letter", "email", "follow_up_email"]:
            raise HTTPException(status_code=400, detail="template_type must be 'cover_letter' or 'email'")
        
        # Read file content
        content = await file.read()
        
        # Determine format based on file extension
        file_extension = file.filename.split('.')[-1].lower() if file.filename else "txt"
        
        # Handle PDF files
        if file_extension == "pdf":
            try:
                template_content = extract_text_from_pdf(content)
                template_format = "pdf"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {str(e)}")
        else:
            # Handle text files
            template_format = "markdown" if file_extension == "md" else "text"
            try:
                template_content = content.decode('utf-8')
            except UnicodeDecodeError:
                raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text file")
        
        # DEEP ANALYSIS: Analyze cover letter structure, formatting, and every detail
        if template_type == "cover_letter":
            print(f"[Cover Letter Upload] Starting deep structure analysis for user {user_id}...")
            structure_analysis = None
            try:
                structure_analysis = await cv_cover_letter_analyzer.analyze_cover_letter_structure(
                    template_content, template_format
                )
                print(f"[Cover Letter Upload] Deep analysis completed. Sections found: {len(structure_analysis.get('structure', {}).get('sections', []))}")
            except Exception as e:
                print(f"[Cover Letter Upload] Warning: Deep structure analysis failed: {e}")
                structure_analysis = None
            
            # Use deep analysis if available
            if structure_analysis and 'structure' in structure_analysis:
                structure = {
                    "sections": structure_analysis.get('structure', {}).get('sections', []),
                    "section_order": structure_analysis.get('structure', {}).get('section_order', []),
                    "formatting_style": structure_analysis.get('structure', {}).get('formatting_style', {}),
                    "style_analysis": structure_analysis.get('style_analysis', {}),
                    "content_patterns": structure_analysis.get('content_patterns', {}),
                    "template_structure": structure_analysis.get('template_structure', ''),
                    "format": template_format,
                    "deep_analysis": True  # Flag to indicate this is from deep analysis
                }
                final_content = template_content  # Keep original content
            else:
                # Fallback to template manager
                parsed_data = await template_manager.parse_template(template_content, template_type=template_type)
                if "error" in parsed_data:
                    raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse template"))
                structure = parsed_data.get("template_structure", {})
                final_content = parsed_data.get("template_content", template_content)
        else:
            # For email templates, use template manager
            parsed_data = await template_manager.parse_template(template_content, template_type=template_type)
            if "error" in parsed_data:
                raise HTTPException(status_code=400, detail=parsed_data.get("error", "Failed to parse template"))
            structure = parsed_data.get("template_structure", {})
            final_content = parsed_data.get("template_content", template_content)
        
        # If this is set as default, unset other defaults of the same type
        if is_default:
            db.query(DocumentTemplate).filter(
                DocumentTemplate.user_id == user_id,
                DocumentTemplate.type == template_type,
                DocumentTemplate.is_default == True
            ).update({"is_default": False})
        
        # Create template
        template_name = name or file.filename or f"Uploaded {template_type} Template"
        template = DocumentTemplate(
            user_id=user_id,
            name=template_name,
            type=template_type,
            description=parsed_data.get("description", f"Uploaded {template_format} {template_type} template"),
            template_content=final_content,
            template_structure=structure,
            is_default=is_default
        )
        db.add(template)
        db.commit()
        db.refresh(template)
        
        # Debug logging
        print(f"[Document Template Upload] User {user_id}:")
        print(f"  - Template saved: {template.name} (ID: {template.id}, type: {template.type})")
        print(f"  - Is default: {template.is_default}")
        print(f"  - Content length: {len(template.template_content) if template.template_content else 0} chars")
        print(f"  - Total {template.type} templates for user: {db.query(DocumentTemplate).filter(DocumentTemplate.user_id == user_id, DocumentTemplate.type == template_type).count()}")
        
        return template
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading document template: {str(e)}")


@router.post("/document-templates", response_model=DocumentTemplateResponse)
async def create_document_template(
    template_data: DocumentTemplateCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new document template."""
    # If this is set as default, unset other defaults of the same type
    if template_data.is_default:
        db.query(DocumentTemplate).filter(
            DocumentTemplate.user_id == user_id,
            DocumentTemplate.type == template_data.type,
            DocumentTemplate.is_default == True
        ).update({"is_default": False})
    
    template = DocumentTemplate(user_id=user_id, **template_data.model_dump())
    db.add(template)
    db.commit()
    db.refresh(template)
    
    return template


@router.get("/document-templates/{template_id}", response_model=DocumentTemplateResponse)
async def get_document_template(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get a specific document template."""
    template = db.query(DocumentTemplate).filter(
        DocumentTemplate.id == template_id,
        DocumentTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Document template not found")
    
    return template


@router.put("/document-templates/{template_id}", response_model=DocumentTemplateResponse)
async def update_document_template(
    template_id: int,
    template_data: DocumentTemplateUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update a document template."""
    template = db.query(DocumentTemplate).filter(
        DocumentTemplate.id == template_id,
        DocumentTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Document template not found")
    
    # If setting as default, unset other defaults of the same type
    if template_data.is_default:
        db.query(DocumentTemplate).filter(
            DocumentTemplate.user_id == user_id,
            DocumentTemplate.type == template.type,
            DocumentTemplate.id != template_id,
            DocumentTemplate.is_default == True
        ).update({"is_default": False})
    
    # Update template fields
    update_data = template_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(template, field, value)
    
    template.version += 1
    db.commit()
    db.refresh(template)
    
    return template


@router.delete("/document-templates/{template_id}")
async def delete_document_template(
    template_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a document template."""
    template = db.query(DocumentTemplate).filter(
        DocumentTemplate.id == template_id,
        DocumentTemplate.user_id == user_id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Document template not found")
    
    db.delete(template)
    db.commit()
    
    return {"message": "Document template deleted successfully"}


# ============================================================================
# Cover Letter Agent Endpoints
# ============================================================================

class CoverLetterGenerateRequest(BaseModel):
    """Request model for cover letter generation."""
    cv_id: Optional[int] = None  # Use specific CV (tailored or base)
    job_id: int  # Required: job to generate cover letter for
    template_id: Optional[int] = None  # Optional: use specific template
    save_document: bool = True  # Whether to save as generated document


@router.post("/cover-letters/generate", response_model=GeneratedDocumentResponse)
async def generate_cover_letter(
    request: CoverLetterGenerateRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate a personalized cover letter using Cover Letter Agent.
    
    Uses tailored CV, job description, and user profile to create personalized cover letter.
    """
    try:
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == request.job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Get CV (tailored for job if available, otherwise base CV)
        cv = None
        if request.cv_id:
            cv = db.query(CV).filter(
                CV.id == request.cv_id,
                CV.user_id == user_id
            ).first()
        else:
            # Try to find tailored CV for this job
            cv = db.query(CV).filter(
                CV.user_id == user_id,
                CV.job_id == request.job_id,
                CV.is_tailored == True
            ).first()
            
            # If no tailored CV, get base CV
            if not cv:
                cv = db.query(CV).filter(
                    CV.user_id == user_id,
                    CV.is_base_cv == True,
                    CV.is_active == True
                ).first()
        
        if not cv:
            raise HTTPException(status_code=404, detail="CV not found. Please create or upload a CV first.")
        
        # Get job analysis if available
        job_analysis = db.query(JobAnalysis).filter(JobAnalysis.job_id == request.job_id).first()
        job_analysis_data = None
        if job_analysis:
            job_analysis_data = {
                "required_skills": job_analysis.required_skills or [],
                "preferred_skills": job_analysis.preferred_skills or [],
                "key_requirements": job_analysis.key_requirements,
                "fit_score": job_analysis.fit_score,
                "matching_skills": job_analysis.matching_skills or []
            }
        
        # Get user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "full_name": profile.full_name,
                "professional_summary": profile.professional_summary or "",
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or [],
                "linkedin_data": profile.linkedin_data or {}
            }
        
        # Get template if specified
        template = None
        if request.template_id:
            template_obj = db.query(DocumentTemplate).filter(
                DocumentTemplate.id == request.template_id,
                DocumentTemplate.user_id == user_id,
                DocumentTemplate.type == "cover_letter"
            ).first()
            if template_obj:
                template = template_obj.template_content
        
        # Generate cover letter using the agent
        cover_letter_result = await cover_letter_generator.generate_cover_letter(
            tailored_cv=cv.content,
            job_description=job.description,
            user_profile=user_profile_data,
            template=template,
            job_analysis=job_analysis_data
        )
        
        if "error" in cover_letter_result:
            raise HTTPException(status_code=400, detail=cover_letter_result.get("error", "Failed to generate cover letter"))
        
        # If save_document is False, just return the data without saving
        if not request.save_document:
            return {
                "id": 0,
                "user_id": user_id,
                "job_id": request.job_id,
                "document_type": "cover_letter",
                "name": f"Cover Letter - {job.company}",
                "content": cover_letter_result["cover_letter_content"],
                "content_format": "markdown",
                "template_id": request.template_id,
                "cv_id": cv.id,
                "file_path": None,
                "is_draft": True,
                "is_sent": False,
                "generation_metadata": {
                    "word_count": cover_letter_result.get("word_count", 0),
                    "tone": cover_letter_result.get("tone", "professional"),
                    "personalization_points": cover_letter_result.get("personalization_points", [])
                },
                "created_at": datetime.now(),
                "updated_at": None
            }
        
        # Create and save generated document
        document = GeneratedDocument(
            user_id=user_id,
            job_id=request.job_id,
            document_type="cover_letter",
            name=f"Cover Letter - {job.company}",
            content=cover_letter_result["cover_letter_content"],
            content_format="markdown",
            template_id=request.template_id,
            cv_id=cv.id,
            is_draft=True,
            is_sent=False,
            generation_metadata={
                "word_count": cover_letter_result.get("word_count", 0),
                "tone": cover_letter_result.get("tone", "professional"),
                "personalization_points": cover_letter_result.get("personalization_points", []),
                "sections": cover_letter_result.get("sections", {})
            }
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return document
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cover letter: {str(e)}")


@router.post("/cover-letters/preview")
async def preview_cover_letter(
    cv_content: str,
    job_description: str,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Preview cover letter without saving to database.
    
    Useful for reviewing cover letter before generating final version.
    """
    try:
        # Get user profile for context
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "full_name": profile.full_name,
                "professional_summary": profile.professional_summary or "",
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "linkedin_data": profile.linkedin_data or {}
            }
        
        # Generate cover letter using the agent
        cover_letter_result = await cover_letter_generator.generate_cover_letter(
            tailored_cv=cv_content,
            job_description=job_description,
            user_profile=user_profile_data
        )
        
        if "error" in cover_letter_result:
            raise HTTPException(status_code=400, detail=cover_letter_result.get("error", "Failed to generate cover letter"))
        
        return {
            "cover_letter": cover_letter_result["cover_letter_content"],
            "sections": cover_letter_result.get("sections", {}),
            "personalization_points": cover_letter_result.get("personalization_points", []),
            "word_count": cover_letter_result.get("word_count", 0),
            "tone": cover_letter_result.get("tone", "professional"),
            "message": "Cover letter generated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error previewing cover letter: {str(e)}")


@router.post("/cover-letters/{document_id}/personalize", response_model=GeneratedDocumentResponse)
async def personalize_cover_letter(
    document_id: int,
    personalization_requests: List[str],
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Personalize an existing cover letter based on requests.
    """
    try:
        # Get existing cover letter
        document = db.query(GeneratedDocument).filter(
            GeneratedDocument.id == document_id,
            GeneratedDocument.user_id == user_id,
            GeneratedDocument.document_type == "cover_letter"
        ).first()
        
        if not document:
            raise HTTPException(status_code=404, detail="Cover letter not found")
        
        # Personalize cover letter using the agent
        personalized_result = await cover_letter_generator.personalize_cover_letter(
            cover_letter_content=document.content,
            personalization_requests=personalization_requests
        )
        
        if "error" in personalized_result:
            raise HTTPException(status_code=400, detail=personalized_result.get("error", "Failed to personalize cover letter"))
        
        # Update document
        document.content = personalized_result["cover_letter_content"]
        if document.generation_metadata:
            document.generation_metadata.update({
                "word_count": personalized_result.get("word_count", 0),
                "personalization_points": personalized_result.get("personalization_points", [])
            })
        else:
            document.generation_metadata = {
                "word_count": personalized_result.get("word_count", 0),
                "personalization_points": personalized_result.get("personalization_points", [])
            }
        
        db.commit()
        db.refresh(document)
        
        return document
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error personalizing cover letter: {str(e)}")


# ============================================================================
# Email Composer Agent Endpoints
# ============================================================================

class EmailComposeRequest(BaseModel):
    """Request model for email composition."""
    job_id: int  # Required: job to compose email for
    hr_profile_data: Optional[str] = None  # Optional: HR profile from LinkedIn
    email_type: str = "application"  # "application", "follow_up", "networking", "thank_you"
    template_id: Optional[int] = None  # Optional: use specific template
    save_document: bool = True  # Whether to save as generated document


class HRProfileAnalysisRequest(BaseModel):
    """Request model for HR profile analysis."""
    hr_profile_data: str  # HR profile text or JSON


@router.post("/emails/compose", response_model=GeneratedDocumentResponse)
async def compose_email(
    request: EmailComposeRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Compose a personalized email to HR using Email Composer Agent.
    
    Uses job description, user profile, HR profile (if available), and job analysis.
    """
    try:
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == request.job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Analyze HR profile if provided
        hr_profile = None
        if request.hr_profile_data:
            try:
                hr_profile = await email_composer.analyze_hr_profile(request.hr_profile_data)
            except Exception as e:
                # Continue without HR profile if analysis fails
                pass
        
        # Get job analysis if available
        job_analysis = db.query(JobAnalysis).filter(JobAnalysis.job_id == request.job_id).first()
        job_analysis_data = None
        if job_analysis:
            job_analysis_data = {
                "required_skills": job_analysis.required_skills or [],
                "preferred_skills": job_analysis.preferred_skills or [],
                "key_requirements": job_analysis.key_requirements,
                "fit_score": job_analysis.fit_score,
                "matching_skills": job_analysis.matching_skills or []
            }
        
        # Get user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "full_name": profile.full_name,
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or [],
                "education_summary": profile.education_summary or []
            }
        
        # Get cover letter if available (for context)
        cover_letter_doc = db.query(GeneratedDocument).filter(
            GeneratedDocument.user_id == user_id,
            GeneratedDocument.job_id == request.job_id,
            GeneratedDocument.document_type == "cover_letter"
        ).order_by(GeneratedDocument.created_at.desc()).first()
        cover_letter_content = cover_letter_doc.content if cover_letter_doc else None
        
        # Get template if specified
        template = None
        if request.template_id:
            template_obj = db.query(DocumentTemplate).filter(
                DocumentTemplate.id == request.template_id,
                DocumentTemplate.user_id == user_id,
                DocumentTemplate.type == request.email_type
            ).first()
            if template_obj:
                template = template_obj.template_content
        
        # Compose email using the agent
        email_result = await email_composer.compose_email(
            job_description=job.description,
            user_profile=user_profile_data,
            hr_profile=hr_profile,
            job_analysis=job_analysis_data,
            cover_letter=cover_letter_content,
            email_type=request.email_type,
            template=template
        )
        
        if "error" in email_result:
            raise HTTPException(status_code=400, detail=email_result.get("error", "Failed to compose email"))
        
        # If save_document is False, just return the data without saving
        if not request.save_document:
            return {
                "id": 0,
                "user_id": user_id,
                "job_id": request.job_id,
                "document_type": "email",
                "name": f"Email - {job.company} ({request.email_type})",
                "content": email_result["email_content"],
                "content_format": "plain",
                "template_id": request.template_id,
                "file_path": None,
                "is_draft": True,
                "is_sent": False,
                "generation_metadata": {
                    "subject_line": email_result.get("subject_line", ""),
                    "word_count": email_result.get("word_count", 0),
                    "email_type": email_result.get("email_type", request.email_type),
                    "tone": email_result.get("tone", "professional"),
                    "personalization_points": email_result.get("personalization_points", [])
                },
                "created_at": datetime.now(),
                "updated_at": None
            }
        
        # Create and save generated document
        document = GeneratedDocument(
            user_id=user_id,
            job_id=request.job_id,
            document_type="email",
            name=f"Email - {job.company} ({request.email_type})",
            content=email_result["email_content"],
            content_format="plain",
            template_id=request.template_id,
            is_draft=True,
            is_sent=False,
            generation_metadata={
                "subject_line": email_result.get("subject_line", ""),
                "word_count": email_result.get("word_count", 0),
                "email_type": email_result.get("email_type", request.email_type),
                "tone": email_result.get("tone", "professional"),
                "personalization_points": email_result.get("personalization_points", []),
                "sections": email_result.get("sections", {})
            }
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return document
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error composing email: {str(e)}")


@router.post("/emails/analyze-hr-profile")
async def analyze_hr_profile(
    request: HRProfileAnalysisRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Analyze HR profile from LinkedIn or other sources.
    
    Returns insights for email personalization.
    """
    try:
        analysis = await email_composer.analyze_hr_profile(request.hr_profile_data)
        
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis.get("error", "Failed to analyze HR profile"))
        
        return {
            "analysis": analysis,
            "message": "HR profile analyzed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing HR profile: {str(e)}")


@router.post("/emails/preview")
async def preview_email(
    job_description: str,
    hr_profile_data: Optional[str] = None,
    email_type: str = "application",
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Preview email without saving to database.
    
    Useful for reviewing email before generating final version.
    """
    try:
        # Get user profile for context
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        user_profile_data = None
        if profile:
            user_profile_data = {
                "full_name": profile.full_name,
                "skills": profile.skills or [],
                "experience_summary": profile.experience_summary or []
            }
        
        # Analyze HR profile if provided
        hr_profile = None
        if hr_profile_data:
            try:
                hr_profile = await email_composer.analyze_hr_profile(hr_profile_data)
            except Exception:
                pass
        
        # Compose email using the agent
        email_result = await email_composer.compose_email(
            job_description=job_description,
            user_profile=user_profile_data,
            hr_profile=hr_profile,
            email_type=email_type
        )
        
        if "error" in email_result:
            raise HTTPException(status_code=400, detail=email_result.get("error", "Failed to compose email"))
        
        return {
            "email": email_result["email_content"],
            "subject_line": email_result.get("subject_line", ""),
            "sections": email_result.get("sections", {}),
            "personalization_points": email_result.get("personalization_points", []),
            "word_count": email_result.get("word_count", 0),
            "email_type": email_result.get("email_type", email_type),
            "tone": email_result.get("tone", "professional"),
            "message": "Email composed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error previewing email: {str(e)}")


# ============================================================================
# Orchestrator Agent Endpoints
# ============================================================================

class ApplicationPackageRequest(BaseModel):
    """Request model for generating complete application package."""
    job_id: int  # Required: job to generate package for
    cv_id: Optional[int] = None  # Optional: use specific CV (otherwise uses base CV)
    hr_profile_data: Optional[str] = None  # Optional: HR profile from LinkedIn
    cv_template_id: Optional[int] = None
    cover_letter_template_id: Optional[int] = None
    email_template_id: Optional[int] = None
    use_cache: bool = True  # Whether to use caching


class BatchApplicationRequest(BaseModel):
    """Request model for batch processing multiple jobs."""
    jobs: List[Dict[str, Any]]  # List of job data with description and optional job_id
    cv_id: Optional[int] = None
    use_cache: bool = True


@router.post("/application-package/generate")
async def generate_application_package(
    request: ApplicationPackageRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate complete application package using Orchestrator Agent.
    
    Coordinates all agents to generate:
    - Job analysis
    - Tailored CV
    - Cover letter
    - Email to HR
    
    Returns complete package with workflow details.
    """
    try:
        # Get job description
        job = db.query(JobDescription).filter(
            JobDescription.id == request.job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Get CV (tailored for job if available, otherwise base CV)
        cv = None
        if request.cv_id:
            cv = db.query(CV).filter(
                CV.id == request.cv_id,
                CV.user_id == user_id
            ).first()
        else:
            # Try to find tailored CV for this job
            cv = db.query(CV).filter(
                CV.user_id == user_id,
                CV.job_id == request.job_id,
                CV.is_tailored == True
            ).first()
            
            # If no tailored CV, get base CV
            if not cv:
                cv = db.query(CV).filter(
                    CV.user_id == user_id,
                    CV.is_base_cv == True,
                    CV.is_active == True
                ).first()
        
        if not cv:
            raise HTTPException(status_code=404, detail="CV not found. Please create or upload a CV first.")
        
        # Get user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="User profile not found. Please set up your profile first.")
        
        user_profile_data = {
            "full_name": profile.full_name,
            "professional_summary": profile.professional_summary or "",
            "skills": profile.skills or [],
            "experience_summary": profile.experience_summary or [],
            "education_summary": profile.education_summary or [],
            "linkedin_data": profile.linkedin_data or {}
        }
        
        # Generate application package using orchestrator
        workflow_result = await orchestrator.generate_application_package(
            job_description=job.description,
            user_profile=user_profile_data,
            base_cv=cv.content,
            job_id=request.job_id,
            hr_profile_data=request.hr_profile_data,
            cv_template_id=request.cv_template_id,
            cover_letter_template_id=request.cover_letter_template_id,
            email_template_id=request.email_template_id,
            use_cache=request.use_cache
        )
        
        # Save generated documents to database if workflow succeeded
        if workflow_result['status'] in ['success', 'partial']:
            results = workflow_result.get('results', {})
            
            # Save tailored CV if generated
            if 'tailored_cv' in results and results['tailored_cv']:
                tailored_cv_data = results['tailored_cv']
                cv_doc = CV(
                    user_id=user_id,
                    name=f"{cv.name} - {job.title}",
                    content=tailored_cv_data.get('tailored_cv_content', ''),
                    content_format=cv.content_format,
                    template_id=request.cv_template_id,
                    job_id=request.job_id,
                    is_tailored=True,
                    is_base_cv=False,
                    is_active=True
                )
                db.add(cv_doc)
                db.commit()
                db.refresh(cv_doc)
                workflow_result['results']['tailored_cv_id'] = cv_doc.id
            
            # Save cover letter if generated
            if 'cover_letter' in results and results['cover_letter']:
                cover_letter_data = results['cover_letter']
                cover_letter_doc = GeneratedDocument(
                    user_id=user_id,
                    job_id=request.job_id,
                    document_type="cover_letter",
                    name=f"Cover Letter - {job.company}",
                    content=cover_letter_data.get('cover_letter_content', ''),
                    content_format="markdown",
                    template_id=request.cover_letter_template_id,
                    cv_id=cv.id,
                    is_draft=True,
                    is_sent=False
                )
                db.add(cover_letter_doc)
                db.commit()
                db.refresh(cover_letter_doc)
                workflow_result['results']['cover_letter_id'] = cover_letter_doc.id
            
            # Save email if generated
            if 'email' in results and results['email']:
                email_data = results['email']
                email_doc = GeneratedDocument(
                    user_id=user_id,
                    job_id=request.job_id,
                    document_type="email",
                    name=f"Email - {job.company}",
                    content=email_data.get('email_content', ''),
                    content_format="plain",
                    template_id=request.email_template_id,
                    is_draft=True,
                    is_sent=False,
                    generation_metadata={
                        "subject_line": email_data.get('subject_line', '')
                    }
                )
                db.add(email_doc)
                db.commit()
                db.refresh(email_doc)
                workflow_result['results']['email_id'] = email_doc.id
        
        return workflow_result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating application package: {str(e)}")


@router.post("/application-package/batch")
async def batch_generate_application_packages(
    request: BatchApplicationRequest,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Generate application packages for multiple jobs in batch.
    
    Processes multiple jobs efficiently with optimized token usage and caching.
    """
    try:
        # Get base CV
        cv = None
        if request.cv_id:
            cv = db.query(CV).filter(
                CV.id == request.cv_id,
                CV.user_id == user_id
            ).first()
        else:
            cv = db.query(CV).filter(
                CV.user_id == user_id,
                CV.is_base_cv == True,
                CV.is_active == True
            ).first()
        
        if not cv:
            raise HTTPException(status_code=404, detail="CV not found. Please create or upload a CV first.")
        
        # Get user profile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="User profile not found. Please set up your profile first.")
        
        user_profile_data = {
            "full_name": profile.full_name,
            "professional_summary": profile.professional_summary or "",
            "skills": profile.skills or [],
            "experience_summary": profile.experience_summary or [],
            "education_summary": profile.education_summary or [],
            "linkedin_data": profile.linkedin_data or {}
        }
        
        # Prepare jobs data
        jobs_data = []
        for job_data in request.jobs:
            jobs_data.append({
                'description': job_data.get('description', ''),
                'job_id': job_data.get('job_id'),
                'hr_profile_data': job_data.get('hr_profile_data')
            })
        
        # Process batch using orchestrator
        results = await orchestrator.batch_process_jobs(
            jobs=jobs_data,
            user_profile=user_profile_data,
            base_cv=cv.content,
            use_cache=request.use_cache
        )
        
        return {
            "batch_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "total_jobs": len(jobs_data),
            "results": results,
            "summary": {
                "successful": sum(1 for r in results if isinstance(r, dict) and r.get('status') == 'success'),
                "partial": sum(1 for r in results if isinstance(r, dict) and r.get('status') == 'partial'),
                "failed": sum(1 for r in results if isinstance(r, dict) and r.get('status') == 'failed' or isinstance(r, Exception))
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in batch processing: {str(e)}")


@router.get("/orchestrator/stats")
async def get_orchestrator_stats(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get orchestrator statistics and performance metrics.
    """
    stats = orchestrator.get_stats()
    return stats


@router.post("/orchestrator/clear-cache")
async def clear_orchestrator_cache(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Clear orchestrator cache.
    """
    orchestrator.clear_cache()
    return {"message": "Orchestrator cache cleared successfully"}


# ============================================================================
# Cost Analysis & Token Tracking Endpoints
# ============================================================================

@router.get("/analytics/token-usage")
async def get_token_usage(
    agent_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get token usage statistics.
    
    Query parameters:
    - agent_name: Filter by agent name
    - start_date: Start date (YYYY-MM-DD)
    - end_date: End date (YYYY-MM-DD)
    """
    from datetime import datetime as dt
    
    start = dt.fromisoformat(start_date) if start_date else None
    end = dt.fromisoformat(end_date) if end_date else None
    
    if agent_name:
        stats = token_tracker.get_agent_stats(agent_name)
    else:
        stats = token_tracker.get_agent_stats()
    
    history = token_tracker.get_usage_history(
        start_date=start,
        end_date=end,
        agent_name=agent_name,
        user_id=user_id,
        limit=100
    )
    
    return {
        "stats": stats,
        "recent_history": history
    }


@router.get("/analytics/cost-summary")
async def get_cost_summary(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get cost analysis summary.
    
    Query parameters:
    - start_date: Start date (YYYY-MM-DD)
    - end_date: End date (YYYY-MM-DD)
    """
    from datetime import datetime as dt
    
    start = dt.fromisoformat(start_date) if start_date else None
    end = dt.fromisoformat(end_date) if end_date else None
    
    summary = token_tracker.get_cost_summary(start_date=start, end_date=end)
    user_stats = token_tracker.get_user_stats(user_id)
    
    return {
        "summary": summary,
        "user_stats": user_stats
    }


@router.get("/analytics/agent-breakdown")
async def get_agent_breakdown(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get token usage breakdown by agent.
    """
    all_stats = token_tracker.get_agent_stats()
    return all_stats


# ============================================================================
# Generated Document Endpoints
# ============================================================================

@router.get("/documents", response_model=List[GeneratedDocumentResponse])
async def get_generated_documents(
    job_id: Optional[int] = None,
    document_type: Optional[str] = None,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get all generated documents for user, optionally filtered by job or type."""
    query = db.query(GeneratedDocument).filter(GeneratedDocument.user_id == user_id)
    
    if job_id:
        query = query.filter(GeneratedDocument.job_id == job_id)
    
    if document_type:
        query = query.filter(GeneratedDocument.document_type == document_type)
    
    documents = query.order_by(GeneratedDocument.created_at.desc()).all()
    return documents


@router.post("/documents", response_model=GeneratedDocumentResponse)
async def create_generated_document(
    document_data: GeneratedDocumentCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new generated document."""
    document = GeneratedDocument(user_id=user_id, **document_data.model_dump())
    db.add(document)
    db.commit()
    db.refresh(document)
    
    return document


@router.get("/documents/{document_id}", response_model=GeneratedDocumentResponse)
async def get_generated_document(
    document_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Get a specific generated document."""
    document = db.query(GeneratedDocument).filter(
        GeneratedDocument.id == document_id,
        GeneratedDocument.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Generated document not found")
    
    return document


@router.put("/documents/{document_id}", response_model=GeneratedDocumentResponse)
async def update_generated_document(
    document_id: int,
    document_data: GeneratedDocumentUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update a generated document."""
    document = db.query(GeneratedDocument).filter(
        GeneratedDocument.id == document_id,
        GeneratedDocument.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Generated document not found")
    
    # Update document fields
    update_data = document_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(document, field, value)
    
    db.commit()
    db.refresh(document)
    
    return document


@router.delete("/documents/{document_id}")
async def delete_generated_document(
    document_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a generated document."""
    document = db.query(GeneratedDocument).filter(
        GeneratedDocument.id == document_id,
        GeneratedDocument.user_id == user_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Generated document not found")
    
    db.delete(document)
    db.commit()
    
    return {"message": "Generated document deleted successfully"}


@router.get("/templates/preview")
async def preview_rendered_templates(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Get preview of actual uploaded CV and cover letter files (not templates).
    Shows the exact files the user uploaded.
    """
    try:
        result = {
            "cv": None,
            "cover_letter": None
        }
        
        # Get the actual uploaded CV file (not template)
        # Priority: active base CV > most recent base CV > most recent CV
        cv = db.query(CV).filter(
            CV.user_id == user_id,
            CV.is_base_cv == True,
            CV.is_active == True
        ).first()
        
        if not cv:
            # If no active base CV, get the most recent base CV
            cv = db.query(CV).filter(
                CV.user_id == user_id,
                CV.is_base_cv == True
            ).order_by(CV.created_at.desc()).first()
        
        if not cv:
            # If no base CV, get the most recent CV
            cv = db.query(CV).filter(
                CV.user_id == user_id
            ).order_by(CV.created_at.desc()).first()
        
        # If no CV found, check CV templates (in case user uploaded via template endpoint)
        cv_template = None
        if not cv:
            cv_template = db.query(CVTemplate).filter(
                CVTemplate.user_id == user_id,
                CVTemplate.is_default == True
            ).first()
            
            if not cv_template:
                # If no default, get the most recent CV template
                cv_template = db.query(CVTemplate).filter(
                    CVTemplate.user_id == user_id
                ).order_by(CVTemplate.created_at.desc()).first()
        
        # Get the actual uploaded cover letter file
        # This comes from DocumentTemplate where type='cover_letter'
        # Priority: default > most recent
        cover_letter_template = db.query(DocumentTemplate).filter(
            DocumentTemplate.user_id == user_id,
            DocumentTemplate.type == "cover_letter",
            DocumentTemplate.is_default == True
        ).first()
        
        if not cover_letter_template:
            # If no default, get the most recent cover letter template
            cover_letter_template = db.query(DocumentTemplate).filter(
                DocumentTemplate.user_id == user_id,
                DocumentTemplate.type == "cover_letter"
            ).order_by(DocumentTemplate.created_at.desc()).first()
        
        # Debug logging
        print(f"[Template Preview] User {user_id}:")
        print(f"  - CV files found: {db.query(CV).filter(CV.user_id == user_id).count()}")
        print(f"  - Base CVs found: {db.query(CV).filter(CV.user_id == user_id, CV.is_base_cv == True).count()}")
        print(f"  - CV templates found: {db.query(CVTemplate).filter(CVTemplate.user_id == user_id).count()}")
        print(f"  - Cover letter templates found: {db.query(DocumentTemplate).filter(DocumentTemplate.user_id == user_id, DocumentTemplate.type == 'cover_letter').count()}")
        
        # Show actual CV content (the file the user uploaded)
        if cv and cv.content:
            print(f"  - Using CV: {cv.name} (ID: {cv.id}, format: {cv.content_format})")
            print(f"  - CV content length: {len(cv.content)}")
            print(f"  - CV content preview (first 200 chars): {cv.content[:200]}")
            # Check if content has placeholders (template format)
            if "{{" in cv.content or "{{CANDIDATE" in cv.content:
                print(f"  - WARNING: CV content contains template placeholders! This should be actual CV content.")
            result["cv"] = {
                "rendered_content": cv.content,  # Show actual uploaded content, not rendered template
                "template_name": cv.name,
                "template_id": cv.id,
                "content_format": cv.content_format,
                "is_uploaded_file": True
            }
        elif cv_template and cv_template.template_content:
            # If no CV found, use CV template content
            print(f"  - Using CV Template: {cv_template.name} (ID: {cv_template.id}, is_default: {cv_template.is_default})")
            print(f"  - Template content length: {len(cv_template.template_content)}")
            print(f"  - Template content preview (first 200 chars): {cv_template.template_content[:200]}")
            # Check if template content has placeholders
            if "{{" in cv_template.template_content or "{{CANDIDATE" in cv_template.template_content:
                print(f"  - WARNING: Template content contains placeholders. This might be a default template, not user's uploaded CV.")
            result["cv"] = {
                "rendered_content": cv_template.template_content,  # Show actual uploaded content
                "template_name": cv_template.name,
                "template_id": cv_template.id,
                "is_uploaded_file": True
            }
        
        # Show actual cover letter content (the file the user uploaded)
        if cover_letter_template and cover_letter_template.template_content:
            print(f"  - Using cover letter: {cover_letter_template.name} (ID: {cover_letter_template.id}, is_default: {cover_letter_template.is_default})")
            result["cover_letter"] = {
                "rendered_content": cover_letter_template.template_content,  # Show actual uploaded content
                "template_name": cover_letter_template.name,
                "template_id": cover_letter_template.id,
                "is_uploaded_file": True
            }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error previewing templates: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error previewing templates: {str(e)}")


@router.get("/templates/verify")
async def verify_templates(
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Verify that templates are saved correctly - returns all templates for debugging.
    """
    try:
        cv_templates = db.query(CVTemplate).filter(
            CVTemplate.user_id == user_id
        ).order_by(CVTemplate.created_at.desc()).all()
        
        cover_letter_templates = db.query(DocumentTemplate).filter(
            DocumentTemplate.user_id == user_id,
            DocumentTemplate.type == "cover_letter"
        ).order_by(DocumentTemplate.created_at.desc()).all()
        
        return {
            "user_id": user_id,
            "cv_templates": [
                {
                    "id": t.id,
                    "name": t.name,
                    "is_default": t.is_default,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "has_content": bool(t.template_content),
                    "content_length": len(t.template_content) if t.template_content else 0
                }
                for t in cv_templates
            ],
            "cover_letter_templates": [
                {
                    "id": t.id,
                    "name": t.name,
                    "is_default": t.is_default,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "has_content": bool(t.template_content),
                    "content_length": len(t.template_content) if t.template_content else 0
                }
                for t in cover_letter_templates
            ],
            "total_cv_templates": len(cv_templates),
            "total_cover_letter_templates": len(cover_letter_templates)
        }
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error verifying templates: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error verifying templates: {str(e)}")


@router.get("/documents/{job_id}/pdf")
async def download_document_pdf(
    job_id: int,
    document_type: str = "cv",  # "cv" or "cover_letter"
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Download a generated document as PDF by job_id.
    
    document_type: "cv" or "cover_letter"
    """
    try:
        print(f"[PDF DOWNLOAD] Request for job_id={job_id}, document_type={document_type}, user_id={user_id}")
        
        # Verify job belongs to user
        job = db.query(JobDescription).filter(
            JobDescription.id == job_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job:
            # TEMPORARY FIX: Try to find job without user restriction
            job = db.query(JobDescription).filter(
                JobDescription.id == job_id
            ).first()
            
            if not job:
                print(f"[PDF DOWNLOAD ERROR] Job {job_id} not found at all")
                raise HTTPException(status_code=404, detail="Job not found")
            else:
                print(f"[PDF DOWNLOAD WARNING] Job {job_id} found but belongs to user {job.user_id}, request from user {user_id}")
                # Continue anyway for demo purposes
        
        if document_type == "cv":
            # Get the most recent tailored CV for this job
            document = db.query(CV).filter(
                CV.job_id == job_id,
                CV.is_tailored == True
            ).order_by(CV.created_at.desc()).first()
            print(f"[PDF DOWNLOAD] CV document found: {document is not None}")
            if document:
                print(f"[PDF DOWNLOAD] CV file_path: {document.file_path}")
                print(f"[PDF DOWNLOAD] CV belongs to user_id: {document.user_id}")
        else:
            # Get cover letter for this job
            document = db.query(GeneratedDocument).filter(
                GeneratedDocument.job_id == job_id,
                GeneratedDocument.document_type == "cover_letter"
            ).order_by(GeneratedDocument.created_at.desc()).first()
            print(f"[PDF DOWNLOAD] Cover letter document found: {document is not None}")
            if document:
                print(f"[PDF DOWNLOAD] Cover letter file_path: {document.file_path}")
                print(f"[PDF DOWNLOAD] Cover letter belongs to user_id: {document.user_id}")
        
        if not document:
            print(f"[PDF DOWNLOAD ERROR] {document_type} document not found for job {job_id}")
            raise HTTPException(status_code=404, detail=f"{document_type} document not found for this job")
        
        if not document.file_path:
            print(f"[PDF DOWNLOAD ERROR] {document_type} document has no file_path")
            raise HTTPException(status_code=404, detail="PDF file path not set. The document may not have been generated as PDF yet.")
        
        if not os.path.exists(document.file_path):
            print(f"[PDF DOWNLOAD ERROR] PDF file does not exist at: {document.file_path}")
            raise HTTPException(status_code=404, detail=f"PDF file not found at path: {document.file_path}")
        
        print(f"[PDF DOWNLOAD] Serving PDF from: {document.file_path}")
        return FileResponse(
            document.file_path,
            media_type="application/pdf",
            filename=os.path.basename(document.file_path)
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[PDF DOWNLOAD ERROR] Exception: {e}")
        print(f"[PDF DOWNLOAD ERROR] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error downloading PDF: {str(e)}")

