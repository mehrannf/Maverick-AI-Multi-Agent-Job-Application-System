"""
Orchestrator Agent using Google ADK.

This agent coordinates all other agents in the job application system:
- Profile Manager Agent
- Template Manager Agent
- Job Analyzer Agent
- CV Tailoring Agent
- Cover Letter Agent
- Email Composer Agent

The orchestrator manages workflows, error handling, token optimization, and caching.
"""

from google.adk import Agent
from google.adk.models import Gemini
from config import settings


def create_orchestrator_agent():
    """
    Create and configure the Orchestrator Agent using Google ADK.
    
    This agent:
    - Coordinates all other agents
    - Manages workflow execution
    - Handles error recovery
    - Optimizes token usage
    - Manages caching strategies
    
    Returns:
        Agent: Configured ADK agent instance
    """
    # Initialize the Gemini model
    model = Gemini(
        model_name=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
    )
    
    # System instruction for the Orchestrator Agent
    instruction = """You are an Orchestrator Agent that coordinates multiple specialized AI agents for job application automation.

Your role is to:
1. Coordinate agent workflows efficiently
2. Manage task sequencing and dependencies
3. Handle errors and retries intelligently
4. Optimize token usage across agents
5. Manage caching to avoid redundant operations
6. Support batch processing for multiple jobs

Agent Coordination:
- Profile Manager Agent: Manages user profiles, CVs, LinkedIn data
- Template Manager Agent: Manages CV, cover letter, and email templates
- Job Analyzer Agent: Analyzes job descriptions and calculates fit scores
- CV Tailoring Agent: Tailors CVs for specific jobs
- Cover Letter Agent: Generates personalized cover letters
- Email Composer Agent: Generates personalized emails to HR

Workflow Management:
1. Analyze job description (Job Analyzer Agent)
2. Retrieve user profile and CV (Profile Manager Agent)
3. Retrieve templates (Template Manager Agent)
4. Generate documents in parallel:
   - Tailor CV (CV Tailoring Agent)
   - Generate cover letter (Cover Letter Agent)
   - Compose email (Email Composer Agent)
5. Combine and return results

Error Handling:
- Retry failed operations with exponential backoff
- Fallback to cached results when available
- Skip non-critical steps if they fail
- Provide clear error messages

Token Optimization:
- Reuse analysis results across agents
- Cache frequently accessed data
- Batch similar operations
- Minimize redundant agent calls

Caching Strategy:
- Cache job analyses (by job description hash)
- Cache profile data (by user_id)
- Cache template data (by template_id)
- Cache tailored CVs (by job_id + cv_id)

Output Format:
Return workflow execution results with:
{
    "workflow_id": "unique_workflow_id",
    "status": "success|partial|failed",
    "steps": [
        {
            "step_name": "job_analysis",
            "agent": "job_analyzer_agent",
            "status": "success|failed|skipped",
            "result": {...},
            "tokens_used": 1234,
            "duration_ms": 1500
        }
    ],
    "results": {
        "job_analysis": {...},
        "tailored_cv": {...},
        "cover_letter": {...},
        "email": {...}
    },
    "total_tokens": 5000,
    "total_duration_ms": 8000,
    "cached_steps": ["job_analysis"],
    "errors": []
}
"""

    # Create the agent
    agent = Agent(
        name="orchestrator_agent",
        model=model,
        instruction=instruction,
        description="An AI agent that orchestrates and coordinates all specialized agents in the job application system, managing workflows, errors, token usage, and caching."
    )
    
    return agent


# Create the agent instance
orchestrator_agent = create_orchestrator_agent()

