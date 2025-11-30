"""
Question-Answering Agent using Google ADK.

This agent is configured to answer user questions using Google Gemini models.
Uses the real Google ADK (Agent Development Kit).
"""

from google.adk import Agent
from google.adk.models import Gemini
from config import settings


def create_qa_agent():
    """
    Create and configure the Q&A agent using Google ADK.
    
    This agent:
    - Uses Gemini Pro model (configurable via GEMINI_MODEL env var)
    - Follows the system message instructions
    - Handles user questions and provides answers
    
    Returns:
        Agent: Configured ADK agent instance
    """
    # Initialize the Gemini model
    model = Gemini(
        model_name=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
    )
    
    # Create the agent with instruction
    # The instruction comes from SYSTEM_MESSAGE in config
    agent = Agent(
        name="qa_agent",
        model=model,
        instruction=settings.SYSTEM_MESSAGE,
        description="A helpful AI assistant that answers user questions clearly and concisely."
    )
    
    return agent


# Create the agent instance
qa_agent = create_qa_agent()

