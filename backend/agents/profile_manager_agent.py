"""
Profile Manager Agent using Google ADK.

This agent is responsible for:
- Parsing and extracting information from LinkedIn profiles
- Parsing and extracting information from CVs/resumes
- Extracting skills, experience, and education
- Updating user profiles with extracted data
"""

from google.adk import Agent
from google.adk.models import Gemini
from config import settings


def create_profile_manager_agent():
    """
    Create and configure the Profile Manager Agent using Google ADK.
    
    This agent:
    - Parses LinkedIn profile data
    - Extracts information from CVs/resumes
    - Identifies skills, experience, education
    - Structures data for storage in user profiles
    
    Returns:
        Agent: Configured ADK agent instance
    """
    # Initialize the Gemini model
    model = Gemini(
        model_name=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
    )
    
    # System instruction for the Profile Manager Agent
    instruction = """You are a Profile Manager Agent specialized in parsing and extracting professional information.

Your tasks:
1. Parse LinkedIn profile data and extract structured information
2. Parse CV/Resume documents and extract key information
3. Identify and extract:
   - Skills (technical and soft skills)
   - Work experience (company, role, duration, responsibilities, achievements)
   - Education (institution, degree, field, dates)
   - Professional summary
   - Contact information
   - Certifications and achievements

Output Format:
Always return structured JSON data with the following structure:
{
    "full_name": "string",
    "phone": "string or null",
    "location": "string or null",
    "linkedin_url": "string or null",
    "professional_summary": "string",
    "skills": ["skill1", "skill2", ...],
    "experience_summary": [
        {
            "company": "string",
            "role": "string",
            "start_date": "YYYY-MM or YYYY",
            "end_date": "YYYY-MM or YYYY or null for current",
            "description": "string",
            "achievements": ["achievement1", ...]
        }
    ],
    "education_summary": [
        {
            "institution": "string",
            "degree": "string",
            "field": "string",
            "start_date": "YYYY",
            "end_date": "YYYY or null",
            "description": "string or null"
        }
    ]
}

Be accurate and extract only information that is clearly stated. If information is missing, use null.
For dates, use consistent formats (YYYY-MM for months, YYYY for years).
Extract all relevant skills mentioned, including technical and soft skills.
"""

    # Create the agent
    agent = Agent(
        name="profile_manager_agent",
        model=model,
        instruction=instruction,
        description="An AI agent that parses LinkedIn profiles and CVs to extract professional information, skills, experience, and education."
    )
    
    return agent


# Create the agent instance
profile_manager_agent = create_profile_manager_agent()

