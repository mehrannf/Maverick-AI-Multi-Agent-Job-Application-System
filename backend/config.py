"""
Configuration management for the FastAPI backend with Google ADK.

This module handles all configuration including:
- System message for the AI agent (used in ADK agent instructions)
- API keys
- Server settings
- ADK-specific settings

The system message can be modified here to change the ADK agent's behavior.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Get the directory where this config file is located
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file in the same directory
env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    # Fallback: try loading from current directory
    load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Google Gemini API Key (required for ADK)
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    
    # System message for the AI agent
    # This defines the agent's personality and behavior
    # Used as instructions in the ADK Agent configuration
    SYSTEM_MESSAGE: str = os.getenv(
        "SYSTEM_MESSAGE",
        """You are a helpful AI assistant. 
Answer questions clearly and concisely. 
Be friendly and professional in your responses."""
    )
    
    # Gemini model name for ADK
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-pro")
    
    # JWT Secret Key (change in production!)
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production-min-32-chars")
    
    # Server configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # LinkedIn API configuration (optional)
    LINKEDIN_CLIENT_ID: str = os.getenv("LINKEDIN_CLIENT_ID", "")
    LINKEDIN_CLIENT_SECRET: str = os.getenv("LINKEDIN_CLIENT_SECRET", "")
    LINKEDIN_REDIRECT_URI: str = os.getenv("LINKEDIN_REDIRECT_URI", "")
    
    def __init__(self):
        """Validate required settings."""
        # Note: API key validation is done at runtime, not at import time
        # This allows the code to be imported without .env file (e.g., for GitHub)
        pass


# Global settings instance
# API key validation happens at runtime when the API is actually used
settings = Settings()
