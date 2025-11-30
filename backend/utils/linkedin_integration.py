"""
LinkedIn integration utilities.

This module provides functions to:
- Extract profile data from LinkedIn
- Lookup HR profiles
- Parse job posting URLs
- Integrate with LinkedIn API
"""

import re
import json
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse, parse_qs
import httpx


class LinkedInIntegration:
    """LinkedIn integration utilities."""
    
    def __init__(self, access_token: Optional[str] = None):
        """
        Initialize LinkedIn integration.
        
        Args:
            access_token: Optional LinkedIn API access token
        """
        self.access_token = access_token
        self.api_base_url = "https://api.linkedin.com/v2"
    
    def parse_linkedin_url(self, url: str) -> Dict[str, Any]:
        """
        Parse LinkedIn URL to extract type and identifier.
        
        Supports:
        - Profile URLs: https://www.linkedin.com/in/username/
        - Job URLs: https://www.linkedin.com/jobs/view/123456/
        - Company URLs: https://www.linkedin.com/company/companyname/
        """
        parsed = urlparse(url)
        
        if "linkedin.com" not in parsed.netloc:
            raise ValueError("Invalid LinkedIn URL")
        
        path_parts = [p for p in parsed.path.split('/') if p]
        
        result = {
            "url": url,
            "type": "unknown",
            "identifier": None,
            "username": None
        }
        
        if len(path_parts) >= 2:
            if path_parts[0] == "in":
                # Profile URL: /in/username/
                result["type"] = "profile"
                result["username"] = path_parts[1]
                result["identifier"] = path_parts[1]
            elif path_parts[0] == "jobs" and path_parts[1] == "view":
                # Job URL: /jobs/view/123456/
                result["type"] = "job"
                result["identifier"] = path_parts[2] if len(path_parts) > 2 else None
            elif path_parts[0] == "company":
                # Company URL: /company/companyname/
                result["type"] = "company"
                result["identifier"] = path_parts[1]
            elif path_parts[0] == "jobs" and "search" in url:
                # Job search URL
                result["type"] = "job_search"
                # Extract job ID from query params if available
                query_params = parse_qs(parsed.query)
                if "currentJobId" in query_params:
                    result["identifier"] = query_params["currentJobId"][0]
        
        return result
    
    async def get_profile_data(self, profile_url: Optional[str] = None, profile_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get LinkedIn profile data using API.
        
        Args:
            profile_url: LinkedIn profile URL
            profile_id: LinkedIn profile ID (if known)
        
        Returns:
            Dictionary with profile data
        """
        if not self.access_token:
            raise ValueError("LinkedIn access token required")
        
        # If URL provided, extract profile ID
        if profile_url and not profile_id:
            parsed = self.parse_linkedin_url(profile_url)
            if parsed["type"] != "profile":
                raise ValueError("URL is not a LinkedIn profile URL")
            profile_id = parsed["identifier"]
        
        if not profile_id:
            raise ValueError("Either profile_url or profile_id required")
        
        try:
            # LinkedIn API v2 endpoint for profile
            # Note: This requires proper API setup and permissions
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
                
                # Get basic profile info
                response = await client.get(
                    f"{self.api_base_url}/people/(id:{profile_id})",
                    headers=headers,
                    params={
                        "projection": "(id,firstName,lastName,headline,summary,positions,educations,skills)"
                    }
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    raise Exception(f"LinkedIn API error: {response.status_code} - {response.text}")
                    
        except httpx.RequestError as e:
            raise Exception(f"Error fetching LinkedIn profile: {str(e)}")
    
    async def get_job_posting_data(self, job_url: str) -> Dict[str, Any]:
        """
        Extract job posting data from LinkedIn job URL.
        
        Args:
            job_url: LinkedIn job posting URL
        
        Returns:
            Dictionary with job posting data
        """
        parsed = self.parse_linkedin_url(job_url)
        
        if parsed["type"] != "job":
            raise ValueError("URL is not a LinkedIn job posting URL")
        
        job_id = parsed["identifier"]
        
        if not job_id:
            raise ValueError("Could not extract job ID from URL")
        
        # For now, return parsed data
        # In production, would fetch from LinkedIn API
        return {
            "job_id": job_id,
            "job_url": job_url,
            "source": "linkedin",
            "parsed_url": parsed
        }
    
    async def lookup_hr_profile(
        self,
        company_name: str,
        job_title: Optional[str] = None,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Lookup HR/recruiter profiles for a company.
        
        Args:
            company_name: Company name
            job_title: Optional job title filter (e.g., "Talent Acquisition", "Recruiter")
            location: Optional location filter
        
        Returns:
            List of HR profile data
        """
        if not self.access_token:
            raise ValueError("LinkedIn access token required")
        
        try:
            # LinkedIn API search for people
            # Note: This requires proper API setup and permissions
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                }
                
                # Build search query
                search_query = f"{company_name}"
                if job_title:
                    search_query += f" {job_title}"
                if location:
                    search_query += f" {location}"
                
                # LinkedIn People Search API
                # Note: This is a simplified example - actual implementation would use proper search API
                response = await client.get(
                    f"{self.api_base_url}/peopleSearch",
                    headers=headers,
                    params={
                        "q": search_query,
                        "filters": json.dumps({
                            "currentCompany": company_name,
                            "title": job_title or "Talent Acquisition|Recruiter|HR"
                        })
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("elements", [])
                else:
                    # Return empty list if API not available
                    return []
                    
        except Exception as e:
            # Return empty list if lookup fails
            return []
    
    def extract_profile_from_text(self, profile_text: str) -> Dict[str, Any]:
        """
        Extract profile data from LinkedIn profile text (scraped or copied).
        
        This is a fallback when API is not available.
        """
        # Use Profile Manager Agent to parse the text
        # This will be called from the API endpoint
        return {
            "raw_text": profile_text,
            "extraction_method": "text_parsing"
        }
    
    def extract_job_from_url(self, job_url: str) -> Dict[str, Any]:
        """
        Extract job information from LinkedIn job URL.
        
        Returns basic info that can be extracted from URL structure.
        """
        parsed = self.parse_linkedin_url(job_url)
        
        return {
            "job_url": job_url,
            "job_id": parsed.get("identifier"),
            "source": "linkedin",
            "parsed_data": parsed
        }


# Helper function to create LinkedIn integration instance
def create_linkedin_integration(access_token: Optional[str] = None) -> LinkedInIntegration:
    """Create LinkedIn integration instance."""
    return LinkedInIntegration(access_token=access_token)

