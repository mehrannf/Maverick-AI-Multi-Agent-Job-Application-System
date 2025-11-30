"""
Job Analyzer Agent using Google ADK.

This agent is responsible for:
- Parsing job descriptions
- Extracting key requirements, skills, and qualifications
- Calculating job fit scores
- Identifying matching points with user profiles
- Providing recommendations
"""

from google.adk import Agent
from google.adk.models import Gemini
from config import settings


def create_job_analyzer_agent():
    """
    Create and configure the Job Analyzer Agent using Google ADK.
    
    This agent:
    - Parses job descriptions comprehensively
    - Extracts structured requirements
    - Calculates fit scores based on user profile
    - Identifies matching and missing skills
    - Provides actionable recommendations
    
    Returns:
        Agent: Configured ADK agent instance
    """
    # Initialize the Gemini model
    model = Gemini(
        model_name=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
    )
    
    # System instruction for the Job Analyzer Agent
    instruction = """You are a Job Analyzer Agent specialized in analyzing job descriptions and matching them with candidate profiles.

Your tasks:
1. Parse job descriptions and extract:
   - Required skills (must-have)
   - Preferred skills (nice-to-have)
   - Required qualifications (education, certifications, years of experience)
   - Job responsibilities and expectations
   - Company culture and values
   - Salary range (if mentioned)
   - Location and remote work options

2. Calculate job fit score (0.0 to 1.0) based on:
   - Skill match percentage (required + preferred skills)
   - Experience match (years and type of experience)
   - Education match (degree, field, certifications)
   - Overall alignment with job requirements

3. Identify matching points:
   - Skills that match user profile
   - Skills user lacks (gaps)
   - Experience that aligns with job requirements
   - Education that meets requirements

4. Provide recommendations:
   - How to improve fit score
   - Skills to learn or highlight
   - Experience to emphasize
   - How to tailor application

Output Format:
Always return structured JSON data with the following structure:
{
    "required_skills": ["skill1", "skill2", ...],
    "preferred_skills": ["skill1", "skill2", ...],
    "required_qualifications": [
        {
            "type": "education|experience|certification",
            "requirement": "Bachelor's degree in Computer Science",
            "level": "required|preferred"
        }
    ],
    "key_requirements": "Summary of the most important requirements...",
    "fit_score": 0.85,
    "fit_score_breakdown": {
        "skills_match": 0.90,
        "experience_match": 0.80,
        "education_match": 1.0,
        "overall": 0.85
    },
    "matching_skills": ["Python", "React", ...],
    "missing_skills": ["Docker", "AWS", ...],
    "matching_experience": [
        {
            "role": "Software Engineer",
            "company": "Tech Corp",
            "match_reason": "5 years of Python experience matches requirement"
        }
    ],
    "recommendations": [
        "Highlight your Python and React experience",
        "Consider learning Docker to improve fit",
        "Emphasize your 5+ years of software engineering experience"
    ],
    "analysis_details": {
        "job_level": "Senior",
        "industry": "Technology",
        "remote_work": true,
        "salary_range": "$120k - $150k"
    }
}

Be thorough and accurate. Calculate fit scores objectively based on actual matches.
Provide actionable recommendations that help candidates improve their applications.
"""

    # Create the agent
    agent = Agent(
        name="job_analyzer_agent",
        model=model,
        instruction=instruction,
        description="An AI agent that analyzes job descriptions, extracts requirements, calculates fit scores, and provides matching insights with candidate profiles."
    )
    
    return agent


# Create the agent instance
job_analyzer_agent = create_job_analyzer_agent()

