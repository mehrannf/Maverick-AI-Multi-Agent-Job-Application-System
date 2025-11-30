"""
Template rendering utilities to fill templates with user data.
"""

import re
from typing import Dict, Any, Optional, List


def render_template(template_content: str, user_data: Dict[str, Any]) -> str:
    """
    Render a template by replacing placeholders with user data.
    
    Args:
        template_content: Template content with placeholders like {{name}}, {{email}}, etc.
        user_data: Dictionary containing user data to fill placeholders
    
    Returns:
        Rendered template content with placeholders replaced
    """
    rendered = template_content
    
    # Standard placeholders mapping
    placeholder_map = {
        # Personal Information
        "{{name}}": user_data.get("name") or user_data.get("full_name") or "",
        "{{full_name}}": user_data.get("full_name") or user_data.get("name") or "",
        "{{first_name}}": user_data.get("first_name") or "",
        "{{last_name}}": user_data.get("last_name") or "",
        "{{surname}}": user_data.get("last_name") or user_data.get("surname") or "",
        "{{email}}": user_data.get("email") or "",
        "{{phone}}": user_data.get("phone") or user_data.get("mobile_phone") or "",
        "{{mobile_phone}}": user_data.get("mobile_phone") or user_data.get("phone") or "",
        "{{date_of_birth}}": user_data.get("date_of_birth") or "",
        "{{location}}": user_data.get("location") or "",
        
        # Professional
        "{{about}}": user_data.get("about") or user_data.get("professional_summary") or "",
        "{{professional_summary}}": user_data.get("professional_summary") or user_data.get("about") or "",
        "{{title}}": user_data.get("title") or "",
        "{{job_title}}": user_data.get("job_title") or "",
        
        # URLs
        "{{linkedin_url}}": user_data.get("linkedin_url") or "",
        "{{portfolio_url}}": user_data.get("portfolio_url") or "",
        "{{github_url}}": user_data.get("github_url") or "",
    }
    
    # Replace simple placeholders
    for placeholder, value in placeholder_map.items():
        rendered = rendered.replace(placeholder, str(value))
    
    # Handle dynamic sections (experience, education, skills, projects, certifications)
    rendered = render_experience_section(rendered, user_data.get("experience_summary") or [])
    rendered = render_education_section(rendered, user_data.get("education_summary") or [])
    rendered = render_skills_section(rendered, user_data.get("skills") or [])
    rendered = render_projects_section(rendered, user_data.get("projects") or [])
    rendered = render_certifications_section(rendered, user_data.get("certifications") or [])
    
    # Handle any remaining {{variable}} placeholders (replace with empty string if not found)
    rendered = re.sub(r'\{\{(\w+)\}\}', '', rendered)
    
    return rendered


def render_experience_section(template: str, experiences: List[Dict[str, Any]]) -> str:
    """Render experience section with multiple entries."""
    # Look for patterns like {{#each experience}}...{{/each}}
    pattern = r'\{\{#each\s+experience\}\}(.*?)\{\{/each\}\}'
    
    def replace_experience(match):
        item_template = match.group(1)
        items = []
        for exp in experiences:
            item = item_template
            # Replace placeholders in each experience item
            item = item.replace("{{company}}", str(exp.get("company_name") or exp.get("company") or ""))
            item = item.replace("{{title}}", str(exp.get("title") or exp.get("role") or ""))
            item = item.replace("{{role}}", str(exp.get("role") or exp.get("title") or ""))
            item = item.replace("{{from}}", str(exp.get("from") or ""))
            item = item.replace("{{end}}", str(exp.get("end") or exp.get("to") or ""))
            item = item.replace("{{description}}", str(exp.get("description") or ""))
            item = item.replace("{{contract_type}}", str(exp.get("contract_type") or exp.get("type") or ""))
            items.append(item)
        return "\n".join(items) if items else ""
    
    return re.sub(pattern, replace_experience, template, flags=re.DOTALL)


def render_education_section(template: str, education: List[Dict[str, Any]]) -> str:
    """Render education section with multiple entries."""
    pattern = r'\{\{#each\s+education\}\}(.*?)\{\{/each\}\}'
    
    def replace_education(match):
        item_template = match.group(1)
        items = []
        for edu in education:
            item = item_template
            item = item.replace("{{university}}", str(edu.get("university_name") or edu.get("university") or ""))
            item = item.replace("{{degree}}", str(edu.get("degree") or ""))
            item = item.replace("{{area_of_study}}", str(edu.get("area_of_study") or edu.get("field") or ""))
            item = item.replace("{{from}}", str(edu.get("from") or ""))
            item = item.replace("{{end}}", str(edu.get("end") or edu.get("to") or ""))
            items.append(item)
        return "\n".join(items) if items else ""
    
    return re.sub(pattern, replace_education, template, flags=re.DOTALL)


def render_skills_section(template: str, skills: List[Dict[str, Any]]) -> str:
    """Render skills section with multiple entries."""
    pattern = r'\{\{#each\s+skills\}\}(.*?)\{\{/each\}\}'
    
    def replace_skills(match):
        item_template = match.group(1)
        items = []
        for skill in skills:
            item = item_template
            item = item.replace("{{skill_name}}", str(skill.get("name") or ""))
            item = item.replace("{{skill_description}}", str(skill.get("description") or ""))
            items.append(item)
        return "\n".join(items) if items else ""
    
    return re.sub(pattern, replace_skills, template, flags=re.DOTALL)


def render_projects_section(template: str, projects: List[Dict[str, Any]]) -> str:
    """Render projects section with multiple entries."""
    pattern = r'\{\{#each\s+projects\}\}(.*?)\{\{/each\}\}'
    
    def replace_projects(match):
        item_template = match.group(1)
        items = []
        for proj in projects:
            item = item_template
            item = item.replace("{{project_name}}", str(proj.get("name") or ""))
            item = item.replace("{{project_description}}", str(proj.get("description") or ""))
            items.append(item)
        return "\n".join(items) if items else ""
    
    return re.sub(pattern, replace_projects, template, flags=re.DOTALL)


def render_certifications_section(template: str, certifications: List[Dict[str, Any]]) -> str:
    """Render certifications section with multiple entries."""
    pattern = r'\{\{#each\s+certifications\}\}(.*?)\{\{/each\}\}'
    
    def replace_certifications(match):
        item_template = match.group(1)
        items = []
        for cert in certifications:
            item = item_template
            item = item.replace("{{certification_name}}", str(cert.get("name") or ""))
            item = item.replace("{{issuer}}", str(cert.get("issuer") or ""))
            item = item.replace("{{date}}", str(cert.get("date") or ""))
            item = item.replace("{{description}}", str(cert.get("description") or ""))
            items.append(item)
        return "\n".join(items) if items else ""
    
    return re.sub(pattern, replace_certifications, template, flags=re.DOTALL)

