"""
Memory Bank for Long-Term Agent Memory

Stores and retrieves long-term memories for agents:
- User preferences
- Past job applications
- Successful strategies
- Learning from feedback
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import json
from sqlalchemy.orm import Session
from models import UserProfile, JobDescription, CV, GeneratedDocument


@dataclass
class Memory:
    """Represents a single memory."""
    memory_id: str
    user_id: int
    category: str  # "preference", "application", "strategy", "feedback"
    content: Dict[str, Any]
    importance: float  # 0.0 to 1.0
    created_at: datetime
    last_accessed: datetime
    access_count: int


class MemoryBank:
    """Long-term memory storage for agents."""
    
    def __init__(self, db: Session):
        self.db = db
        self.memories: Dict[str, List[Memory]] = {}  # In-memory cache
    
    def store_preference(
        self,
        user_id: int,
        preference_type: str,
        preference_value: Any,
        importance: float = 0.7
    ) -> str:
        """Store a user preference."""
        memory_id = f"pref_{user_id}_{preference_type}_{int(datetime.now().timestamp())}"
        
        memory = Memory(
            memory_id=memory_id,
            user_id=user_id,
            category="preference",
            content={
                "type": preference_type,
                "value": preference_value
            },
            importance=importance,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=0
        )
        
        if user_id not in self.memories:
            self.memories[user_id] = []
        self.memories[user_id].append(memory)
        
        return memory_id
    
    def store_application_experience(
        self,
        user_id: int,
        job_id: int,
        job_title: str,
        company: str,
        outcome: str,  # "success", "rejected", "no_response"
        feedback: Optional[str] = None,
        importance: float = 0.8
    ) -> str:
        """Store experience from a job application."""
        memory_id = f"app_{user_id}_{job_id}_{int(datetime.now().timestamp())}"
        
        memory = Memory(
            memory_id=memory_id,
            user_id=user_id,
            category="application",
            content={
                "job_id": job_id,
                "job_title": job_title,
                "company": company,
                "outcome": outcome,
                "feedback": feedback
            },
            importance=importance,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=0
        )
        
        if user_id not in self.memories:
            self.memories[user_id] = []
        self.memories[user_id].append(memory)
        
        return memory_id
    
    def store_strategy(
        self,
        user_id: int,
        strategy_name: str,
        strategy_details: Dict[str, Any],
        success_rate: float,
        importance: float = 0.9
    ) -> str:
        """Store a successful strategy."""
        memory_id = f"strat_{user_id}_{strategy_name}_{int(datetime.now().timestamp())}"
        
        memory = Memory(
            memory_id=memory_id,
            user_id=user_id,
            category="strategy",
            content={
                "name": strategy_name,
                "details": strategy_details,
                "success_rate": success_rate
            },
            importance=importance,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=0
        )
        
        if user_id not in self.memories:
            self.memories[user_id] = []
        self.memories[user_id].append(memory)
        
        return memory_id
    
    def retrieve_memories(
        self,
        user_id: int,
        category: Optional[str] = None,
        min_importance: float = 0.0,
        limit: int = 10
    ) -> List[Memory]:
        """Retrieve memories for a user."""
        user_memories = self.memories.get(user_id, [])
        
        # Filter by category
        if category:
            user_memories = [m for m in user_memories if m.category == category]
        
        # Filter by importance
        user_memories = [m for m in user_memories if m.importance >= min_importance]
        
        # Sort by importance and recency
        user_memories.sort(key=lambda m: (m.importance, m.last_accessed), reverse=True)
        
        # Update access info
        for memory in user_memories[:limit]:
            memory.last_accessed = datetime.now()
            memory.access_count += 1
        
        return user_memories[:limit]
    
    def get_user_preferences(self, user_id: int) -> Dict[str, Any]:
        """Get all user preferences."""
        preferences = self.retrieve_memories(user_id, category="preference")
        return {
            pref.content["type"]: pref.content["value"]
            for pref in preferences
        }
    
    def get_past_applications(self, user_id: int, limit: int = 5) -> List[Dict[str, Any]]:
        """Get past job applications."""
        applications = self.retrieve_memories(user_id, category="application", limit=limit)
        return [asdict(app) for app in applications]
    
    def get_successful_strategies(self, user_id: int) -> List[Dict[str, Any]]:
        """Get successful strategies."""
        strategies = self.retrieve_memories(user_id, category="strategy", min_importance=0.7)
        return [asdict(strat) for strat in strategies]
    
    def learn_from_application(
        self,
        user_id: int,
        job_id: int,
        job_title: str,
        company: str,
        outcome: str,
        cv_used: Optional[str] = None,
        cover_letter_used: Optional[str] = None
    ):
        """Learn from application outcome and update strategies."""
        # Store application experience
        self.store_application_experience(
            user_id=user_id,
            job_id=job_id,
            job_title=job_title,
            company=company,
            outcome=outcome
        )
        
        # If successful, store as successful strategy
        if outcome == "success":
            self.store_strategy(
                user_id=user_id,
                strategy_name=f"successful_application_{job_title}",
                strategy_details={
                    "job_title": job_title,
                    "company": company,
                    "cv_used": cv_used[:100] if cv_used else None,
                    "cover_letter_used": cover_letter_used[:100] if cover_letter_used else None
                },
                success_rate=1.0,
                importance=0.9
            )
    
    def get_context_for_agent(
        self,
        user_id: int,
        agent_name: str
    ) -> Dict[str, Any]:
        """Get relevant context for an agent based on memories."""
        context = {
            "preferences": self.get_user_preferences(user_id),
            "past_applications": self.get_past_applications(user_id, limit=3),
            "successful_strategies": self.get_successful_strategies(user_id)
        }
        
        # Agent-specific context
        if agent_name == "cv_tailoring_agent":
            # Add preferences about CV style
            context["cv_preferences"] = context["preferences"].get("cv_style", {})
        
        elif agent_name == "cover_letter_agent":
            # Add preferences about cover letter tone
            context["cover_letter_preferences"] = context["preferences"].get("cover_letter_tone", "professional")
        
        elif agent_name == "job_analyzer_agent":
            # Add past successful job matches
            successful_jobs = [
                app["content"]["job_title"]
                for app in context["past_applications"]
                if app["content"].get("outcome") == "success"
            ]
            context["successful_job_types"] = successful_jobs
        
        return context

