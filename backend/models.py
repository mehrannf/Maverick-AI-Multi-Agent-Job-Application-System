"""
Database models for User, Session, Message, and Job Application System.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """User model."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)  # Nullable for OAuth users
    is_verified = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    cvs = relationship("CV", back_populates="user", cascade="all, delete-orphan")
    job_descriptions = relationship("JobDescription", back_populates="user", cascade="all, delete-orphan")


class Session(Base):
    """Chat session model."""
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=True)  # Auto-generated from first message
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan", order_by="Message.created_at")


class Message(Base):
    """Chat message model."""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    session = relationship("Session", back_populates="messages")


# ============================================================================
# Job Application System Models
# ============================================================================

class UserProfile(Base):
    """Extended user profile for job application system."""
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Personal Information
    first_name = Column(String, nullable=True)  # From onboarding step 1
    last_name = Column(String, nullable=True)  # From onboarding step 1
    full_name = Column(String, nullable=True)
    email = Column(String, nullable=True)  # Can be different from user email
    phone = Column(String, nullable=True)
    mobile_phone = Column(String, nullable=True)  # Alternative phone field
    date_of_birth = Column(String, nullable=True)  # Stored as string (DD/MM/YYYY)
    location = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    portfolio_url = Column(String, nullable=True)
    github_url = Column(String, nullable=True)
    preferred_language = Column(String, nullable=True)  # From onboarding step 1
    
    # Professional Summary / About
    professional_summary = Column(Text, nullable=True)  # About section
    about = Column(Text, nullable=True)  # Additional about text
    
    # Skills (stored as JSON array of objects with name and description)
    skills = Column(JSON, nullable=True)  # [{"name": "Python", "description": "..."}, ...]
    
    # Experience Summary (stored as JSON)
    experience_summary = Column(JSON, nullable=True)  # List of experience objects
    
    # Education Summary (stored as JSON)
    education_summary = Column(JSON, nullable=True)  # List of education objects
    
    # Projects (stored as JSON)
    projects = Column(JSON, nullable=True)  # List of project objects
    
    # Certifications (stored as Text)
    certifications = Column(Text, nullable=True)  # Text field for certifications
    
    # Preferences
    preferred_job_titles = Column(JSON, nullable=True)  # ["Software Engineer", "Full Stack Developer"]
    preferred_locations = Column(JSON, nullable=True)  # ["Remote", "San Francisco", ...]
    preferred_salary_range = Column(String, nullable=True)  # "$100k - $150k"
    
    # LinkedIn Data (parsed from LinkedIn)
    linkedin_data = Column(JSON, nullable=True)  # Full LinkedIn profile data
    
    # Settings
    auto_generate_cv = Column(Boolean, default=True, nullable=False)
    auto_generate_cover_letter = Column(Boolean, default=True, nullable=False)
    auto_generate_email = Column(Boolean, default=True, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="profile")


class CVTemplate(Base):
    """CV/Resume template storage."""
    __tablename__ = "cv_templates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    name = Column(String, nullable=False)  # "Modern Professional", "Creative", etc.
    description = Column(Text, nullable=True)
    
    # Template structure (stored as JSON)
    template_structure = Column(JSON, nullable=False)  # Sections, formatting, etc.
    
    # Template content (HTML/Markdown)
    template_content = Column(Text, nullable=False)  # The actual template
    
    # Template metadata
    is_default = Column(Boolean, default=False, nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)  # Can be shared
    
    version = Column(Integer, default=1, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class CV(Base):
    """CV/Resume storage with versioning."""
    __tablename__ = "cvs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # CV Information
    name = Column(String, nullable=False)  # "My CV", "Software Engineer CV", etc.
    version = Column(Integer, default=1, nullable=False)
    
    # CV Content
    content = Column(Text, nullable=False)  # Full CV content (HTML/Markdown/JSON)
    content_format = Column(String, default="markdown", nullable=False)  # "markdown", "html", "json"
    
    # Template used
    template_id = Column(Integer, ForeignKey("cv_templates.id", ondelete="SET NULL"), nullable=True)
    
    # Job-specific tailoring
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)
    is_tailored = Column(Boolean, default=False, nullable=False)  # Tailored for specific job
    
    # File storage path (if exported)
    file_path = Column(String, nullable=True)  # Path to PDF/DOCX file
    
    # Structure Analysis (deep analysis of CV formatting, style, sections)
    structure_analysis = Column(JSON, nullable=True)  # Deep structure analysis for perfect replication
    
    # Metadata
    is_active = Column(Boolean, default=True, nullable=False)  # Current active version
    is_base_cv = Column(Boolean, default=False, nullable=False)  # Base CV (not job-specific)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="cvs")
    template = relationship("CVTemplate")
    job = relationship("JobDescription", foreign_keys=[job_id])


class JobDescription(Base):
    """Job posting/description storage."""
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Job Information
    title = Column(String, nullable=False)  # "Senior Software Engineer"
    company = Column(String, nullable=False)
    location = Column(String, nullable=True)
    job_url = Column(String, nullable=True)  # Original job posting URL
    
    # Job Description
    description = Column(Text, nullable=False)  # Full job description text
    description_source = Column(String, nullable=True)  # "linkedin", "indeed", "manual", etc.
    
    # Parsed Data (stored as JSON)
    parsed_data = Column(JSON, nullable=True)  # Structured data from parsing
    
    # Application Status
    status = Column(String, default="new", nullable=False)  # "new", "analyzed", "applied", "rejected", "interview"
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="job_descriptions")
    analysis = relationship("JobAnalysis", back_populates="job", uselist=False, cascade="all, delete-orphan")
    generated_documents = relationship("GeneratedDocument", back_populates="job", cascade="all, delete-orphan")


class JobAnalysis(Base):
    """Analysis results for job descriptions."""
    __tablename__ = "job_analyses"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Analysis Results
    fit_score = Column(Float, nullable=True)  # 0.0 - 1.0 (job fit score)
    
    # Extracted Requirements
    required_skills = Column(JSON, nullable=True)  # ["Python", "React", ...]
    preferred_skills = Column(JSON, nullable=True)  # ["Docker", "AWS", ...]
    required_qualifications = Column(JSON, nullable=True)  # ["Bachelor's degree", "5+ years", ...]
    
    # Key Requirements Summary
    key_requirements = Column(Text, nullable=True)  # Summary of key requirements
    
    # Matching Points
    matching_skills = Column(JSON, nullable=True)  # Skills that match user profile
    missing_skills = Column(JSON, nullable=True)  # Skills user lacks
    matching_experience = Column(JSON, nullable=True)  # Experience that matches
    
    # Analysis Details (stored as JSON)
    analysis_details = Column(JSON, nullable=True)  # Full analysis data
    
    # Recommendations
    recommendations = Column(Text, nullable=True)  # AI-generated recommendations
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    job = relationship("JobDescription", back_populates="analysis")


class DocumentTemplate(Base):
    """Templates for cover letters and emails."""
    __tablename__ = "document_templates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Template Information
    name = Column(String, nullable=False)  # "Professional Cover Letter", "Follow-up Email", etc.
    type = Column(String, nullable=False)  # "cover_letter", "email", "follow_up_email"
    description = Column(Text, nullable=True)
    
    # Template Content
    template_content = Column(Text, nullable=False)  # The actual template
    
    # Template Structure (stored as JSON)
    template_structure = Column(JSON, nullable=True)  # Sections, placeholders, etc.
    
    # Settings
    is_default = Column(Boolean, default=False, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class GeneratedDocument(Base):
    """Generated documents (CVs, cover letters, emails)."""
    __tablename__ = "generated_documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=True)
    
    # Document Information
    document_type = Column(String, nullable=False)  # "cv", "cover_letter", "email"
    name = Column(String, nullable=False)  # "Cover Letter - Google", "Email - HR", etc.
    
    # Document Content
    content = Column(Text, nullable=False)  # Full document content
    content_format = Column(String, default="markdown", nullable=False)  # "markdown", "html", "plain"
    
    # Template used
    template_id = Column(Integer, ForeignKey("document_templates.id", ondelete="SET NULL"), nullable=True)
    
    # Related CV (if cover letter or email references a CV)
    cv_id = Column(Integer, ForeignKey("cvs.id", ondelete="SET NULL"), nullable=True)
    
    # File storage path (if exported)
    file_path = Column(String, nullable=True)  # Path to PDF/DOCX file
    
    # Metadata
    generation_metadata = Column(JSON, nullable=True)  # AI generation metadata (model, tokens, etc.)
    
    # Status
    is_draft = Column(Boolean, default=True, nullable=False)
    is_sent = Column(Boolean, default=False, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    job = relationship("JobDescription", back_populates="generated_documents")
    template = relationship("DocumentTemplate")
    cv = relationship("CV", foreign_keys=[cv_id])

