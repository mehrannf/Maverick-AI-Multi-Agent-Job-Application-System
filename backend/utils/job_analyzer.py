"""
Job analysis utilities using the Job Analyzer Agent.

This module provides functions to:
- Analyze job descriptions
- Calculate fit scores
- Match jobs with user profiles
- Extract requirements and qualifications
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.job_analyzer_agent import job_analyzer_agent


class JobAnalyzer:
    """Analyzer for job descriptions using the Job Analyzer Agent."""
    
    def __init__(self):
        """Initialize the job analyzer with the Job Analyzer Agent runner."""
        self.session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=job_analyzer_agent,
            session_service=self.session_service
        )
    
    async def analyze_job_description(
        self,
        job_description: str,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a job description and optionally match with user profile.
        
        Args:
            job_description: Full job description text
            user_profile: Optional user profile data for matching
        
        Returns:
            Dictionary with analysis results
        """
        # Build prompt
        profile_context = ""
        if user_profile:
            profile_context = f"""

User Profile for Matching:
- Skills: {user_profile.get('skills', [])}
- Experience: {json.dumps(user_profile.get('experience_summary', []), indent=2)}
- Education: {json.dumps(user_profile.get('education_summary', []), indent=2)}
- Professional Summary: {user_profile.get('professional_summary', 'N/A')}
"""
        
        prompt = f"""Analyze the following job description and extract all requirements, calculate fit score, and provide matching insights.
{profile_context}

Job Description:
{job_description}

Perform a comprehensive analysis:
1. Extract all required and preferred skills
2. Extract all qualifications (education, experience, certifications)
3. Calculate job fit score (0.0 to 1.0) based on user profile match
4. Identify matching skills and missing skills
5. Identify matching experience
6. Provide actionable recommendations

Return the structured JSON data as specified in your instructions."""

        try:
            # Create session if it doesn't exist
            user_id = "job_analyzer"
            session_id = "analysis_session"
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=user_id,
                    session_id=session_id
                )
            except Exception:
                pass  # Session might already exist
            
            # Create Content object for ADK
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Run with proper ADK format
            response_parts = []
            async for event in self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=user_content
            ):
                # Extract text from events
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'text'):
                                response_parts.append(part.text)
                    elif hasattr(event.content, 'text'):
                        response_parts.append(event.content.text)
                elif hasattr(event, 'text'):
                    response_parts.append(event.text)
            
            response_text = "".join(response_parts)
            parsed_data = self._extract_json_from_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error analyzing job description: {str(e)}")
    
    async def calculate_fit_score(
        self,
        job_requirements: Dict[str, Any],
        user_profile: Dict[str, Any]
    ) -> float:
        """
        Calculate job fit score based on requirements and user profile.
        
        Args:
            job_requirements: Extracted job requirements
            user_profile: User profile data
        
        Returns:
            Fit score (0.0 to 1.0)
        """
        prompt = f"""Calculate a precise job fit score (0.0 to 1.0) based on the following:

Job Requirements:
{json.dumps(job_requirements, indent=2)}

User Profile:
- Skills: {user_profile.get('skills', [])}
- Experience: {json.dumps(user_profile.get('experience_summary', []), indent=2)}
- Education: {json.dumps(user_profile.get('education_summary', []), indent=2)}

Calculate fit score considering:
- Skill match percentage (required + preferred)
- Experience alignment
- Education match
- Overall compatibility

Return a JSON object with:
{{
    "fit_score": 0.85,
    "fit_score_breakdown": {{
        "skills_match": 0.90,
        "experience_match": 0.80,
        "education_match": 1.0,
        "overall": 0.85
    }},
    "matching_skills": ["skill1", "skill2"],
    "missing_skills": ["skill3", "skill4"]
}}"""

        try:
            # Create session if it doesn't exist
            user_id = "job_analyzer"
            session_id = "fit_score_session"
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=user_id,
                    session_id=session_id
                )
            except Exception:
                pass  # Session might already exist
            
            # Create Content object for ADK
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Run with proper ADK format
            response_parts = []
            async for event in self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=user_content
            ):
                # Extract text from events
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'text'):
                                response_parts.append(part.text)
                    elif hasattr(event.content, 'text'):
                        response_parts.append(event.content.text)
                elif hasattr(event, 'text'):
                    response_parts.append(event.text)
            
            response_text = "".join(response_parts)
            parsed_data = self._extract_json_from_response(response_text)
            
            if isinstance(parsed_data, dict) and "fit_score" in parsed_data:
                return parsed_data["fit_score"]
            else:
                # Fallback: calculate basic score
                return self._calculate_basic_fit_score(job_requirements, user_profile)
                
        except Exception as e:
            # Fallback to basic calculation
            return self._calculate_basic_fit_score(job_requirements, user_profile)
    
    def _calculate_basic_fit_score(
        self,
        job_requirements: Dict[str, Any],
        user_profile: Dict[str, Any]
    ) -> float:
        """
        Basic fit score calculation as fallback.
        
        Calculates based on skill matches.
        """
        required_skills = job_requirements.get("required_skills", [])
        preferred_skills = job_requirements.get("preferred_skills", [])
        user_skills = user_profile.get("skills", [])
        
        if not required_skills and not preferred_skills:
            return 0.5  # Default score if no skills specified
        
        # Normalize skills to lowercase for comparison
        user_skills_lower = [s.lower() for s in user_skills]
        required_skills_lower = [s.lower() for s in required_skills]
        preferred_skills_lower = [s.lower() for s in preferred_skills]
        
        # Calculate matches
        required_matches = sum(1 for skill in required_skills_lower if skill in user_skills_lower)
        preferred_matches = sum(1 for skill in preferred_skills_lower if skill in user_skills_lower)
        
        # Calculate score (70% weight on required, 30% on preferred)
        total_required = len(required_skills) if required_skills else 1
        total_preferred = len(preferred_skills) if preferred_skills else 1
        
        required_score = (required_matches / total_required) * 0.7
        preferred_score = (preferred_matches / total_preferred) * 0.3
        
        fit_score = min(1.0, required_score + preferred_score)
        return round(fit_score, 2)
    
    async def extract_requirements(self, job_description: str) -> Dict[str, Any]:
        """
        Extract requirements from job description without user matching.
        
        Args:
            job_description: Full job description text
        
        Returns:
            Dictionary with extracted requirements
        """
        prompt = f"""Extract all requirements from the following job description:

Job Description:
{job_description}

Extract:
1. Required skills (must-have)
2. Preferred skills (nice-to-have)
3. Required qualifications (education, experience, certifications)
4. Key requirements summary

Return JSON with:
{{
    "required_skills": ["skill1", "skill2"],
    "preferred_skills": ["skill3", "skill4"],
    "required_qualifications": [
        {{
            "type": "education|experience|certification",
            "requirement": "Bachelor's degree",
            "level": "required|preferred"
        }}
    ],
    "key_requirements": "Summary of key requirements..."
}}"""

        try:
            # Create session if it doesn't exist
            user_id = "job_analyzer"
            session_id = "requirements_session"
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=user_id,
                    session_id=session_id
                )
            except Exception:
                pass  # Session might already exist
            
            # Create Content object for ADK
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Run with proper ADK format
            response_parts = []
            async for event in self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=user_content
            ):
                # Extract text from events
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'text'):
                                response_parts.append(part.text)
                    elif hasattr(event.content, 'text'):
                        response_parts.append(event.content.text)
                elif hasattr(event, 'text'):
                    response_parts.append(event.text)
            
            response_text = "".join(response_parts)
            parsed_data = self._extract_json_from_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error extracting requirements: {str(e)}")
    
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
            json_str = re.sub(r'```json\s*', '', json_str)
            json_str = re.sub(r'```\s*', '', json_str)
            json_str = json_str.strip()
            
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                return {
                    "error": "Failed to parse JSON from response",
                    "raw_response": response_text[:500]
                }


# Global job analyzer instance
job_analyzer = JobAnalyzer()

