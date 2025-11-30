"""
CV tailoring utilities using the CV Tailoring Agent.

This module provides functions to:
- Analyze CV sections
- Tailor CVs for specific jobs
- Maintain CV structure
- Generate job-specific CV versions
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.cv_tailoring_agent import cv_tailoring_agent


class CVTailoring:
    """Tailor CVs for specific jobs using the CV Tailoring Agent."""
    
    def __init__(self):
        """Initialize the CV tailor with the CV Tailoring Agent runner."""
        self.session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=cv_tailoring_agent,
            session_service=self.session_service
        )
    
    async def tailor_cv_for_job(
        self,
        cv_content: str,
        job_description: str,
        job_requirements: Optional[Dict[str, Any]] = None,
        user_profile: Optional[Dict[str, Any]] = None,
        cv_structure_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Tailor a CV for a specific job while maintaining exact structure and format.
        
        Args:
            cv_content: Current CV content
            job_description: Full job description
            job_requirements: Optional extracted job requirements
            user_profile: Optional user profile data
            cv_structure_analysis: Optional CV structure analysis from analyzer
        
        Returns:
            Dictionary with tailored CV and analysis
        """
        # Build context
        requirements_context = ""
        if job_requirements:
            requirements_context = f"""
Job Requirements:
- Required Skills: {job_requirements.get('required_skills', [])}
- Preferred Skills: {job_requirements.get('preferred_skills', [])}
- Key Requirements: {job_requirements.get('key_requirements', 'N/A')}
"""
        
        profile_context = ""
        if user_profile:
            profile_context = f"""
User Profile:
- Skills: {user_profile.get('skills', [])}
- Experience: {json.dumps(user_profile.get('experience_summary', []), indent=2)}
"""
        
        structure_context = ""
        if cv_structure_analysis:
            structure_json = json.dumps(cv_structure_analysis, indent=2)
            structure_context = f"""

CRITICAL: CV Structure Analysis - You MUST maintain this EXACT structure and format:
{structure_json}

The structure analysis above shows:
- Exact section order that MUST be preserved
- Exact formatting patterns (headings, bullet points, spacing, alignment) that MUST be maintained
- Exact document style and tone that MUST be preserved
- Exact content patterns that MUST be followed

You MUST:
1. Keep the EXACT same section order
2. Use the EXACT same formatting for each section
3. Maintain the EXACT same style and tone
4. Make ONLY small content changes to tailor for the job
5. Do NOT change structure, format, or style
"""
        
        prompt = f"""CRITICAL INSTRUCTION: You are MODIFYING an existing CV, NOT creating a new one. Use the EXACT CV content below and make ONLY small, targeted content changes to tailor it for this specific job.

ORIGINAL CV (Use this EXACT content as your base - do NOT create new content):
{cv_content}

Job Description:
{job_description}
{requirements_context}
{profile_context}
{structure_context}

YOUR TASK - Make ONLY these small changes:
1. Keep ALL sections in EXACT same order
2. Keep ALL formatting EXACTLY the same (spacing, indentation, alignment, bullet styles)
3. Keep ALL existing content - only modify specific parts:
   - About/Summary section: Slightly adjust wording to emphasize job-relevant skills (keep same length, same style)
   - Experience bullet points: Slightly reword to highlight job-relevant achievements (keep same format, same number of bullets)
   - Skills section: Keep all skills, maybe reorder to put job-relevant ones first
   - Education: Keep EXACTLY the same
4. Add job-relevant keywords naturally into existing text (don't add new sections)
5. DO NOT add new sections, remove sections, or change structure
6. DO NOT change dates, company names, or factual information
7. The output should look almost identical to the input, with only subtle content adjustments

CRITICAL RULES:
- Output the COMPLETE CV with ALL original content
- Make ONLY small wording changes to tailor for the job
- Maintain EXACT structure, format, spacing, and style
- Keep all original information and sections
- The tailored CV should be 95% identical to the original, with only 5% content adjustments

Return the complete tailored CV content (not just changes) in the EXACT same format, plus a JSON summary with changes made."""

        try:
            # Create session if it doesn't exist
            user_id = "cv_tailor"
            session_id = "tailoring_session"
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
            
            # Extract tailored CV and summary
            result = self._extract_tailored_cv(response_text, cv_content)
            
            return result
            
        except Exception as e:
            raise Exception(f"Error tailoring CV: {str(e)}")
    
    async def analyze_cv_sections(self, cv_content: str) -> Dict[str, Any]:
        """
        Analyze CV sections and structure.
        
        Args:
            cv_content: CV content to analyze
        
        Returns:
            Dictionary with section analysis
        """
        prompt = f"""Analyze the following CV and identify all sections and their content.

CV Content:
{cv_content}

Identify:
1. All sections (About, Experience, Skills, Education, Projects, Certifications, etc.)
2. Content in each section
3. Structure and format
4. Key information in each section

Return JSON with:
{{
    "sections": [
        {{
            "name": "About",
            "content": "Section content...",
            "length": 150,
            "keywords": ["keyword1", "keyword2"]
        }}
    ],
    "structure": {{
        "format": "markdown|html|plain",
        "sections_count": 5,
        "total_length": 2000
    }},
    "analysis": {{
        "strengths": ["strength1", "strength2"],
        "improvements": ["improvement1", "improvement2"]
    }}
}}"""

        try:
            # Create session if it doesn't exist
            user_id = "cv_tailor"
            session_id = "cv_analysis_session"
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
            raise Exception(f"Error analyzing CV sections: {str(e)}")
    
    def _extract_tailored_cv(self, response_text: str, original_cv: str) -> Dict[str, Any]:
        """
        Extract tailored CV content and summary from agent response.
        
        Handles cases where CV content and JSON summary are mixed.
        """
        # Try to find JSON summary in code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            summary_json = json_match.group(1)
            # Remove JSON from response to get CV content
            cv_content = response_text.replace(f"```json\n{summary_json}\n```", "").strip()
            cv_content = cv_content.replace(f"```\n{summary_json}\n```", "").strip()
        else:
            # Try to find JSON object directly
            json_match = re.search(r'(\{[^{}]*"tailored_cv_content"[^{}]*\})', response_text, re.DOTALL)
            if json_match:
                summary_json = json_match.group(1)
                cv_content = response_text.replace(summary_json, "").strip()
            else:
                # Assume entire response is CV content
                cv_content = response_text.strip()
                summary_json = None
        
        # Parse summary if found
        summary = {}
        if summary_json:
            try:
                summary = json.loads(summary_json)
                # Extract CV content from summary if present
                if "tailored_cv_content" in summary:
                    cv_content = summary["tailored_cv_content"]
            except json.JSONDecodeError:
                pass
        
        # If no tailored content found, use original
        if not cv_content or len(cv_content) < 100:
            cv_content = original_cv
        
        return {
            "tailored_cv_content": cv_content,
            "changes_made": summary.get("changes_made", []),
            "keywords_added": summary.get("keywords_added", []),
            "sections_modified": summary.get("sections_modified", []),
            "ats_optimization": summary.get("ats_optimization", {})
        }
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from agent response text.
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
                json_str = response_text.strip()
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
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


# Global CV tailor instance
cv_tailoring = CVTailoring()

