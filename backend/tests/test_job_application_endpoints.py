"""
Unit tests for job application endpoints.
"""
import pytest
from fastapi import status


class TestJobApplicationEndpoints:
    """Test job application endpoints."""
    
    def test_get_profile(self, authenticated_client):
        """Test getting user profile."""
        response = authenticated_client.get("/api/job-application/profile")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "user_id" in data
    
    def test_update_profile(self, authenticated_client):
        """Test updating user profile."""
        response = authenticated_client.put(
            "/api/job-application/profile",
            json={
                "full_name": "Test User",
                "location": "San Francisco, CA",
                "professional_summary": "Experienced developer"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["full_name"] == "Test User"
        assert data["location"] == "San Francisco, CA"
    
    def test_create_job_description(self, authenticated_client):
        """Test creating a job description."""
        response = authenticated_client.post(
            "/api/job-application/jobs",
            json={
                "title": "Software Engineer",
                "company": "Tech Corp",
                "description": "We are looking for a software engineer...",
                "status": "active"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == "Software Engineer"
        assert data["company"] == "Tech Corp"
    
    def test_list_job_descriptions(self, authenticated_client):
        """Test listing job descriptions."""
        # Create a job first
        authenticated_client.post(
            "/api/job-application/jobs",
            json={
                "title": "Software Engineer",
                "company": "Tech Corp",
                "description": "Job description",
                "status": "active"
            }
        )
        
        response = authenticated_client.get("/api/job-application/jobs")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_job_description(self, authenticated_client):
        """Test getting a specific job description."""
        # Create a job
        create_response = authenticated_client.post(
            "/api/job-application/jobs",
            json={
                "title": "Software Engineer",
                "company": "Tech Corp",
                "description": "Job description",
                "status": "active"
            }
        )
        job_id = create_response.json()["id"]
        
        # Get the job
        response = authenticated_client.get(f"/api/job-application/jobs/{job_id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == job_id
        assert data["title"] == "Software Engineer"
    
    def test_delete_job_description(self, authenticated_client):
        """Test deleting a job description."""
        # Create a job
        create_response = authenticated_client.post(
            "/api/job-application/jobs",
            json={
                "title": "Software Engineer",
                "company": "Tech Corp",
                "description": "Job description",
                "status": "active"
            }
        )
        job_id = create_response.json()["id"]
        
        # Delete the job
        response = authenticated_client.delete(f"/api/job-application/jobs/{job_id}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify it's deleted
        get_response = authenticated_client.get(f"/api/job-application/jobs/{job_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_cv_templates(self, authenticated_client):
        """Test getting CV templates."""
        response = authenticated_client.get("/api/job-application/cv-templates")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_document_templates(self, authenticated_client):
        """Test getting document templates."""
        response = authenticated_client.get("/api/job-application/document-templates")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

