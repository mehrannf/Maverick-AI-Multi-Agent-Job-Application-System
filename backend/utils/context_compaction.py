"""
Context Compaction for ADK Agents

Compresses long conversation histories and context to save tokens while preserving important information.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
from google.genai import types


class ContextCompactor:
    """Compacts agent context to reduce token usage."""
    
    def __init__(self, max_context_length: int = 4000):
        self.max_context_length = max_context_length
    
    def compact_conversation_history(
        self,
        messages: List[types.Content],
        preserve_recent: int = 5,
        preserve_important: bool = True
    ) -> List[types.Content]:
        """
        Compact conversation history by:
        1. Keeping recent messages
        2. Summarizing older messages
        3. Removing redundant information
        """
        if len(messages) <= preserve_recent:
            return messages
        
        # Keep recent messages
        recent_messages = messages[-preserve_recent:]
        
        # Summarize older messages
        older_messages = messages[:-preserve_recent]
        summary = self._summarize_messages(older_messages)
        
        # Create summary message
        summary_content = types.Content(
            parts=[types.Part(text=f"[Previous conversation summary: {summary}]")]
        )
        
        # Return summary + recent messages
        return [summary_content] + recent_messages
    
    def _summarize_messages(self, messages: List[types.Content]) -> str:
        """Summarize a list of messages."""
        if not messages:
            return ""
        
        # Extract key topics and decisions
        topics = []
        decisions = []
        
        for msg in messages:
            if hasattr(msg, 'parts'):
                for part in msg.parts:
                    if hasattr(part, 'text'):
                        text = part.text.lower()
                        # Extract topics (simple keyword extraction)
                        if any(keyword in text for keyword in ["job", "cv", "cover letter", "application"]):
                            topics.append(text[:100])
                        # Extract decisions
                        if any(keyword in text for keyword in ["decided", "chose", "selected", "will"]):
                            decisions.append(text[:100])
        
        summary_parts = []
        if topics:
            summary_parts.append(f"Discussed: {', '.join(set(topics[:5]))}")
        if decisions:
            summary_parts.append(f"Decisions: {', '.join(set(decisions[:3]))}")
        
        return " | ".join(summary_parts) if summary_parts else "Previous conversation"
    
    def compact_job_description(
        self,
        job_description: str,
        max_length: int = 1000
    ) -> str:
        """Compact a job description while preserving key information."""
        if len(job_description) <= max_length:
            return job_description
        
        # Extract key sections
        sections = {
            "title": self._extract_title(job_description),
            "company": self._extract_company(job_description),
            "requirements": self._extract_requirements(job_description),
            "responsibilities": self._extract_responsibilities(job_description),
            "skills": self._extract_skills(job_description)
        }
        
        # Reconstruct compacted version
        compacted = []
        if sections["title"]:
            compacted.append(f"Title: {sections['title']}")
        if sections["company"]:
            compacted.append(f"Company: {sections['company']}")
        if sections["requirements"]:
            compacted.append(f"Requirements: {sections['requirements'][:300]}")
        if sections["responsibilities"]:
            compacted.append(f"Responsibilities: {sections['responsibilities'][:300]}")
        if sections["skills"]:
            compacted.append(f"Skills: {', '.join(sections['skills'][:10])}")
        
        return "\n".join(compacted)
    
    def _extract_title(self, text: str) -> Optional[str]:
        """Extract job title."""
        lines = text.split('\n')
        for line in lines[:5]:
            if any(keyword in line.lower() for keyword in ["title", "position", "role"]):
                return line.split(':')[-1].strip()
        return lines[0].strip() if lines else None
    
    def _extract_company(self, text: str) -> Optional[str]:
        """Extract company name."""
        lines = text.split('\n')
        for line in lines[:10]:
            if any(keyword in line.lower() for keyword in ["company", "employer", "organization"]):
                return line.split(':')[-1].strip()
        return None
    
    def _extract_requirements(self, text: str) -> Optional[str]:
        """Extract requirements section."""
        text_lower = text.lower()
        req_keywords = ["requirements", "qualifications", "must have", "required"]
        
        for keyword in req_keywords:
            if keyword in text_lower:
                idx = text_lower.find(keyword)
                section = text[idx:idx+500]
                return section
        
        return None
    
    def _extract_responsibilities(self, text: str) -> Optional[str]:
        """Extract responsibilities section."""
        text_lower = text.lower()
        resp_keywords = ["responsibilities", "duties", "what you'll do", "key responsibilities"]
        
        for keyword in resp_keywords:
            if keyword in text_lower:
                idx = text_lower.find(keyword)
                section = text[idx:idx+500]
                return section
        
        return None
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills mentioned in job description."""
        common_skills = [
            "python", "java", "javascript", "react", "node", "sql", "aws", "docker",
            "kubernetes", "git", "agile", "scrum", "machine learning", "ai", "data analysis",
            "excel", "power bi", "tableau", "postgresql", "mysql"
        ]
        
        text_lower = text.lower()
        found_skills = [skill for skill in common_skills if skill in text_lower]
        
        return found_skills
    
    def compact_cv_content(
        self,
        cv_content: str,
        max_length: int = 2000
    ) -> str:
        """Compact CV content while preserving structure."""
        if len(cv_content) <= max_length:
            return cv_content
        
        # Extract key sections
        sections = {
            "name": self._extract_cv_name(cv_content),
            "summary": self._extract_cv_section(cv_content, ["summary", "about", "objective"]),
            "experience": self._extract_cv_section(cv_content, ["experience", "work", "employment"]),
            "skills": self._extract_cv_section(cv_content, ["skills", "competencies"]),
            "education": self._extract_cv_section(cv_content, ["education", "academic"])
        }
        
        # Reconstruct compacted version
        compacted = []
        if sections["name"]:
            compacted.append(sections["name"])
        if sections["summary"]:
            compacted.append(f"Summary: {sections['summary'][:200]}")
        if sections["experience"]:
            compacted.append(f"Experience: {sections['experience'][:600]}")
        if sections["skills"]:
            compacted.append(f"Skills: {sections['skills'][:300]}")
        if sections["education"]:
            compacted.append(f"Education: {sections['education'][:200]}")
        
        return "\n".join(compacted)
    
    def _extract_cv_name(self, text: str) -> Optional[str]:
        """Extract name from CV (usually first line)."""
        lines = text.split('\n')
        if lines:
            return lines[0].strip()
        return None
    
    def _extract_cv_section(self, text: str, keywords: List[str]) -> Optional[str]:
        """Extract a section from CV by keywords."""
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword in text_lower:
                # Find section start
                idx = text_lower.find(keyword)
                # Extract next 500 chars
                section = text[idx:idx+500]
                return section
        
        return None
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough: 1 token ≈ 4 characters)."""
        return len(text) // 4
    
    def should_compact(self, context: Dict[str, Any]) -> bool:
        """Determine if context should be compacted."""
        total_length = 0
        
        if "messages" in context:
            for msg in context["messages"]:
                if hasattr(msg, 'parts'):
                    for part in msg.parts:
                        if hasattr(part, 'text'):
                            total_length += len(part.text)
        
        if "job_description" in context:
            total_length += len(context["job_description"])
        
        if "cv_content" in context:
            total_length += len(context["cv_content"])
        
        estimated_tokens = self.estimate_tokens(str(context))
        return estimated_tokens > self.max_context_length


# Global instance
context_compactor = ContextCompactor()

