"""
Email composition utilities using the Email Composer Agent.

This module provides functions to:
- Generate personalized emails to HR
- Analyze HR profiles
- Include job-specific talking points
- Use email templates
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from agents.email_composer_agent import email_composer_agent


class EmailComposer:
    """Compose emails using the Email Composer Agent."""
    
    def __init__(self):
        """Initialize the email composer with the Email Composer Agent runner."""
        session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=email_composer_agent,
            session_service=session_service
        )
    
    async def analyze_hr_profile(self, hr_profile_data: str) -> Dict[str, Any]:
        """
        Analyze HR profile from LinkedIn or other sources.
        
        Args:
            hr_profile_data: HR profile text or JSON data
        
        Returns:
            Dictionary with HR profile analysis
        """
        prompt = f"""Analyze the following HR/recruiter profile and extract key insights for email personalization.

HR Profile Data:
{hr_profile_data}

Extract:
1. Name and title
2. Professional background
3. Communication style indicators
4. Interests and connections
5. Company role and responsibilities
6. Personalization opportunities

Return JSON with:
{{
    "name": "HR name",
    "title": "Job title",
    "background": "Professional background summary",
    "communication_style": "professional|friendly|formal",
    "interests": ["interest1", "interest2"],
    "personalization_opportunities": [
        "Shared connection opportunity",
        "Common interest",
        "Relevant background"
    ]
}}"""

        try:
            response = await self.runner.run(prompt)
            response_text = response.text if hasattr(response, 'text') else str(response)
            parsed_data = self._extract_json_from_response(response_text)
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error analyzing HR profile: {str(e)}")
    
    async def compose_email(
        self,
        job_description: str,
        user_profile: Optional[Dict[str, Any]] = None,
        hr_profile: Optional[Dict[str, Any]] = None,
        job_analysis: Optional[Dict[str, Any]] = None,
        cover_letter: Optional[str] = None,
        email_type: str = "application",
        template: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compose a personalized email to HR.
        
        Args:
            job_description: Full job description
            user_profile: Optional user profile data
            hr_profile: Optional HR profile data (from LinkedIn)
            job_analysis: Optional job analysis data
            cover_letter: Optional cover letter content for context
            email_type: Type of email ("application", "follow_up", "networking", "thank_you")
            template: Optional email template
        
        Returns:
            Dictionary with email content and analysis
        """
        # Build context
        profile_context = ""
        if user_profile:
            profile_context = f"""
User Profile:
- Name: {user_profile.get('full_name', 'N/A')}
- Skills: {user_profile.get('skills', [])}
- Experience: {json.dumps(user_profile.get('experience_summary', []), indent=2)}
"""
        
        hr_context = ""
        if hr_profile:
            hr_context = f"""
HR Profile:
- Name: {hr_profile.get('name', 'N/A')}
- Title: {hr_profile.get('title', 'N/A')}
- Background: {hr_profile.get('background', 'N/A')}
- Communication Style: {hr_profile.get('communication_style', 'professional')}
- Personalization Opportunities: {hr_profile.get('personalization_opportunities', [])}
"""
        
        analysis_context = ""
        if job_analysis:
            analysis_context = f"""
Job Analysis:
- Required Skills: {job_analysis.get('required_skills', [])}
- Key Requirements: {job_analysis.get('key_requirements', 'N/A')}
- Fit Score: {job_analysis.get('fit_score', 'N/A')}
- Matching Skills: {job_analysis.get('matching_skills', [])}
"""
        
        cover_letter_context = ""
        if cover_letter:
            cover_letter_context = f"""
Cover Letter Context (for reference):
{cover_letter[:500]}...
"""
        
        template_context = ""
        if template:
            template_context = f"""
Use the following email template structure:
{template}

Fill in all placeholders with personalized content.
"""
        
        prompt = f"""Compose a personalized, professional email to HR/recruiter for this job application.

Email Type: {email_type}
Job Description:
{job_description}
{analysis_context}
{profile_context}
{hr_context}
{cover_letter_context}
{template_context}

Requirements:
1. Generate a complete, personalized email
2. Create compelling subject line
3. Use HR name if available (otherwise professional greeting)
4. Include job-specific talking points
5. Reference matching skills and experience
6. Show genuine interest and enthusiasm
7. Keep it concise (150-250 words)
8. Use professional but approachable tone
9. Include clear call to action
10. Follow template structure if provided

Return the complete email content plus a JSON summary with subject line, sections, and personalization points."""

        try:
            response = await self.runner.run(prompt)
            response_text = response.text if hasattr(response, 'text') else str(response)
            
            # Extract email and summary
            result = self._extract_email(response_text)
            
            return result
            
        except Exception as e:
            raise Exception(f"Error composing email: {str(e)}")
    
    def _extract_email(self, response_text: str) -> Dict[str, Any]:
        """
        Extract email content and summary from agent response.
        """
        # Try to find JSON summary in code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            summary_json = json_match.group(1)
            # Remove JSON from response to get email content
            email_content = response_text.replace(f"```json\n{summary_json}\n```", "").strip()
            email_content = email_content.replace(f"```\n{summary_json}\n```", "").strip()
        else:
            # Try to find JSON object directly
            json_match = re.search(r'(\{[^{}]*"email_content"[^{}]*\})', response_text, re.DOTALL)
            if json_match:
                summary_json = json_match.group(1)
                email_content = response_text.replace(summary_json, "").strip()
            else:
                # Assume entire response is email content
                email_content = response_text.strip()
                summary_json = None
        
        # Parse summary if found
        summary = {}
        if summary_json:
            try:
                summary = json.loads(summary_json)
                # Extract email from summary if present
                if "email_content" in summary:
                    email_content = summary["email_content"]
            except json.JSONDecodeError:
                pass
        
        # Extract subject line if present in email
        subject_line = summary.get("subject_line", "")
        if not subject_line and "Subject:" in email_content:
            subject_match = re.search(r'Subject:\s*(.+?)(?:\n|$)', email_content, re.IGNORECASE)
            if subject_match:
                subject_line = subject_match.group(1).strip()
                # Remove subject line from email content
                email_content = re.sub(r'Subject:.*?\n', '', email_content, flags=re.IGNORECASE)
        
        # Calculate word count
        word_count = len(email_content.split()) if email_content else 0
        
        return {
            "email_content": email_content,
            "subject_line": subject_line or summary.get("subject_line", ""),
            "sections": summary.get("sections", {}),
            "personalization_points": summary.get("personalization_points", []),
            "word_count": summary.get("word_count", word_count),
            "email_type": summary.get("email_type", "application"),
            "tone": summary.get("tone", "professional")
        }
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from agent response text.
        """
        json_match = re.search(r'```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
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


# Global email composer instance
email_composer = EmailComposer()

