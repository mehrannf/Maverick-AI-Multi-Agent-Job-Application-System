"""
CV/Cover Letter Analyzer utilities.

This module provides functions to:
- Analyze CV structure, style, and format
- Analyze cover letter structure, style, and format
- Extract formatting details for exact replication
"""

import json
import re
from typing import Dict, Any, Optional
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.cv_cover_letter_analyzer_agent import cv_cover_letter_analyzer_agent


class CVCoverLetterAnalyzer:
    """Analyzer for CV and cover letter structure, style, and format."""
    
    def __init__(self):
        """Initialize the analyzer with agent runner."""
        self.session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=cv_cover_letter_analyzer_agent,
            session_service=self.session_service
        )
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """Extract JSON from agent response."""
        # Try to find JSON in the response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # If no JSON found, try to parse the whole response
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Return a basic structure if parsing fails
            return {
                "error": "Failed to parse response",
                "raw_response": response_text
            }
    
    async def analyze_cv_structure(
        self,
        cv_content: str,
        cv_format: str = "text"
    ) -> Dict[str, Any]:
        """
        Analyze CV structure, style, and format.
        
        Args:
            cv_content: CV content (text extracted from PDF or text file)
            cv_format: Format of CV content ("text", "markdown", "pdf")
        
        Returns:
            Dictionary with structure analysis
        """
        prompt = f"""CRITICAL: Perform a DEEP, DETAILED analysis of this CV. Understand EVERY WORD, EVERY STRUCTURE ELEMENT, EVERY FORMATTING DETAIL.

CV Content:
{cv_content}

You MUST analyze:
1. EVERY section - identify ALL sections and their EXACT order (what comes first, second, third, etc.)
2. EXACT formatting patterns:
   - Heading styles (bold, size, alignment, capitalization - be specific)
   - Bullet point styles (dash, dot, arrow, numbering - exact character used)
   - EXACT spacing (count lines between sections, note single/double/triple spacing)
   - EXACT indentation (how many spaces/tabs, consistent or varied)
   - EXACT alignment (left, center, right, justified)
   - Font styles (if detectable: large for name, medium for headings, etc.)
3. Document style and tone - be specific (professional, creative, minimalist, etc.)
4. EXACT content patterns:
   - How experience is described (bullet format, paragraph format, achievement format)
   - How skills are listed (categories, simple list, with levels)
   - How dates are formatted (MM/YYYY, Month YYYY, etc.)
   - How contact info is structured
   - How achievements are quantified
5. Create EXACT structure template that allows perfect replication

ANALYZE EVERY DETAIL - this CV will be used as a template, so you must understand it completely.
Return the structured JSON data as specified in your instructions for CV analysis."""

        try:
            # Create session if it doesn't exist
            user_id = "cv_analyzer"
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
            
            # Ensure document_type is set
            if 'document_type' not in parsed_data:
                parsed_data['document_type'] = 'cv'
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error analyzing CV structure: {str(e)}")
    
    async def analyze_cover_letter_structure(
        self,
        cover_letter_content: str,
        cover_letter_format: str = "text"
    ) -> Dict[str, Any]:
        """
        Analyze cover letter structure, style, and format.
        
        Args:
            cover_letter_content: Cover letter content (text extracted from PDF or text file)
            cover_letter_format: Format of cover letter content ("text", "markdown", "pdf")
        
        Returns:
            Dictionary with structure analysis
        """
        prompt = f"""CRITICAL: Perform a DEEP, DETAILED analysis of this cover letter. Understand EVERY WORD, EVERY STRUCTURE ELEMENT, EVERY FORMATTING DETAIL.

Cover Letter Content:
{cover_letter_content}

You MUST analyze:
1. EVERY section - identify ALL sections and their EXACT order:
   - Header (exact format, alignment, spacing)
   - Date (exact format, position, spacing)
   - Recipient (exact format, alignment)
   - Greeting (exact format, punctuation)
   - Body paragraphs (EXACT count, EXACT length of each, EXACT spacing between)
   - Closing (exact format, punctuation)
   - Signature (exact format, spacing)
2. EXACT formatting patterns:
   - Paragraph structure (how many, how long, how they flow)
   - EXACT spacing (single/double/triple between sections and paragraphs)
   - EXACT alignment (left, center, right, justified)
   - EXACT indentation (first line, hanging, none)
   - Line spacing (single, 1.5, double)
3. Document style and tone - be specific (formal, professional, friendly, etc.)
4. EXACT content patterns:
   - Opening paragraph pattern (how it starts, what it says)
   - Body paragraph patterns (how qualifications are presented)
   - Closing paragraph pattern (how it ends, call to action)
   - EXACT word choices and phrases used
5. Create EXACT structure template that allows perfect replication

ANALYZE EVERY DETAIL - this cover letter will be used as a template, so you must understand it completely.
Return the structured JSON data as specified in your instructions for cover letter analysis."""

        try:
            # Create session if it doesn't exist
            user_id = "cv_analyzer"
            session_id = "cover_letter_analysis_session"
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
            
            # Ensure document_type is set
            if 'document_type' not in parsed_data:
                parsed_data['document_type'] = 'cover_letter'
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error analyzing cover letter structure: {str(e)}")
    
    async def analyze_document_structure(
        self,
        document_content: str,
        document_type: str = "cv",
        document_format: str = "text"
    ) -> Dict[str, Any]:
        """
        Analyze document structure (CV or cover letter).
        
        Args:
            document_content: Document content
            document_type: Type of document ("cv" or "cover_letter")
            document_format: Format of document content
        
        Returns:
            Dictionary with structure analysis
        """
        if document_type.lower() == "cv":
            return await self.analyze_cv_structure(document_content, document_format)
        elif document_type.lower() in ["cover_letter", "coverletter"]:
            return await self.analyze_cover_letter_structure(document_content, document_format)
        else:
            raise ValueError(f"Unknown document type: {document_type}")


# Global analyzer instance
cv_cover_letter_analyzer = CVCoverLetterAnalyzer()

