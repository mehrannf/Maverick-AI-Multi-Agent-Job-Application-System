"""
Utility to detect if a chat message contains a job description.
"""
import re
from typing import Dict, Any, Optional


def detect_job_description(message: str) -> Dict[str, Any]:
    """
    Detect if a message contains a job description.
    
    Returns:
        Dictionary with:
        - is_job_description: bool
        - confidence: float (0.0 to 1.0)
        - extracted_info: dict with title, company, etc. if detected
    """
    message_lower = message.lower()
    
    # Keywords that indicate a job description
    job_keywords = [
        'job description', 'job posting', 'position', 'role', 'opening',
        'we are looking for', 'seeking', 'hiring', 'recruiting',
        'requirements', 'qualifications', 'responsibilities', 'duties',
        'years of experience', 'bachelor', 'master', 'degree',
        'salary', 'compensation', 'benefits', 'location',
        'remote', 'hybrid', 'full-time', 'part-time', 'contract'
    ]
    
    # Count keyword matches
    keyword_matches = sum(1 for keyword in job_keywords if keyword in message_lower)
    
    # Check for structured sections (common in job descriptions)
    has_requirements = bool(re.search(r'(requirements?|qualifications?|must have|should have)', message_lower))
    has_responsibilities = bool(re.search(r'(responsibilities?|duties?|what you.*do|key.*role)', message_lower))
    has_skills = bool(re.search(r'(skills?|technologies?|tools?|proficiency)', message_lower))
    has_experience = bool(re.search(r'(\d+\+?\s*years?|experience|background)', message_lower))
    
    # Calculate confidence score
    confidence = 0.0
    
    # Base score from keywords
    if keyword_matches >= 3:
        confidence += 0.4
    elif keyword_matches >= 2:
        confidence += 0.2
    
    # Score from structured sections
    if has_requirements:
        confidence += 0.2
    if has_responsibilities:
        confidence += 0.15
    if has_skills:
        confidence += 0.15
    if has_experience:
        confidence += 0.1
    
    # Check message length (job descriptions are usually longer)
    if len(message) > 200:
        confidence += 0.1
    elif len(message) > 500:
        confidence += 0.2
    
    # Cap at 1.0
    confidence = min(confidence, 1.0)
    
    # Extract basic info if it looks like a job description
    extracted_info = {}
    if confidence >= 0.5:
        # Try to extract job title
        title_patterns = [
            r'(?:position|role|opening|job)[:\s]+([A-Z][a-zA-Z\s&]+)',
            r'([A-Z][a-zA-Z\s]+(?:Engineer|Developer|Manager|Analyst|Specialist|Director|Lead|Senior|Junior))',
        ]
        for pattern in title_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                extracted_info['title'] = match.group(1).strip()
                break
        
        # Try to extract company name
        company_patterns = [
            r'(?:at|with|from)\s+([A-Z][a-zA-Z0-9\s&]+)',
            r'([A-Z][a-zA-Z0-9\s&]+)\s+(?:is|are|seeking|hiring)',
        ]
        for pattern in company_patterns:
            match = re.search(pattern, message)
            if match:
                company = match.group(1).strip()
                # Filter out common false positives
                if company.lower() not in ['the', 'we', 'our', 'this', 'a']:
                    extracted_info['company'] = company
                    break
    
    is_job_description = confidence >= 0.5
    
    return {
        'is_job_description': is_job_description,
        'confidence': confidence,
        'extracted_info': extracted_info,
        'detected_sections': {
            'has_requirements': has_requirements,
            'has_responsibilities': has_responsibilities,
            'has_skills': has_skills,
            'has_experience': has_experience
        }
    }

