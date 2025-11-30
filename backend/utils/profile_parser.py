"""
Profile parsing utilities for LinkedIn and CV parsing.

This module provides functions to:
- Parse LinkedIn profile data (text/HTML)
- Parse CV/Resume documents (text/PDF)
- Extract structured information using the Profile Manager Agent
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from agents.profile_manager_agent import profile_manager_agent


class ProfileParser:
    """Parser for LinkedIn profiles and CVs using the Profile Manager Agent."""
    
    def __init__(self):
        """Initialize the parser with the Profile Manager Agent runner."""
        session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=profile_manager_agent,
            session_service=session_service
        )
    
    async def parse_linkedin_profile(self, linkedin_data: str) -> Dict[str, Any]:
        """
        Parse LinkedIn profile data (text or HTML) and extract structured information.
        
        Args:
            linkedin_data: LinkedIn profile content (text, HTML, or JSON)
        
        Returns:
            Dictionary with parsed profile information
        """
        prompt = f"""Parse the following LinkedIn profile data and extract all professional information.

LinkedIn Profile Data:
{linkedin_data}

Extract and structure all available information including:
- Personal information (name, location, contact)
- Professional summary
- Skills (all mentioned skills)
- Work experience (all positions with details)
- Education (all degrees and certifications)

Return the structured JSON data as specified in your instructions."""

        try:
            # Run the agent to parse the profile
            response = await self.runner.run(prompt)
            
            # Extract text from response
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            # Try to extract JSON from the response
            parsed_data = self._extract_json_from_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error parsing LinkedIn profile: {str(e)}")
    
    async def parse_cv(self, cv_content: str, cv_format: str = "text") -> Dict[str, Any]:
        """
        Parse CV/Resume content and extract structured information.
        
        Args:
            cv_content: CV content (text, markdown, or HTML)
            cv_format: Format of the CV content ("text", "markdown", "html")
        
        Returns:
            Dictionary with parsed CV information
        """
        prompt = f"""Parse the following CV/Resume document and extract all professional information.

CV Content ({cv_format}):
{cv_content}

Extract and structure all available information including:
- Personal information (name, phone, location, email, LinkedIn, portfolio, GitHub)
- Professional summary/objective
- Skills (all mentioned skills - technical and soft)
- Work experience (all positions with company, role, dates, responsibilities, achievements)
- Education (all degrees, institutions, fields, dates)
- Certifications (if any)
- Projects (if any)

Return the structured JSON data as specified in your instructions."""

        try:
            # Run the agent to parse the CV
            response = await self.runner.run(prompt)
            
            # Extract text from response
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            # Try to extract JSON from the response
            parsed_data = self._extract_json_from_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error parsing CV: {str(e)}")
    
    async def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract skills from any text content.
        
        Args:
            text: Text content to extract skills from
        
        Returns:
            List of extracted skills
        """
        prompt = f"""Extract all skills mentioned in the following text. Return only a JSON array of skill names.

Text:
{text}

Return a JSON array like: ["Python", "React", "Project Management", ...]"""

        try:
            response = await self.runner.run(prompt)
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            # Extract JSON array
            skills = self._extract_json_from_response(response_text)
            
            if isinstance(skills, list):
                return skills
            elif isinstance(skills, dict) and "skills" in skills:
                return skills["skills"]
            else:
                return []
                
        except Exception as e:
            raise Exception(f"Error extracting skills: {str(e)}")
    
    async def extract_experience_from_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract work experience from text content.
        
        Args:
            text: Text content to extract experience from
        
        Returns:
            List of experience dictionaries
        """
        prompt = f"""Extract all work experience from the following text. Return structured experience data.

Text:
{text}

Return a JSON array of experience objects with: company, role, start_date, end_date, description, achievements."""

        try:
            response = await self.runner.run(prompt)
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            # Extract JSON
            experience = self._extract_json_from_response(response_text)
            
            if isinstance(experience, list):
                return experience
            elif isinstance(experience, dict) and "experience_summary" in experience:
                return experience["experience_summary"]
            else:
                return []
                
        except Exception as e:
            raise Exception(f"Error extracting experience: {str(e)}")
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from agent response text.
        
        Handles cases where JSON is wrapped in markdown code blocks or mixed with text.
        """
        # Try to find JSON in code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find JSON object/array directly
            json_match = re.search(r'(\{.*?\}|\[.*?\])', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Use the whole response as JSON
                json_str = response_text.strip()
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # If JSON parsing fails, try to clean and parse again
            # Remove markdown formatting
            json_str = re.sub(r'```json\s*', '', json_str)
            json_str = re.sub(r'```\s*', '', json_str)
            json_str = json_str.strip()
            
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                # Return a basic structure if parsing completely fails
                return {
                    "error": "Failed to parse JSON from response",
                    "raw_response": response_text[:500]  # First 500 chars
                }


# Global parser instance
profile_parser = ProfileParser()

