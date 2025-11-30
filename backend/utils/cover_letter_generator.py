"""
Cover letter generation utilities using the Cover Letter Agent.

This module provides functions to:
- Generate personalized cover letters
- Use templates and structure
- Personalize content for each application
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.cover_letter_agent import cover_letter_agent


class CoverLetterGenerator:
    """Generate cover letters using the Cover Letter Agent."""
    
    def __init__(self):
        """Initialize the cover letter generator with the Cover Letter Agent runner."""
        self.session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=cover_letter_agent,
            session_service=self.session_service
        )
    
    async def generate_cover_letter(
        self,
        tailored_cv: str,
        job_description: str,
        user_profile: Optional[Dict[str, Any]] = None,
        template: Optional[str] = None,
        job_analysis: Optional[Dict[str, Any]] = None,
        cover_letter_structure_analysis: Optional[Dict[str, Any]] = None,
        company_name: Optional[str] = None,
        job_title: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a personalized cover letter while maintaining exact structure and format.
        
        Args:
            tailored_cv: Tailored CV content
            job_description: Full job description
            user_profile: Optional user profile data (LinkedIn, etc.)
            template: Optional cover letter template
            job_analysis: Optional job analysis data
            cover_letter_structure_analysis: Optional cover letter structure analysis from analyzer
        
        Returns:
            Dictionary with cover letter content and analysis
        """
        # Build context
        profile_context = ""
        if user_profile:
            linkedin_data = user_profile.get("linkedin_data", {})
            # CRITICAL: Remove curly braces from JSON to prevent ADK errors
            experience_json = json.dumps(user_profile.get('experience_summary', []), indent=2).replace("{", "[").replace("}", "]")
            linkedin_json = json.dumps(linkedin_data, indent=2).replace("{", "[").replace("}", "]") if linkedin_data else 'N/A'
            profile_context = f"""
User Profile:
- Name: {user_profile.get('full_name', 'N/A')}
- Professional Summary: {user_profile.get('professional_summary', 'N/A')}
- Skills: {user_profile.get('skills', [])}
- Experience: {experience_json}
- LinkedIn Data: {linkedin_json}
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
        
        template_context = ""
        if template:
            template_context = f"""
ORIGINAL COVER LETTER TEMPLATE (This is the EXACT cover letter the user uploaded - use it as your base):
{template}

IMPORTANT: This is the actual cover letter content the user wants to use. You must:
- Keep ALL the original text
- Replace placeholders like [Company Name], [Job Title], [Your Field of Study] with actual values
- Make ONLY small wording adjustments to personalize for this specific job
- DO NOT rewrite or restructure the cover letter
"""
        
        structure_context = ""
        if cover_letter_structure_analysis:
            # CRITICAL: Remove ALL curly braces from structure analysis to prevent ADK errors
            structure_json = json.dumps(cover_letter_structure_analysis, indent=2)
            # Replace ALL {{ }} patterns that might be in the structure analysis
            structure_json = structure_json.replace("{", "[").replace("}", "]")
            structure_context = f"""

CRITICAL: Cover Letter Structure Analysis - You MUST maintain this EXACT structure and format:
{structure_json}

The structure analysis above shows:
- Exact section order that MUST be preserved (Header, Date, Recipient, Greeting, Body, Closing, Signature)
- Exact formatting patterns (paragraph structure, spacing, alignment, indentation) that MUST be maintained
- Exact document style and tone that MUST be preserved
- Exact paragraph count and structure that MUST be followed

You MUST:
1. Keep the EXACT same section order
2. Use the EXACT same formatting for each section
3. Maintain the EXACT same style and tone
4. Keep the EXACT same paragraph count and structure
5. Make ONLY content changes to personalize for the job
6. Do NOT change structure, format, or style
"""
        
        # CRITICAL: Use the template as the base content, not just a guide
        base_cover_letter_content = template if template else ""
        
        if not base_cover_letter_content:
            print("[COVER LETTER ERROR] No cover letter template provided!")
            print(f"[COVER LETTER ERROR] Template value: {template}")
            print(f"[COVER LETTER ERROR] Template type: {type(template)}")
            raise Exception("Cover letter template is required. Please upload your cover letter template first in the profile section.")
        
        # CRITICAL: Replace ALL {{ }} placeholders BEFORE sending to agent to prevent ADK context variable errors
        # ADK interprets {{variable}} as context variables, which causes "Context variable not found" errors
        # Solution: Replace placeholders with actual values or safe placeholders BEFORE sending to agent
        import re
        
        # Extract company and job title FIRST (before template processing)
        if not company_name or not job_title:
            from utils.job_detector import detect_job_description
            job_info = detect_job_description(job_description)
            extracted = job_info.get('extracted_info', {})
            if not company_name:
                company_name = extracted.get('company', 'the company')
            if not job_title:
                job_title = extracted.get('title', 'the position')
        
        # Also try to extract from job_analysis if available
        if job_analysis:
            if not company_name and 'company' in job_analysis:
                company_name = job_analysis.get('company', company_name)
            if not job_title and 'title' in job_analysis:
                job_title = job_analysis.get('title', job_title)
        
        # Get candidate name from profile
        candidate_name = user_profile.get('full_name', '') if user_profile else ''
        if not candidate_name and user_profile:
            first_name = user_profile.get('first_name', '')
            last_name = user_profile.get('last_name', '')
            candidate_name = f"{first_name} {last_name}".strip() if first_name or last_name else ''
        
        # AGGRESSIVE REPLACEMENT: Replace ALL {{ }} patterns to prevent ADK errors
        # ADK will fail with "Context variable not found" if ANY {{variable}} exists in the prompt
        # Strategy: Replace ALL {{...}} with actual values or remove them entirely
        processed_template = base_cover_letter_content
        
        # Step 1: Replace common placeholders with actual values
        # Handle variations with spaces like {{ company }} or {{company}}
        processed_template = re.sub(r'\{\{\s*company\s*\}\}', company_name, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*Company\s*Name\s*\}\}', company_name, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*COMPANY\s*\}\}', company_name, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*company_name\s*\}\}', company_name, processed_template, flags=re.IGNORECASE)
        
        processed_template = re.sub(r'\{\{\s*job_title\s*\}\}', job_title, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*Job\s*Title\s*\}\}', job_title, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*position\s*\}\}', job_title, processed_template, flags=re.IGNORECASE)
        processed_template = re.sub(r'\{\{\s*Position\s*\}\}', job_title, processed_template, flags=re.IGNORECASE)
        
        if candidate_name:
            processed_template = re.sub(r'\{\{\s*name\s*\}\}', candidate_name, processed_template, flags=re.IGNORECASE)
            processed_template = re.sub(r'\{\{\s*Your\s*Name\s*\}\}', candidate_name, processed_template, flags=re.IGNORECASE)
            processed_template = re.sub(r'\{\{\s*CANDIDATE_FIRST_NAME\s*\}\}', candidate_name.split()[0] if candidate_name else '', processed_template, flags=re.IGNORECASE)
            processed_template = re.sub(r'\{\{\s*CANDIDATE_LAST_NAME\s*\}\}', candidate_name.split()[-1] if candidate_name else '', processed_template, flags=re.IGNORECASE)
        
        # Step 2: REMOVE ALL remaining {{...}} patterns completely
        # This is critical - ANY {{...}} will cause ADK to fail
        processed_template = re.sub(r'\{\{[^}]*\}\}', '', processed_template)
        
        # Step 3: Remove any remaining single { or } to be extra safe
        processed_template = processed_template.replace("{", "").replace("}", "")
        
        print(f"[COVER LETTER] CRITICAL: Removed ALL curly braces from template to prevent ADK errors")
        print(f"[COVER LETTER] Original template had {{ count: {base_cover_letter_content.count('{')}")
        print(f"[COVER LETTER] Processed template has {{ count: {processed_template.count('{')}")
        if processed_template.count('{') > 0:
            print(f"[COVER LETTER] WARNING: Still has curly braces! Removing them...")
            processed_template = processed_template.replace("{", "").replace("}", "")
        
        print(f"[COVER LETTER] Processed template - Original length: {len(base_cover_letter_content)}")
        print(f"[COVER LETTER] Processed length: {len(processed_template)}")
        print(f"[COVER LETTER] Company: {company_name}, Job Title: {job_title}")
        print(f"[COVER LETTER] Processed template preview (first 300 chars): {processed_template[:300]}")
        
        escaped_template = processed_template  # Use processed template
        
        prompt = f"""CRITICAL INSTRUCTION: You are MODIFYING an existing cover letter, NOT creating a new one. Use the EXACT cover letter template below and make ONLY small, targeted content changes to personalize it for this specific job.

IMPORTANT: The template below has already had placeholders replaced with actual values. The company name "{company_name}" and job title "{job_title}" are already in the template where placeholders used to be. 
When you see [[company]] or [[Company Name]], replace it with: {company_name}
When you see [[job_title]] or [[Job Title]] or [[position]], replace it with: {job_title}
When you see [[name]] or [[Your Name]], replace it with the candidate's name from the profile.
Replace ALL [[placeholder]] patterns with appropriate values from the job description or profile.

ORIGINAL COVER LETTER TEMPLATE (This is the EXACT cover letter the user uploaded - placeholders have been replaced with actual values):
{escaped_template}

NOTE: Common placeholders like [PLACEHOLDER] in the template should be replaced with appropriate values from the job description or profile if they make sense in context. However, maintain the EXACT structure and format of the original template.

Tailored CV (for reference only - use it to fill in details):
{tailored_cv}

Job Description:
{job_description}
{analysis_context}
{profile_context}
{structure_context}

YOUR TASK - Make ONLY these small changes:
1. Keep ALL sections in EXACT same order (Header, Date, Recipient, Greeting, Body paragraphs, Closing, Signature)
2. Keep ALL formatting EXACTLY the same (spacing, indentation, alignment, paragraph structure)
3. Keep ALL existing text structure - only modify specific parts:
   - Replace placeholders like [Company Name] with actual company name
   - Replace placeholders like [Job Title] with actual job title
   - Replace placeholders like [Your Field of Study] with actual field from profile
   - Update job-specific details (company name, position, location) in existing text
   - Slightly adjust body paragraphs to reference specific job requirements (keep same paragraph count, same length)
   - Update closing to reference specific company/position
4. DO NOT add new paragraphs, remove paragraphs, or change structure
5. DO NOT change the tone, style, or writing pattern
6. The output should look almost identical to the input, with only placeholder replacements and small wording adjustments

CRITICAL RULES:
- Output the COMPLETE cover letter with ALL original content
- Replace placeholders with actual information from job description and profile
- Make ONLY small wording adjustments to personalize for the job
- Maintain EXACT structure, format, spacing, paragraph count, and style
- Keep all original sections and paragraph structure
- The tailored cover letter should be 95% identical to the original, with only 5% content adjustments (placeholder replacements + minor wording)

Return the complete personalized cover letter content (not just changes) in the EXACT same format, plus a JSON summary with personalization points."""

        try:
            # Create session if it doesn't exist
            user_id = "cover_letter_gen"
            session_id = "generation_session"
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
            
            # Extract cover letter and summary
            result = self._extract_cover_letter(response_text)
            
            # The agent should have replaced all [[placeholder]] with actual values
            # If any remain, they should be left as-is (the agent didn't know what to replace them with)
            # We don't need to restore to {{}} format since the agent should have replaced them
            if 'cover_letter_content' in result and result['cover_letter_content']:
                content = result['cover_letter_content']
                # If there are any remaining [[placeholder]], that's fine - they'll be in the output
                # The agent should have replaced the important ones (company, job_title, etc.)
                result['cover_letter_content'] = content
            
            return result
            
        except Exception as e:
            raise Exception(f"Error generating cover letter: {str(e)}")
    
    async def personalize_cover_letter(
        self,
        cover_letter_content: str,
        personalization_requests: List[str]
    ) -> Dict[str, Any]:
        """
        Personalize an existing cover letter based on requests.
        
        Args:
            cover_letter_content: Current cover letter content
            personalization_requests: List of personalization requests
        
        Returns:
            Dictionary with personalized cover letter
        """
        requests_str = "\n".join([f"- {req}" for req in personalization_requests])
        
        prompt = f"""Personalize the following cover letter based on these requests:

Personalization Requests:
{requests_str}

Current Cover Letter:
{cover_letter_content}

Requirements:
- Apply all requested personalizations
- Maintain professional tone
- Keep structure intact
- Ensure natural flow
- Don't add false information

Return the personalized cover letter plus a summary of changes."""

        try:
            # Create session if it doesn't exist
            user_id = "cover_letter_gen"
            session_id = "personalization_session"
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
            
            result = self._extract_cover_letter(response_text)
            
            return result
            
        except Exception as e:
            raise Exception(f"Error personalizing cover letter: {str(e)}")
    
    def _extract_cover_letter(self, response_text: str) -> Dict[str, Any]:
        """
        Extract cover letter content and summary from agent response.
        """
        # Try to find JSON summary in code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            summary_json = json_match.group(1)
            # Remove JSON from response to get cover letter content
            cover_letter = response_text.replace(f"```json\n{summary_json}\n```", "").strip()
            cover_letter = cover_letter.replace(f"```\n{summary_json}\n```", "").strip()
        else:
            # Try to find JSON object directly
            json_match = re.search(r'(\{[^{}]*"cover_letter_content"[^{}]*\})', response_text, re.DOTALL)
            if json_match:
                summary_json = json_match.group(1)
                cover_letter = response_text.replace(summary_json, "").strip()
            else:
                # Assume entire response is cover letter
                cover_letter = response_text.strip()
                summary_json = None
        
        # Parse summary if found
        summary = {}
        if summary_json:
            try:
                summary = json.loads(summary_json)
                # Extract cover letter from summary if present
                if "cover_letter_content" in summary:
                    cover_letter = summary["cover_letter_content"]
            except json.JSONDecodeError:
                pass
        
        # Calculate word count
        word_count = len(cover_letter.split()) if cover_letter else 0
        
        return {
            "cover_letter_content": cover_letter,
            "sections": summary.get("sections", {}),
            "personalization_points": summary.get("personalization_points", []),
            "word_count": summary.get("word_count", word_count),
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


# Global cover letter generator instance
cover_letter_generator = CoverLetterGenerator()

