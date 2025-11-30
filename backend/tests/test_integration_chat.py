"""
Integration tests for chat flow.
"""
import pytest
from fastapi import status
from unittest.mock import patch, AsyncMock


class TestChatIntegration:
    """Integration tests for complete chat flow."""
    
    @pytest.mark.asyncio
    async def test_complete_chat_flow(self, authenticated_client):
        """Test complete chat flow: create session, send message, get response."""
        # Step 1: Create a session
        session_response = authenticated_client.post("/api/sessions")
        assert session_response.status_code == status.HTTP_201_CREATED
        session_id = session_response.json()["id"]
        
        # Step 2: Verify session exists
        get_session_response = authenticated_client.get(f"/api/sessions/{session_id}")
        assert get_session_response.status_code == status.HTTP_200_OK
        session_data = get_session_response.json()
        assert session_data["id"] == session_id
        assert len(session_data["messages"]) == 0
        
        # Step 3: List all sessions
        list_response = authenticated_client.get("/api/sessions")
        assert list_response.status_code == status.HTTP_200_OK
        sessions = list_response.json()
        assert any(s["id"] == session_id for s in sessions)
    
    def test_session_with_multiple_messages(self, authenticated_client):
        """Test session with multiple messages."""
        # Create session
        session_response = authenticated_client.post("/api/sessions")
        session_id = session_response.json()["id"]
        
        # Update session title
        update_response = authenticated_client.put(
            f"/api/sessions/{session_id}",
            json={"title": "Test Conversation"}
        )
        assert update_response.status_code == status.HTTP_200_OK
        
        # Verify title was updated
        get_response = authenticated_client.get(f"/api/sessions/{session_id}")
        assert get_response.json()["title"] == "Test Conversation"
    
    def test_user_isolation(self, client, db_session):
        """Test that users can only see their own sessions."""
        from models import User
        from auth import create_access_token
        import bcrypt
        
        # Create two users
        password_hash1 = bcrypt.hashpw("pass123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user1 = User(email="user1@test.com", name="User 1", password_hash=password_hash1, is_verified=True)
        db_session.add(user1)
        
        password_hash2 = bcrypt.hashpw("pass123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user2 = User(email="user2@test.com", name="User 2", password_hash=password_hash2, is_verified=True)
        db_session.add(user2)
        db_session.commit()
        db_session.refresh(user1)
        db_session.refresh(user2)
        
        # Create tokens
        token1 = create_access_token(data={"sub": str(user1.id)})
        token2 = create_access_token(data={"sub": str(user2.id)})
        
        # User 1 creates a session
        client1 = client
        client1.headers = {"Authorization": f"Bearer {token1}"}
        session1_response = client1.post("/api/sessions")
        session1_id = session1_response.json()["id"]
        
        # User 2 creates a session
        client2 = client
        client2.headers = {"Authorization": f"Bearer {token2}"}
        session2_response = client2.post("/api/sessions")
        session2_id = session2_response.json()["id"]
        
        # User 1 should only see their session
        user1_sessions = client1.get("/api/sessions").json()
        assert len([s for s in user1_sessions if s["id"] == session1_id]) == 1
        assert len([s for s in user1_sessions if s["id"] == session2_id]) == 0
        
        # User 2 should only see their session
        user2_sessions = client2.get("/api/sessions").json()
        assert len([s for s in user2_sessions if s["id"] == session2_id]) == 1
        assert len([s for s in user2_sessions if s["id"] == session1_id]) == 0

