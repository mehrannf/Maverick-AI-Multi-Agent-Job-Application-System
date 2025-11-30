"""
Template management utilities using the Template Manager Agent.

This module provides functions to:
- Generate templates using the agent
- Customize existing templates
- Create default templates
- Manage template versions
"""

import json
import re
from typing import Dict, Any, Optional, List
from google.adk.runners import Runner
from google.adk import sessions
from google.genai import types
from agents.template_manager_agent import template_manager_agent


class TemplateManager:
    """Manager for templates using the Template Manager Agent."""
    
    def __init__(self):
        """Initialize the template manager with the Template Manager Agent runner."""
        self.session_service = sessions.InMemorySessionService()
        self.runner = Runner(
            app_name="agents",
            agent=template_manager_agent,
            session_service=self.session_service
        )
        self.user_id = "template_manager_user"
        self.session_id = "template_manager_session"
    
    async def generate_cv_template(
        self,
        style: str = "modern",
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a CV template using the Template Manager Agent.
        
        Args:
            style: Template style ("modern", "traditional", "creative", "minimalist")
            preferences: Optional user preferences (industry, job level, etc.)
        
        Returns:
            Dictionary with template content and structure
        """
        preferences_str = ""
        if preferences:
            preferences_str = f"\nUser Preferences: {json.dumps(preferences, indent=2)}"
        
        prompt = f"""Generate a professional CV/Resume template with the following specifications:

Style: {style}
Format: Markdown
Sections: About, Experience, Education, Skills, Projects (optional), Certifications (optional)

Requirements:
- ATS-friendly structure
- Clear section headers
- Professional formatting
- Placeholders for dynamic content (use {{{{placeholder_name}}}} format)
- Include all standard CV sections
{preferences_str}

Return the structured JSON with template_content and template_structure as specified in your instructions."""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            raise Exception(f"Error generating CV template: {str(e)}")
    
    async def generate_cover_letter_template(
        self,
        tone: str = "professional",
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a cover letter template using the Template Manager Agent.
        
        Args:
            tone: Template tone ("professional", "friendly", "formal")
            preferences: Optional user preferences
        
        Returns:
            Dictionary with template content and structure
        """
        preferences_str = ""
        if preferences:
            preferences_str = f"\nUser Preferences: {json.dumps(preferences, indent=2)}"
        
        prompt = f"""Generate a professional cover letter template with the following specifications:

Tone: {tone}
Format: Markdown
Structure: Opening paragraph, 2-3 body paragraphs, Closing paragraph, Signature

Requirements:
- Professional structure
- Clear paragraphs
- Placeholders for dynamic content (use {{{{placeholder_name}}}} format)
- Include: greeting, opening, body, closing, signature
{preferences_str}

Return the structured JSON with template_content and template_structure as specified in your instructions."""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            raise Exception(f"Error generating cover letter template: {str(e)}")
    
    async def generate_email_template(
        self,
        email_type: str = "application",
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """
        Generate an email template using the Template Manager Agent.
        
        Args:
            email_type: Type of email ("application", "follow_up", "networking", "thank_you")
            tone: Template tone ("professional", "friendly", "formal")
        
        Returns:
            Dictionary with template content and structure
        """
        prompt = f"""Generate a professional email template with the following specifications:

Email Type: {email_type}
Tone: {tone}
Format: Plain text (email format)
Structure: Subject line, Greeting, Body, Closing, Signature

Requirements:
- Concise and clear
- Professional structure
- Placeholders for dynamic content (use {{{{placeholder_name}}}} format)
- Include: subject line, greeting, body paragraphs, closing, signature
- Appropriate for {email_type} emails

Return the structured JSON with template_content and template_structure as specified in your instructions."""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            raise Exception(f"Error generating email template: {str(e)}")
    
    async def customize_template(
        self,
        template_content: str,
        customization_requests: List[str],
        template_type: str = "cv"
    ) -> Dict[str, Any]:
        """
        Customize an existing template based on user requests.
        
        Args:
            template_content: Current template content
            customization_requests: List of customization requests
            template_type: Type of template ("cv", "cover_letter", "email")
        
        Returns:
            Dictionary with customized template content and structure
        """
        requests_str = "\n".join([f"- {req}" for req in customization_requests])
        
        prompt = f"""Customize the following {template_type} template based on these requests:

Customization Requests:
{requests_str}

Current Template:
{template_content}

Requirements:
- Maintain the overall structure and quality
- Apply all requested customizations
- Keep placeholders intact ({{{{placeholder_name}}}} format)
- Ensure professional formatting
- Return the customized template in the same format

Return the structured JSON with updated template_content and template_structure."""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            raise Exception(f"Error customizing template: {str(e)}")
    
    async def suggest_template_improvements(
        self,
        template_content: str,
        template_type: str = "cv"
    ) -> List[str]:
        """
        Get suggestions for improving a template.
        
        Args:
            template_content: Current template content
            template_type: Type of template
        
        Returns:
            List of improvement suggestions
        """
        prompt = f"""Review the following {template_type} template and provide improvement suggestions:

Template:
{template_content}

Provide 5-10 specific, actionable suggestions for improving:
- Structure and organization
- Formatting and readability
- Professional presentation
- Best practices for {template_type} templates
- ATS compatibility (if applicable)

Return a JSON array of suggestion strings."""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            
            if isinstance(parsed_data, list):
                return parsed_data
            elif isinstance(parsed_data, dict) and "suggestions" in parsed_data:
                return parsed_data["suggestions"]
            else:
                return []
                
        except Exception as e:
            raise Exception(f"Error getting template suggestions: {str(e)}")
    
    async def parse_template(
        self,
        template_content: str,
        template_type: str = "cv"
    ) -> Dict[str, Any]:
        """
        Parse and understand an uploaded template structure.
        
        Args:
            template_content: The template content (text, markdown, or HTML)
            template_type: Type of template ("cv", "cover_letter", "email")
        
        Returns:
            Dictionary with parsed template structure and content
        """
        # Escape all double curly braces in template content to prevent ADK from interpreting them
        # ADK tries to resolve {{variable}} as context variables, so we need to escape them
        # We'll use a unique marker that won't conflict
        import uuid
        escape_marker = f"TEMPLATE_VAR_{uuid.uuid4().hex[:8]}"
        
        # Replace {{ with our escape marker
        escaped_content = template_content.replace("{{", escape_marker + "_START").replace("}}", escape_marker + "_END")
        
        prompt = f"""Analyze and parse the following {template_type} template to understand its structure and format.

IMPORTANT: The template content below contains placeholders that have been escaped to prevent variable resolution. 
Placeholders appear as {escape_marker}_STARTname{escape_marker}_END, {escape_marker}_STARTcompany{escape_marker}_END, etc.
These represent template variables in double-curly-brace format that should NOT be resolved - they are part of the template structure.

Template Content:
{escaped_content}

Tasks:
1. Identify all sections in the template
2. Identify all placeholders (variables like {{{{name}}}}, {{{{company}}}}, etc.) - these are template variables, NOT context variables
3. Determine the format (markdown, HTML, plain text)
4. Understand the structure and organization
5. Extract styling information if present
6. Identify required sections vs optional sections

CRITICAL: Do NOT try to resolve or replace the placeholders. They are part of the template structure and should remain as {{{{name}}}}, {{{{company}}}}, etc.

Return structured JSON with:
{{
    "template_content": "The original template content with all placeholders preserved exactly as {{{{name}}}}, {{{{company}}}}, etc.",
    "template_structure": {{
        "sections": [
            {{
                "name": "About",
                "type": "required|optional",
                "content": "Section content preview",
                "placeholders": ["{{{{name}}}}", "{{{{title}}}}"]
            }}
        ],
        "placeholders": {{
            "{{{{name}}}}": "Description of what this placeholder represents",
            "{{{{company}}}}": "Description..."
        }},
        "formatting": {{
            "format": "markdown|html|plain",
            "style": "modern|traditional|creative|minimalist",
            "tone": "professional|friendly|formal"
        }},
        "sections_count": 5,
        "has_placeholders": true
    }},
    "description": "Brief description of the template",
    "analysis": {{
        "strengths": ["strength1", "strength2"],
        "suggestions": ["suggestion1", "suggestion2"]
    }}
}}"""

        try:
            # Create Content object
            user_content = types.Content(parts=[types.Part(text=prompt)])
            
            # Ensure session exists
            try:
                await self.session_service.create_session(
                    app_name="agents",
                    user_id=self.user_id,
                    session_id=self.session_id
                )
            except Exception:
                pass  # Session may already exist
            
            # Run the agent
            response_parts = []
            async for event in self.runner.run_async(
                user_id=self.user_id,
                session_id=self.session_id,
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
            
            # Restore original placeholders from escaped format
            if "template_content" in parsed_data:
                # Convert escaped placeholders back to {{format}}
                parsed_data["template_content"] = parsed_data["template_content"].replace(
                    escape_marker + "_START", "{{"
                ).replace(
                    escape_marker + "_END", "}}"
                )
            else:
                parsed_data["template_content"] = template_content
            
            # Also restore placeholders in structure
            if "template_structure" in parsed_data and "placeholders" in parsed_data["template_structure"]:
                fixed_placeholders = {}
                for key, value in parsed_data["template_structure"]["placeholders"].items():
                    # Restore escaped keys
                    fixed_key = key.replace(escape_marker + "_START", "{{").replace(escape_marker + "_END", "}}")
                    fixed_placeholders[fixed_key] = value
                parsed_data["template_structure"]["placeholders"] = fixed_placeholders
            
            # Ensure original content is preserved if AI modified it
            if "{{" not in parsed_data.get("template_content", "") and "{{" in template_content:
                parsed_data["template_content"] = template_content
            
            return parsed_data
            
        except Exception as e:
            raise Exception(f"Error parsing template: {str(e)}")
    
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


# Global template manager instance
template_manager = TemplateManager()

