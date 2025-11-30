"""
Custom Tools for ADK Agents

This module implements custom tools that agents can use:
1. PDF Text Extraction Tool
2. Job Matching Calculator Tool
3. CV Structure Analyzer Tool
4. Skills Matcher Tool
"""

from typing import Dict, Any, List, Optional
import json
from google.adk import tools
from utils.pdf_utils import extract_text_from_pdf
import re


class PDFExtractionTool:
    """Tool for extracting text from PDF files."""
    
    def __init__(self):
        self.name = "extract_pdf_text"
        self.description = "Extracts text content from PDF files. Use this when processing uploaded CV or cover letter PDFs."
    
    async def execute(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Extract text from PDF bytes.
        
        Args:
            pdf_bytes: PDF file as bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            text = extract_text_from_pdf(pdf_bytes)
            return {
                "success": True,
                "text": text,
                "char_count": len(text),
                "word_count": len(text.split()),
                "message": f"Successfully extracted {len(text)} characters from PDF"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to extract text from PDF: {str(e)}"
            }


class JobMatchingCalculatorTool:
    """Tool for calculating job match scores."""
    
    def __init__(self):
        self.name = "calculate_job_match"
        self.description = "Calculates how well a candidate matches a job description based on skills, experience, and requirements."
    
    def execute(
        self,
        user_skills: List[str],
        job_required_skills: List[str],
        job_preferred_skills: List[str],
        user_experience_years: int,
        job_required_experience: int,
        user_education: Optional[str] = None,
        job_required_education: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculate job match score.
        
        Args:
            user_skills: List of user's skills
            job_required_skills: Required skills for the job
            job_preferred_skills: Preferred skills for the job
            user_experience_years: User's years of experience
            job_required_experience: Required years of experience
            user_education: User's education level
            job_required_education: Required education level
            
        Returns:
            Dictionary with match score and breakdown
        """
        # Calculate skills match
        required_match = len(set(user_skills) & set(job_required_skills))
        preferred_match = len(set(user_skills) & set(job_preferred_skills))
        required_total = len(job_required_skills)
        preferred_total = len(job_preferred_skills)
        
        required_score = (required_match / required_total * 100) if required_total > 0 else 0
        preferred_score = (preferred_match / preferred_total * 50) if preferred_total > 0 else 0  # Preferred skills worth 50% less
        
        # Calculate experience match
        experience_score = min(100, (user_experience_years / job_required_experience * 100)) if job_required_experience > 0 else 100
        
        # Calculate education match (simple binary for now)
        education_score = 100 if (user_education and job_required_education and 
                                  user_education.lower() in job_required_education.lower()) else 50
        
        # Weighted total score
        total_score = (
            required_score * 0.5 +  # Required skills: 50%
            preferred_score * 0.2 +  # Preferred skills: 20%
            experience_score * 0.2 +  # Experience: 20%
            education_score * 0.1     # Education: 10%
        )
        
        return {
            "success": True,
            "total_match_score": round(total_score, 2),
            "breakdown": {
                "required_skills_match": round(required_score, 2),
                "preferred_skills_match": round(preferred_score, 2),
                "experience_match": round(experience_score, 2),
                "education_match": round(education_score, 2)
            },
            "details": {
                "matched_required_skills": list(set(user_skills) & set(job_required_skills)),
                "matched_preferred_skills": list(set(user_skills) & set(job_preferred_skills)),
                "missing_required_skills": list(set(job_required_skills) - set(user_skills)),
                "missing_preferred_skills": list(set(job_preferred_skills) - set(user_skills))
            },
            "recommendation": self._get_recommendation(total_score)
        }
    
    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on match score."""
        if score >= 80:
            return "Excellent match! Strong candidate for this position."
        elif score >= 60:
            return "Good match. Candidate has most required qualifications."
        elif score >= 40:
            return "Moderate match. Some gaps in qualifications."
        else:
            return "Weak match. Significant gaps in required qualifications."


class CVStructureAnalyzerTool:
    """Tool for analyzing CV structure and formatting."""
    
    def __init__(self):
        self.name = "analyze_cv_structure"
        self.description = "Analyzes the structure, formatting, and sections of a CV document."
    
    def execute(self, cv_text: str) -> Dict[str, Any]:
        """
        Analyze CV structure.
        
        Args:
            cv_text: CV content as text
            
        Returns:
            Dictionary with structure analysis
        """
        sections = {}
        section_patterns = {
            "contact": r"(contact|email|phone|address|linkedin)",
            "summary": r"(summary|about|objective|profile)",
            "experience": r"(experience|work|employment|career)",
            "education": r"(education|academic|qualification|degree)",
            "skills": r"(skills|competencies|technical|abilities)",
            "projects": r"(projects|portfolio|work samples)",
            "certifications": r"(certifications|certificates|credentials)",
            "languages": r"(languages|language proficiency)"
        }
        
        text_lower = cv_text.lower()
        found_sections = []
        
        for section_name, pattern in section_patterns.items():
            if re.search(pattern, text_lower):
                found_sections.append(section_name)
                # Try to extract section content
                match = re.search(rf"{pattern}[:\s]*(.*?)(?=\n\n|\n[A-Z]|$)", text_lower, re.DOTALL | re.IGNORECASE)
                if match:
                    sections[section_name] = {
                        "found": True,
                        "content_preview": match.group(1)[:200] if match.group(1) else ""
                    }
                else:
                    sections[section_name] = {"found": True}
        
        # Analyze formatting
        has_bullets = bool(re.search(r"[•\-\*]", cv_text))
        has_numbering = bool(re.search(r"\d+\.\s", cv_text))
        has_dates = bool(re.search(r"\d{4}", cv_text))
        has_email = bool(re.search(r"[\w\.-]+@[\w\.-]+\.\w+", cv_text))
        has_url = bool(re.search(r"https?://", cv_text))
        
        return {
            "success": True,
            "sections_found": found_sections,
            "sections_detail": sections,
            "formatting": {
                "has_bullets": has_bullets,
                "has_numbering": has_numbering,
                "has_dates": has_dates,
                "has_email": has_email,
                "has_url": has_url
            },
            "statistics": {
                "total_length": len(cv_text),
                "word_count": len(cv_text.split()),
                "line_count": len(cv_text.split('\n')),
                "section_count": len(found_sections)
            }
        }


class SkillsMatcherTool:
    """Tool for matching and extracting skills from text."""
    
    def __init__(self):
        self.name = "match_skills"
        self.description = "Extracts and matches skills from job descriptions or CVs."
    
    def execute(
        self,
        text: str,
        skill_list: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Extract and match skills from text.
        
        Args:
            text: Text to analyze (job description or CV)
            skill_list: Optional list of skills to match against
            
        Returns:
            Dictionary with extracted skills
        """
        # Common technical skills keywords
        common_skills = [
            "python", "java", "javascript", "react", "node", "sql", "aws", "docker",
            "kubernetes", "git", "agile", "scrum", "machine learning", "ai", "data analysis",
            "excel", "power bi", "tableau", "postgresql", "mysql", "mongodb", "redis"
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        # Find skills in text
        for skill in common_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        # If skill_list provided, match against it
        matched_skills = []
        if skill_list:
            for skill in skill_list:
                if skill.lower() in text_lower:
                    matched_skills.append(skill)
        
        return {
            "success": True,
            "extracted_skills": found_skills,
            "matched_skills": matched_skills if skill_list else [],
            "total_found": len(found_skills),
            "match_rate": len(matched_skills) / len(skill_list) * 100 if skill_list else None
        }


# Create tool instances
pdf_extraction_tool = PDFExtractionTool()
job_matching_calculator_tool = JobMatchingCalculatorTool()
cv_structure_analyzer_tool = CVStructureAnalyzerTool()
skills_matcher_tool = SkillsMatcherTool()


def get_all_custom_tools() -> List[Any]:
    """Get all custom tools for agent registration."""
    return [
        pdf_extraction_tool,
        job_matching_calculator_tool,
        cv_structure_analyzer_tool,
        skills_matcher_tool
    ]

