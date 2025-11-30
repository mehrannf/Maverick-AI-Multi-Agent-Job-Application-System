"""
Agent-to-Agent (A2A) Protocol

Enables agents to communicate with each other in a structured way.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
import json


class MessageType(Enum):
    """Types of A2A messages."""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class A2AMessage:
    """Message between agents."""
    message_id: str
    from_agent: str
    to_agent: str
    message_type: MessageType
    operation: str
    payload: Dict[str, Any]
    timestamp: datetime
    correlation_id: Optional[str] = None  # For request/response pairing
    requires_response: bool = False


class A2AProtocol:
    """Agent-to-Agent communication protocol."""
    
    def __init__(self):
        self.message_queue: List[A2AMessage] = []
        self.pending_requests: Dict[str, A2AMessage] = {}  # correlation_id -> request
        self.message_history: Dict[str, List[A2AMessage]] = {}  # agent_name -> messages
    
    def send_request(
        self,
        from_agent: str,
        to_agent: str,
        operation: str,
        payload: Dict[str, Any],
        requires_response: bool = True
    ) -> str:
        """Send a request from one agent to another."""
        message_id = f"msg_{int(datetime.now().timestamp() * 1000000)}"
        correlation_id = f"req_{int(datetime.now().timestamp() * 1000000)}"
        
        message = A2AMessage(
            message_id=message_id,
            from_agent=from_agent,
            to_agent=to_agent,
            message_type=MessageType.REQUEST,
            operation=operation,
            payload=payload,
            timestamp=datetime.now(),
            correlation_id=correlation_id,
            requires_response=requires_response
        )
        
        self.message_queue.append(message)
        
        if requires_response:
            self.pending_requests[correlation_id] = message
        
        # Add to history
        if to_agent not in self.message_history:
            self.message_history[to_agent] = []
        self.message_history[to_agent].append(message)
        
        return message_id
    
    def send_response(
        self,
        from_agent: str,
        to_agent: str,
        correlation_id: str,
        payload: Dict[str, Any],
        success: bool = True,
        error: Optional[str] = None
    ) -> str:
        """Send a response to a previous request."""
        message_id = f"msg_{int(datetime.now().timestamp() * 1000000)}"
        
        response_payload = {
            "success": success,
            "data": payload,
            "error": error
        }
        
        message = A2AMessage(
            message_id=message_id,
            from_agent=from_agent,
            to_agent=to_agent,
            message_type=MessageType.RESPONSE,
            operation="response",
            payload=response_payload,
            timestamp=datetime.now(),
            correlation_id=correlation_id,
            requires_response=False
        )
        
        self.message_queue.append(message)
        
        # Remove from pending requests
        if correlation_id in self.pending_requests:
            del self.pending_requests[correlation_id]
        
        # Add to history
        if to_agent not in self.message_history:
            self.message_history[to_agent] = []
        self.message_history[to_agent].append(message)
        
        return message_id
    
    def send_notification(
        self,
        from_agent: str,
        to_agent: str,
        operation: str,
        payload: Dict[str, Any]
    ) -> str:
        """Send a notification (one-way message)."""
        message_id = f"msg_{int(datetime.now().timestamp() * 1000000)}"
        
        message = A2AMessage(
            message_id=message_id,
            from_agent=from_agent,
            to_agent=to_agent,
            message_type=MessageType.NOTIFICATION,
            operation=operation,
            payload=payload,
            timestamp=datetime.now(),
            requires_response=False
        )
        
        self.message_queue.append(message)
        
        # Add to history
        if to_agent not in self.message_history:
            self.message_history[to_agent] = []
        self.message_history[to_agent].append(message)
        
        return message_id
    
    def get_messages_for_agent(
        self,
        agent_name: str,
        message_type: Optional[MessageType] = None
    ) -> List[A2AMessage]:
        """Get messages for a specific agent."""
        messages = self.message_history.get(agent_name, [])
        
        if message_type:
            messages = [m for m in messages if m.message_type == message_type]
        
        return messages
    
    def get_pending_requests_for_agent(self, agent_name: str) -> List[A2AMessage]:
        """Get pending requests for an agent."""
        return [
            req for req in self.pending_requests.values()
            if req.to_agent == agent_name
        ]
    
    def clear_messages(self, agent_name: Optional[str] = None):
        """Clear messages (optionally for a specific agent)."""
        if agent_name:
            if agent_name in self.message_history:
                del self.message_history[agent_name]
            # Remove from pending requests
            to_remove = [
                corr_id for corr_id, msg in self.pending_requests.items()
                if msg.to_agent == agent_name
            ]
            for corr_id in to_remove:
                del self.pending_requests[corr_id]
        else:
            self.message_queue.clear()
            self.pending_requests.clear()
            self.message_history.clear()


# Example: Agent Communication Patterns

class AgentCommunicationPatterns:
    """Common patterns for agent-to-agent communication."""
    
    def __init__(self, a2a: A2AProtocol):
        self.a2a = a2a
    
    async def request_job_analysis(
        self,
        from_agent: str,
        job_description: str
    ) -> Dict[str, Any]:
        """Request job analysis from Job Analyzer Agent."""
        message_id = self.a2a.send_request(
            from_agent=from_agent,
            to_agent="job_analyzer_agent",
            operation="analyze_job",
            payload={"job_description": job_description}
        )
        
        # In real implementation, would wait for response
        # For now, return the message ID
        return {"message_id": message_id, "status": "sent"}
    
    async def request_cv_tailoring(
        self,
        from_agent: str,
        cv_content: str,
        job_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Request CV tailoring from CV Tailoring Agent."""
        message_id = self.a2a.send_request(
            from_agent=from_agent,
            to_agent="cv_tailoring_agent",
            operation="tailor_cv",
            payload={
                "cv_content": cv_content,
                "job_analysis": job_analysis
            }
        )
        
        return {"message_id": message_id, "status": "sent"}
    
    async def notify_workflow_complete(
        self,
        from_agent: str,
        workflow_id: str,
        status: str
    ):
        """Notify other agents that a workflow is complete."""
        self.a2a.send_notification(
            from_agent=from_agent,
            to_agent="orchestrator_agent",
            operation="workflow_complete",
            payload={
                "workflow_id": workflow_id,
                "status": status
            }
        )


# Global instance
a2a_protocol = A2AProtocol()
agent_communication = AgentCommunicationPatterns(a2a_protocol)

