"""
Pydantic schemas for API request/response models.
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class MessageBase(BaseModel):
    role: str
    content: str


class MessageCreate(MessageBase):
    pass


class MessageResponse(MessageBase):
    id: int
    session_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SessionBase(BaseModel):
    title: Optional[str] = None


class SessionCreate(SessionBase):
    pass


class SessionResponse(SessionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    message_count: Optional[int] = 0

    class Config:
        from_attributes = True


class SessionDetailResponse(SessionResponse):
    messages: List[MessageResponse] = []


class SessionUpdate(BaseModel):
    title: str


class ChatMessage(BaseModel):
    """Request model for chat messages."""
    message: str
    image: Optional[str] = None
    mime_type: Optional[str] = None
    session_id: Optional[int] = None  # If None, creates new session


# ============================================================================
# Job Application System Schemas
# ============================================================================

# User Profile Schemas
class UserProfileBase(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    mobile_phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    preferred_language: Optional[str] = None
    professional_summary: Optional[str] = None
    about: Optional[str] = None
    skills: Optional[List[Dict[str, Any]]] = None  # Changed to support name and description
    experience_summary: Optional[List[Dict[str, Any]]] = None
    education_summary: Optional[List[Dict[str, Any]]] = None
    projects: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[Any] = None  # Can be string (JSON) or list
    preferred_job_titles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_salary_range: Optional[str] = None
    auto_generate_cv: Optional[bool] = True
    auto_generate_cover_letter: Optional[bool] = True
    auto_generate_email: Optional[bool] = True


class UserProfileCreate(UserProfileBase):
    pass


class UserProfileUpdate(UserProfileBase):
    pass


class UserProfileResponse(UserProfileBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# CV Template Schemas
class CVTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    template_structure: Dict[str, Any]
    template_content: str
    is_default: Optional[bool] = False
    is_public: Optional[bool] = False


class CVTemplateCreate(CVTemplateBase):
    pass


class CVTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    template_structure: Optional[Dict[str, Any]] = None
    template_content: Optional[str] = None
    is_default: Optional[bool] = None
    is_public: Optional[bool] = None


class CVTemplateResponse(CVTemplateBase):
    id: int
    user_id: int
    version: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# CV Schemas
class CVBase(BaseModel):
    name: str
    content: str
    content_format: Optional[str] = "markdown"
    template_id: Optional[int] = None
    job_id: Optional[int] = None
    is_tailored: Optional[bool] = False
    is_base_cv: Optional[bool] = False


class CVCreate(CVBase):
    pass


class CVUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None
    content_format: Optional[str] = None
    is_active: Optional[bool] = None
    is_base_cv: Optional[bool] = None


class CVResponse(CVBase):
    id: int
    user_id: int
    version: int
    is_active: bool
    file_path: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Job Description Schemas
class JobDescriptionBase(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    job_url: Optional[str] = None
    description: str
    description_source: Optional[str] = None


class JobDescriptionCreate(JobDescriptionBase):
    pass


class JobDescriptionUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_url: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class JobDescriptionResponse(JobDescriptionBase):
    id: int
    user_id: int
    status: str
    parsed_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Job Analysis Schemas
class JobAnalysisBase(BaseModel):
    fit_score: Optional[float] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    required_qualifications: Optional[List[str]] = None
    key_requirements: Optional[str] = None
    matching_skills: Optional[List[str]] = None
    missing_skills: Optional[List[str]] = None
    matching_experience: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[str] = None
    analysis_details: Optional[Dict[str, Any]] = None


class JobAnalysisCreate(JobAnalysisBase):
    job_id: int


class JobAnalysisResponse(JobAnalysisBase):
    id: int
    job_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Document Template Schemas
class DocumentTemplateBase(BaseModel):
    name: str
    type: str  # "cover_letter", "email", "follow_up_email"
    description: Optional[str] = None
    template_content: str
    template_structure: Optional[Dict[str, Any]] = None
    is_default: Optional[bool] = False


class DocumentTemplateCreate(DocumentTemplateBase):
    pass


class DocumentTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    template_content: Optional[str] = None
    template_structure: Optional[Dict[str, Any]] = None
    is_default: Optional[bool] = None


class DocumentTemplateResponse(DocumentTemplateBase):
    id: int
    user_id: int
    version: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Generated Document Schemas
class GeneratedDocumentBase(BaseModel):
    document_type: str  # "cv", "cover_letter", "email"
    name: str
    content: str
    content_format: Optional[str] = "markdown"
    job_id: Optional[int] = None
    template_id: Optional[int] = None
    cv_id: Optional[int] = None


class GeneratedDocumentCreate(GeneratedDocumentBase):
    pass


class GeneratedDocumentUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None
    is_draft: Optional[bool] = None
    is_sent: Optional[bool] = None


class GeneratedDocumentResponse(GeneratedDocumentBase):
    id: int
    user_id: int
    file_path: Optional[str] = None
    is_draft: bool
    is_sent: bool
    generation_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

