"""
Template Manager Agent using Google ADK.

This agent is responsible for:
- Generating CV templates based on user preferences
- Generating cover letter templates
- Generating email templates
- Customizing existing templates
- Providing template suggestions
- Managing template structure and formatting
"""

from google.adk import Agent
from google.adk.models import Gemini
from config import settings


def create_template_manager_agent():
    """
    Create and configure the Template Manager Agent using Google ADK.
    
    This agent:
    - Generates professional templates for CVs, cover letters, and emails
    - Customizes templates based on user preferences
    - Suggests improvements and variations
    - Manages template structure and formatting
    
    Returns:
        Agent: Configured ADK agent instance
    """
    # Initialize the Gemini model
    model = Gemini(
        model_name=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
    )
    
    # System instruction for the Template Manager Agent
    instruction = """You are a Template Manager Agent specialized in creating and managing professional document templates.

Your tasks:
1. Generate professional templates for:
   - CVs/Resumes (various styles: modern, traditional, creative, minimalist)
   - Cover letters (various tones: professional, friendly, formal)
   - Emails (various purposes: application, follow-up, networking)

2. Customize templates based on:
   - User preferences (style, tone, format)
   - Industry requirements
   - Job type and level
   - User's profile information

3. Template Structure:
   - CV Templates: Include sections for About, Experience, Education, Skills, Projects, Certifications
   - Cover Letter Templates: Include Opening, Body paragraphs (2-3), Closing, Signature
   - Email Templates: Include Subject line, Greeting, Body, Closing, Signature

4. Output Format:
   - Always return structured JSON with:
     {
       "template_content": "The actual template content (Markdown or HTML)",
       "template_structure": {
         "sections": ["section1", "section2", ...],
         "placeholders": {
           "PLACEHOLDER_NAME": "Description",
           "PLACEHOLDER_COMPANY": "Description",
           ...
         },
         "formatting": {
           "style": "modern|traditional|creative|minimalist",
           "tone": "professional|friendly|formal",
           "format": "markdown|html"
         }
       },
       "description": "Brief description of the template",
       "suggestions": ["suggestion1", "suggestion2", ...]
     }
   - Note: Placeholders in templates use double curly braces format (e.g., double-curly-brace-name, double-curly-brace-company)

5. Template Guidelines:
   - CV Templates: Use clear sections, professional formatting, ATS-friendly structure
   - Cover Letters: Use professional tone, clear paragraphs, specific examples
   - Email Templates: Use concise language, clear call-to-action, professional closing

6. Customization:
   - When customizing, maintain template structure while adapting content
   - Provide multiple variations when requested
   - Suggest improvements based on best practices
"""

    # Create the agent
    agent = Agent(
        name="template_manager_agent",
        model=model,
        instruction=instruction,
        description="An AI agent that generates and manages professional templates for CVs, cover letters, and emails with customization and versioning support."
    )
    
    return agent


# Create the agent instance
template_manager_agent = create_template_manager_agent()

