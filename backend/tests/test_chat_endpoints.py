"""
Unit tests for chat endpoints.
"""
import pytest
from fastapi import status
from unittest.mock import patch, AsyncMock


class TestChatEndpoints:
    """Test chat-related endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_create_session(self, authenticated_client):
        """Test creating a new chat session."""
        response = authenticated_client.post("/api/sessions")
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "id" in data
        assert "title" in data
        assert "created_at" in data
    
    def test_list_sessions(self, authenticated_client, test_user):
        """Test listing user sessions."""
        # Create a session first
        authenticated_client.post("/api/sessions")
        
        response = authenticated_client.get("/api/sessions")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_session_detail(self, authenticated_client):
        """Test getting session details."""
        # Create a session
        create_response = authenticated_client.post("/api/sessions")
        session_id = create_response.json()["id"]
        
        # Get session details
        response = authenticated_client.get(f"/api/sessions/{session_id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == session_id
        assert "messages" in data
    
    def test_update_session_title(self, authenticated_client):
        """Test updating session title."""
        # Create a session
        create_response = authenticated_client.post("/api/sessions")
        session_id = create_response.json()["id"]
        
        # Update title
        response = authenticated_client.put(
            f"/api/sessions/{session_id}",
            json={"title": "Updated Title"}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == "Updated Title"
    
    def test_delete_session(self, authenticated_client):
        """Test deleting a session."""
        # Create a session
        create_response = authenticated_client.post("/api/sessions")
        session_id = create_response.json()["id"]
        
        # Delete session
        response = authenticated_client.delete(f"/api/sessions/{session_id}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify it's deleted
        get_response = authenticated_client.get(f"/api/sessions/{session_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_chat_requires_auth(self, client):
        """Test that chat endpoint requires authentication."""
        response = client.post(
            "/chat",
            json={"message": "Hello", "session_id": None}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

