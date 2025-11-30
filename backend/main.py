"""
FastAPI Backend for Q&A Chat Application with Google ADK

This is a FastAPI application that uses Google Agent Development Kit (ADK):
1. Receives chat messages from the frontend
2. Processes them through an ADK agent
3. Returns the AI response via StreamingResponse
4. Saves chat history to database

Endpoints:
- POST /chat: Send a message and get AI response stream
- GET /api/sessions: List all chat sessions for user
- GET /api/sessions/{id}: Load specific chat session with messages
- POST /api/sessions: Create new chat session
- PUT /api/sessions/{id}: Update session title
- DELETE /api/sessions/{id}: Delete session
- GET /health: Health check endpoint
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.qa_agent import qa_agent
from config import settings
from database import get_db, init_db
from models import User, Session as DBSession, Message
from schemas import (
    ChatMessage, SessionResponse, SessionDetailResponse, 
    SessionCreate, SessionUpdate, MessageResponse
)
from auth import get_user_id_int
from auth_routes import router as auth_router
from oauth_routes import router as oauth_router
from job_application_routes import router as job_application_router
from linkedin_routes import router as linkedin_router
from jwt_auth import get_current_user, get_optional_user
from models import User as UserModel, UserProfile, CV, CVTemplate, JobDescription, GeneratedDocument, DocumentTemplate
from utils.job_detector import detect_job_description
from utils.orchestrator import orchestrator
from utils.pdf_utils import save_pdf_to_storage
import json
import base64
from datetime import datetime
import os

# Initialize database
init_db()

# Initialize FastAPI app
app = FastAPI(
    title="Maverick AI Chat API",
    description="AI-powered chat API with Google ADK and persistent storage",
    version="3.0.0"
)

# Configure CORS to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ADK Runner with the agent and session service
session_service = sessions.InMemorySessionService()
runner = Runner(
    app_name="agents",
    agent=qa_agent,
    session_service=session_service
)


# Include auth routes
app.include_router(auth_router)
app.include_router(oauth_router)
app.include_router(job_application_router)
app.include_router(linkedin_router)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Maverick AI Chat API",
        "agent": "qa_agent",
        "streaming": True,
        "multimodal": True,
        "database": "connected"
    }


@app.get("/api/sessions")
async def get_sessions(
    skip: int = 0,
    limit: int = 20,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """List chat sessions for the current user with pagination."""
    # Get total count
    total = db.query(DBSession).filter(DBSession.user_id == user_id).count()
    
    # Get paginated sessions
    sessions = db.query(DBSession).filter(DBSession.user_id == user_id).order_by(DBSession.updated_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for session in sessions:
        message_count = db.query(Message).filter(Message.session_id == session.id).count()
        session_dict = {
            "id": session.id,
            "user_id": session.user_id,
            "title": session.title,
            "created_at": session.created_at,
            "updated_at": session.updated_at,
            "message_count": message_count
        }
        result.append(session_dict)
    
    return {
        "sessions": result,
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": skip + limit < total
    }


@app.get("/api/sessions/{session_id}", response_model=SessionDetailResponse)
async def get_session(
    session_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Load specific chat session with messages."""
    session = db.query(DBSession).filter(
        DBSession.id == session_id,
        DBSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.query(Message).filter(Message.session_id == session_id).order_by(Message.created_at).all()
    
    message_count = len(messages)
    session_dict = {
        "id": session.id,
        "user_id": session.user_id,
        "title": session.title,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
        "message_count": message_count,
        "messages": [
            {
                "id": msg.id,
                "session_id": msg.session_id,
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at
            }
            for msg in messages
        ]
    }
    
    return session_dict


@app.post("/api/sessions", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Create a new chat session."""
    # Ensure user exists (for development, create if doesn't exist)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        # Create default user for development
        user = User(id=user_id, email=f"user{user_id}@example.com", name=f"User {user_id}")
        db.add(user)
        db.commit()
        db.refresh(user)
    
    db_session = DBSession(
        user_id=user_id,
        title=session_data.title or "New Chat"
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    
    return {
        "id": db_session.id,
        "user_id": db_session.user_id,
        "title": db_session.title,
        "created_at": db_session.created_at,
        "updated_at": db_session.updated_at,
        "message_count": 0
    }


@app.put("/api/sessions/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: int,
    session_data: SessionUpdate,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Update session title."""
    session = db.query(DBSession).filter(
        DBSession.id == session_id,
        DBSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.title = session_data.title
    session.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(session)
    
    message_count = db.query(Message).filter(Message.session_id == session_id).count()
    
    return {
        "id": session.id,
        "user_id": session.user_id,
        "title": session.title,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
        "message_count": message_count
    }


@app.delete("/api/sessions/{session_id}")
async def delete_session(
    session_id: int,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """Delete a session and all its messages."""
    session = db.query(DBSession).filter(
        DBSession.id == session_id,
        DBSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    
    return {"message": "Session deleted successfully"}


@app.post("/chat")
async def chat(
    message: ChatMessage,
    user_id: int = Depends(get_user_id_int),
    db: Session = Depends(get_db)
):
    """
    Chat endpoint that processes user messages through ADK agent and streams the response.
    Supports text and image inputs. Saves messages to database.
    """
    # Get or create session
    if message.session_id:
        db_session = db.query(DBSession).filter(
            DBSession.id == message.session_id,
            DBSession.user_id == user_id
        ).first()
        if not db_session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        # Create new session
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            user = User(id=user_id, email=f"user{user_id}@example.com", name=f"User {user_id}")
            db.add(user)
            db.commit()
            db.refresh(user)
        
        db_session = DBSession(user_id=user_id, title=None)
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
    
    # Save user message to database
    user_message = Message(
        session_id=db_session.id,
        role="user",
        content=message.message
    )
    db.add(user_message)
    db.commit()
    
    # Auto-generate title from first message if session has no title
    if not db_session.title and message.message:
        title = message.message[:50] + ("..." if len(message.message) > 50 else "")
        db_session.title = title
        db.commit()
    
    # Check if message contains a job description
    job_detection = detect_job_description(message.message)
    should_process_job = job_detection['is_job_description'] and job_detection['confidence'] >= 0.6
    
    async def generate_response():
        assistant_content = ""
        print(f"[DEBUG] generate_response started with user_id={user_id}")
        try:
            # Validate API key before processing
            if not settings.GOOGLE_API_KEY or settings.GOOGLE_API_KEY == "your_google_api_key_here" or settings.GOOGLE_API_KEY.strip() == "":
                error_msg = "API configuration error: Google API key is not set. Please configure GOOGLE_API_KEY in the .env file. Get your key from: https://makersuite.google.com/app/apikey"
                print(f"ERROR: {error_msg}")
                yield error_msg
                error_message = Message(
                    session_id=db_session.id,
                    role="assistant",
                    content=error_msg
                )
                db.add(error_message)
                db.commit()
                return
            
            # If job description detected, process it through the orchestrator
            if should_process_job:
                yield "🔍 I detected a job description! Let me analyze it and tailor your CV and cover letter...\n\n"
                assistant_content += "🔍 I detected a job description! Let me analyze it and tailor your CV and cover letter...\n\n"
                
                try:
                    # Get user profile
                    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
                    if not profile:
                        yield "❌ Please complete your profile first in the onboarding section.\n"
                        assistant_content += "❌ Please complete your profile first in the onboarding section.\n"
                    else:
                        # Get base CV - check both CV table and CVTemplate table
                        base_cv = db.query(CV).filter(
                            CV.user_id == user_id,
                            CV.is_base_cv == True,
                            CV.is_active == True
                        ).first()
                        
                        base_cv_content = None
                        base_cv_format = "text"
                        base_cv_name = None
                        
                        if base_cv:
                            base_cv_content = base_cv.content
                            base_cv_format = base_cv.content_format or "text"
                            base_cv_name = base_cv.name
                        else:
                            # Check CV templates (uploaded via template endpoint)
                            cv_template = db.query(CVTemplate).filter(
                                CVTemplate.user_id == user_id,
                                CVTemplate.is_default == True
                            ).first()
                            
                            if not cv_template:
                                cv_template = db.query(CVTemplate).filter(
                                    CVTemplate.user_id == user_id
                                ).order_by(CVTemplate.created_at.desc()).first()
                            
                            if cv_template:
                                base_cv_content = cv_template.template_content
                                base_cv_format = "text"  # Templates are stored as text
                                base_cv_name = cv_template.name
                        
                        if not base_cv_content:
                            yield "❌ Please upload your CV template first in the profile section.\n"
                            assistant_content += "❌ Please upload your CV template first in the profile section.\n"
                        else:
                            # Create job description entry
                            print(f"[DEBUG] Creating JobDescription with user_id={user_id}")
                            extracted = job_detection['extracted_info']
                            job = JobDescription(
                                user_id=user_id,
                                title=extracted.get('title', 'Job from Chat'),
                                company=extracted.get('company', 'Unknown Company'),
                                description=message.message,
                                description_source="chat",
                                status="new"
                            )
                            db.add(job)
                            db.commit()
                            db.refresh(job)
                            print(f"[DEBUG] Created job {job.id} with user_id={job.user_id}")
                            
                            yield f"✅ Job saved: {job.title} at {job.company}\n"
                            yield "📊 Analyzing job requirements...\n"
                            assistant_content += f"✅ Job saved: {job.title} at {job.company}\n📊 Analyzing job requirements...\n"
                            
                            # Get base cover letter template (required)
                            base_cover_letter_template = db.query(DocumentTemplate).filter(
                                DocumentTemplate.user_id == user_id,
                                DocumentTemplate.type == "cover_letter",
                                DocumentTemplate.is_default == True
                            ).first()
                            
                            if not base_cover_letter_template:
                                # Get most recent cover letter template
                                base_cover_letter_template = db.query(DocumentTemplate).filter(
                                    DocumentTemplate.user_id == user_id,
                                    DocumentTemplate.type == "cover_letter"
                                ).order_by(DocumentTemplate.created_at.desc()).first()
                            
                            if not base_cover_letter_template:
                                yield "❌ Please upload your cover letter template first in the profile section.\n"
                                assistant_content += "❌ Please upload your cover letter template first in the profile section.\n"
                            else:
                                base_cover_letter = base_cover_letter_template.template_content
                                base_cover_letter_format = "text"
                                # Try to determine format from structure
                                if base_cover_letter_template.template_structure:
                                    structure = base_cover_letter_template.template_structure
                                    if isinstance(structure, dict):
                                        base_cover_letter_format = structure.get("format", "text")
                                
                                # Debug logging
                                print(f"[MAIN] Base CV content length: {len(base_cv_content) if base_cv_content else 0}")
                                print(f"[MAIN] Base cover letter content length: {len(base_cover_letter) if base_cover_letter else 0}")
                                print(f"[MAIN] Base cover letter format: {base_cover_letter_format}")
                            
                                # Prepare user profile data
                                user_profile_data = {
                                    "full_name": profile.full_name or f"{profile.first_name} {profile.last_name}".strip(),
                                    "professional_summary": profile.professional_summary or profile.about or "",
                                    "skills": profile.skills or [],
                                    "experience_summary": profile.experience_summary or [],
                                    "education_summary": profile.education_summary or [],
                                    "linkedin_data": profile.linkedin_data or {}
                                }
                                
                                # Generate application package using orchestrator (CV and cover letter only, no email)
                                yield "📋 Analyzing CV and cover letter structure...\n"
                                yield "✏️ Tailoring your CV to match the job...\n"
                                yield "📝 Generating personalized cover letter...\n"
                                assistant_content += "📋 Analyzing CV and cover letter structure...\n✏️ Tailoring your CV to match the job...\n📝 Generating personalized cover letter...\n"
                                
                                print(f"[MAIN] Calling orchestrator.generate_application_package...")
                                print(f"[MAIN] - base_cv length: {len(base_cv_content) if base_cv_content else 0}")
                                print(f"[MAIN] - base_cover_letter length: {len(base_cover_letter) if base_cover_letter else 0}")
                                
                                workflow_result = await orchestrator.generate_application_package(
                                    job_description=message.message,
                                    user_profile=user_profile_data,
                                    base_cv=base_cv_content,
                                    base_cv_format=base_cv_format,
                                    base_cover_letter=base_cover_letter,
                                    base_cover_letter_format=base_cover_letter_format,
                                    job_id=job.id,
                                    use_cache=True
                                )
                                
                                print(f"[MAIN] Workflow result status: {workflow_result.get('status')}")
                                print(f"[MAIN] Workflow errors: {workflow_result.get('errors', [])}")
                            
                            if workflow_result.get('status') == 'success':
                                results = workflow_result.get('results', {})
                                
                                yield "\n✅ **Application Package Generated Successfully!**\n\n"
                                assistant_content += "\n✅ **Application Package Generated Successfully!**\n\n"
                                
                                # Save generated documents and create PDFs
                                cv_pdf_url = None
                                cover_letter_pdf_url = None
                                
                                if 'tailored_cv' in results and results['tailored_cv']:
                                    cv_data = results['tailored_cv']
                                    cv_content = cv_data.get('tailored_cv_content', '')
                                    
                                    # Generate PDF
                                    try:
                                        print(f"[PDF] Generating CV PDF for job {job.id}...")
                                        pdf_filename = f"CV-{job.company}-{job.title}".replace(' ', '_').replace('/', '_')
                                        print(f"[PDF] PDF filename: {pdf_filename}")
                                        pdf_path = save_pdf_to_storage(
                                            content=cv_content,
                                            filename=pdf_filename,
                                            user_id=user_id,
                                            format_type=base_cv_format or "text"
                                        )
                                        print(f"[PDF] CV PDF saved to: {pdf_path}")
                                        print(f"[PDF] PDF exists: {os.path.exists(pdf_path) if pdf_path else False}")
                                        
                                        # Create download URL
                                        cv_pdf_url = f"/api/job-application/documents/{job.id}/pdf?document_type=cv"
                                        print(f"[PDF] CV download URL: {cv_pdf_url}")
                                        
                                    except Exception as e:
                                        import traceback
                                        print(f"[PDF ERROR] Error generating CV PDF: {e}")
                                        print(f"[PDF ERROR] Traceback: {traceback.format_exc()}")
                                        pdf_path = None
                                    
                                    # Save tailored CV
                                    if base_cv:
                                        tailored_cv = CV(
                                            user_id=user_id,
                                            name=f"{base_cv_name} - {job.title}",
                                            content=cv_content,
                                            content_format=base_cv_format,
                                            template_id=base_cv.template_id if base_cv else None,
                                            job_id=job.id,
                                            is_tailored=True,
                                            is_base_cv=False,
                                            is_active=True,
                                            file_path=pdf_path
                                        )
                                    else:
                                        # Create new CV record from template
                                        tailored_cv = CV(
                                            user_id=user_id,
                                            name=f"{base_cv_name} - {job.title}",
                                            content=cv_content,
                                            content_format=base_cv_format,
                                            job_id=job.id,
                                            is_tailored=True,
                                            is_base_cv=False,
                                            is_active=True,
                                            file_path=pdf_path
                                        )
                                    db.add(tailored_cv)
                                    db.commit()
                                    
                                    yield "✅ Tailored CV created!\n"
                                    if cv_pdf_url:
                                        yield f"📄 **Download your tailored CV:** [Click here to download PDF]({cv_pdf_url})\n\n"
                                    assistant_content += "✅ Tailored CV created!\n"
                                    if cv_pdf_url:
                                        assistant_content += f"📄 **Download your tailored CV:** [Click here to download PDF]({cv_pdf_url})\n\n"
                                
                                if 'cover_letter' in results and results['cover_letter']:
                                    cover_letter_data = results['cover_letter']
                                    cover_letter_content = cover_letter_data.get('cover_letter_content', '')
                                    
                                    # Generate PDF
                                    try:
                                        print(f"[PDF] Generating cover letter PDF for job {job.id}...")
                                        pdf_filename = f"CoverLetter-{job.company}-{job.title}".replace(' ', '_').replace('/', '_')
                                        print(f"[PDF] PDF filename: {pdf_filename}")
                                        pdf_path = save_pdf_to_storage(
                                            content=cover_letter_content,
                                            filename=pdf_filename,
                                            user_id=user_id,
                                            format_type="text"
                                        )
                                        print(f"[PDF] Cover letter PDF saved to: {pdf_path}")
                                        print(f"[PDF] PDF exists: {os.path.exists(pdf_path) if pdf_path else False}")
                                        
                                        # Create download URL
                                        cover_letter_pdf_url = f"/api/job-application/documents/{job.id}/pdf?document_type=cover_letter"
                                        print(f"[PDF] Cover letter download URL: {cover_letter_pdf_url}")
                                        
                                    except Exception as e:
                                        import traceback
                                        print(f"[PDF ERROR] Error generating cover letter PDF: {e}")
                                        print(f"[PDF ERROR] Traceback: {traceback.format_exc()}")
                                        pdf_path = None
                                    
                                    # Save cover letter
                                    cover_letter = GeneratedDocument(
                                        user_id=user_id,
                                        job_id=job.id,
                                        document_type="cover_letter",
                                        name=f"Cover Letter - {job.company}",
                                        content=cover_letter_content,
                                        content_format="text",
                                        cv_id=tailored_cv.id if 'tailored_cv' in locals() else None,
                                        is_draft=True,
                                        is_sent=False,
                                        file_path=pdf_path
                                    )
                                    db.add(cover_letter)
                                    db.commit()
                                    
                                    yield "✅ Personalized cover letter created!\n"
                                    if cover_letter_pdf_url:
                                        yield f"📄 **Download your cover letter:** [Click here to download PDF]({cover_letter_pdf_url})\n\n"
                                    assistant_content += "✅ Personalized cover letter created!\n"
                                    if cover_letter_pdf_url:
                                        assistant_content += f"📄 **Download your cover letter:** [Click here to download PDF]({cover_letter_pdf_url})\n\n"
                                
                                yield "\n🎉 **Your Application Documents Are Ready!**\n\n"
                                yield "📋 **Summary:**\n"
                                yield "- ✅ Tailored CV: Your original CV with small content adjustments for this job\n"
                                yield "- ✅ Personalized Cover Letter: Your original cover letter with placeholders filled and minor adjustments\n"
                                yield "- 📄 Both documents maintain your EXACT template structure and formatting\n"
                                yield "- ✏️ Only content was modified (5% changes) to match the job requirements\n\n"
                                assistant_content += "\n🎉 **Your Application Documents Are Ready!**\n\n"
                                assistant_content += "📋 **Summary:**\n"
                                assistant_content += "- ✅ Tailored CV: Your original CV with small content adjustments for this job\n"
                                assistant_content += "- ✅ Personalized Cover Letter: Your original cover letter with placeholders filled and minor adjustments\n"
                                assistant_content += "- 📄 Both documents maintain your EXACT template structure and formatting\n"
                                assistant_content += "- ✏️ Only content was modified (5% changes) to match the job requirements\n\n"
                                
                                # Show job analysis if available
                                if 'job_analysis' in results and results['job_analysis']:
                                    analysis = results['job_analysis']
                                    fit_score = analysis.get('fit_score', 0)
                                    yield f"\n📊 **Job Fit Score: {fit_score*100:.1f}%**\n"
                                    assistant_content += f"\n📊 **Job Fit Score: {fit_score*100:.1f}%**\n"
                                    
                                    if analysis.get('matching_skills'):
                                        yield f"✅ Matching Skills: {', '.join(analysis['matching_skills'][:5])}\n"
                                        assistant_content += f"✅ Matching Skills: {', '.join(analysis['matching_skills'][:5])}\n"
                                
                                yield "\n💡 You can view and download your tailored CV and cover letter from the Job Applications section in your dashboard.\n"
                                assistant_content += "\n💡 You can view and download your tailored CV and cover letter from the Job Applications section in your dashboard.\n"
                                
                            else:
                                # Show detailed error information
                                status = workflow_result.get('status', 'unknown')
                                errors = workflow_result.get('errors', [])
                                steps = workflow_result.get('steps', [])
                                
                                yield f"\n⚠️ **Generation completed with issues: {status}**\n\n"
                                assistant_content += f"\n⚠️ **Generation completed with issues: {status}**\n\n"
                                
                                # Show which steps failed
                                failed_steps = [s for s in steps if s.get('status') == 'failed']
                                if failed_steps:
                                    yield "❌ **Failed Steps:**\n"
                                    assistant_content += "❌ **Failed Steps:**\n"
                                    for step in failed_steps:
                                        step_name = step.get('step_name', 'unknown')
                                        error_msg = step.get('error', 'Unknown error')
                                        yield f"- {step_name}: {error_msg}\n"
                                        assistant_content += f"- {step_name}: {error_msg}\n"
                                
                                # Show general errors
                                if errors:
                                    yield "\n❌ **Errors:**\n"
                                    assistant_content += "\n❌ **Errors:**\n"
                                    for error in errors:
                                        yield f"- {error}\n"
                                        assistant_content += f"- {error}\n"
                                
                                # Log to console for debugging
                                print(f"\n[WORKFLOW ERROR] Status: {status}")
                                print(f"[WORKFLOW ERROR] Steps: {steps}")
                                print(f"[WORKFLOW ERROR] Errors: {errors}")
                                import traceback
                                traceback.print_exc()
                                
                except Exception as job_error:
                    import traceback
                    print(f"Error processing job description: {traceback.format_exc()}")
                    yield f"\n❌ Error processing job description: {str(job_error)}\n"
                    yield "You can still chat normally, and I'll help you with other questions.\n"
                    assistant_content += f"\n❌ Error processing job description: {str(job_error)}\nYou can still chat normally, and I'll help you with other questions.\n"
                
                # Continue with normal chat response
                yield "\n---\n\n"
                assistant_content += "\n---\n\n"
            
            parts = [types.Part(text=message.message)]
            
            # Handle image if present
            if message.image and message.mime_type:
                try:
                    image_bytes = base64.b64decode(message.image)
                    image_part = types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=message.mime_type
                    )
                    parts.append(image_part)
                except Exception as img_err:
                    print(f"Error processing image: {img_err}")
            
            # Create Content object
            user_content = types.Content(parts=parts)
            
            # Use database session ID for ADK session
            adk_user_id = str(user_id)
            adk_session_id = f"session_{db_session.id}"
            app_name = "agents"
            
            # Ensure ADK session exists
            try:
                await session_service.create_session(
                    app_name=app_name, 
                    user_id=adk_user_id, 
                    session_id=adk_session_id
                )
            except Exception:
                pass  # Session likely already exists
            
            # Run the message through the ADK Runner
            async for event in runner.run_async(
                user_id=adk_user_id,
                session_id=adk_session_id,
                new_message=user_content
            ):
                text_chunk = ""
                # Extract text from various event types
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'text'):
                                text_chunk += part.text
                    elif hasattr(event.content, 'text'):
                        text_chunk += event.content.text
                elif hasattr(event, 'text'):
                    text_chunk += event.text
                elif isinstance(event, str):
                    text_chunk += event
                
                if text_chunk:
                    assistant_content += text_chunk
                    yield text_chunk
            
            # Save assistant response to database
            if assistant_content:
                assistant_message = Message(
                    session_id=db_session.id,
                    role="assistant",
                    content=assistant_content
                )
                db.add(assistant_message)
                # Update session updated_at
                db_session.updated_at = datetime.utcnow()
                db.commit()

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"\n{'='*60}")
            print(f"CHAT ERROR:")
            print(f"{'='*60}")
            print(error_details)
            print(f"{'='*60}\n")
            
            # Provide user-friendly error message based on error type
            error_msg = "I apologize, but I encountered an error processing your request. "
            
            error_str = str(e).lower()
            if "api" in error_str or "key" in error_str or "authentication" in error_str:
                error_msg += "There's an issue with the API configuration. Please check the Google API key settings in the .env file."
            elif "timeout" in error_str:
                error_msg += "The request timed out. Please try again."
            elif "quota" in error_str or "limit" in error_str:
                error_msg += "API quota exceeded. Please try again later."
            elif "permission" in error_str or "forbidden" in error_str:
                error_msg += "Permission denied. Please check API key permissions."
            else:
                error_msg += f"Error: {str(e)[:100]}. Please try again or contact support."
            
            yield error_msg
            # Save error message
            error_message = Message(
                session_id=db_session.id,
                role="assistant",
                content=error_msg
            )
            db.add(error_message)
            db.commit()

    return StreamingResponse(
        generate_response(), 
        media_type="text/plain",
        headers={"X-Session-ID": str(db_session.id)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
