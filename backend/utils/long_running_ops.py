"""
Long-Running Operations with Pause/Resume

Enables agents to handle long-running workflows that can be paused and resumed.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict
import json
import pickle
import base64
from sqlalchemy.orm import Session
from models import User, JobDescription


class OperationStatus(Enum):
    """Status of a long-running operation."""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class OperationState:
    """State of a long-running operation."""
    operation_id: str
    user_id: int
    operation_type: str  # "batch_job_processing", "cv_generation", etc.
    status: OperationStatus
    current_step: int
    total_steps: int
    progress_percentage: float
    state_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    paused_at: Optional[datetime] = None
    resumed_at: Optional[datetime] = None
    error: Optional[str] = None


class LongRunningOperationManager:
    """Manages long-running operations with pause/resume capability."""
    
    def __init__(self, db: Session):
        self.db = db
        self.operations: Dict[str, OperationState] = {}
    
    def create_operation(
        self,
        user_id: int,
        operation_type: str,
        total_steps: int,
        initial_state: Dict[str, Any]
    ) -> str:
        """Create a new long-running operation."""
        operation_id = f"op_{user_id}_{operation_type}_{int(datetime.now().timestamp())}"
        
        operation = OperationState(
            operation_id=operation_id,
            user_id=user_id,
            operation_type=operation_type,
            status=OperationStatus.PENDING,
            current_step=0,
            total_steps=total_steps,
            progress_percentage=0.0,
            state_data=initial_state,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.operations[operation_id] = operation
        return operation_id
    
    def start_operation(self, operation_id: str) -> bool:
        """Start an operation."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        if operation.status == OperationStatus.PENDING:
            operation.status = OperationStatus.RUNNING
            operation.updated_at = datetime.now()
            return True
        
        return False
    
    def pause_operation(self, operation_id: str) -> bool:
        """Pause a running operation."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        if operation.status == OperationStatus.RUNNING:
            operation.status = OperationStatus.PAUSED
            operation.paused_at = datetime.now()
            operation.updated_at = datetime.now()
            return True
        
        return False
    
    def resume_operation(self, operation_id: str) -> bool:
        """Resume a paused operation."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        if operation.status == OperationStatus.PAUSED:
            operation.status = OperationStatus.RUNNING
            operation.resumed_at = datetime.now()
            operation.updated_at = datetime.now()
            return True
        
        return False
    
    def update_progress(
        self,
        operation_id: str,
        current_step: int,
        state_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update operation progress."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        if operation.status == OperationStatus.RUNNING:
            operation.current_step = current_step
            operation.progress_percentage = (current_step / operation.total_steps) * 100
            
            if state_data:
                operation.state_data.update(state_data)
            
            operation.updated_at = datetime.now()
            return True
        
        return False
    
    def complete_operation(
        self,
        operation_id: str,
        final_state: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Mark an operation as completed."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        operation.status = OperationStatus.COMPLETED
        operation.current_step = operation.total_steps
        operation.progress_percentage = 100.0
        
        if final_state:
            operation.state_data.update(final_state)
        
        operation.updated_at = datetime.now()
        return True
    
    def fail_operation(self, operation_id: str, error: str) -> bool:
        """Mark an operation as failed."""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        operation.status = OperationStatus.FAILED
        operation.error = error
        operation.updated_at = datetime.now()
        return True
    
    def get_operation(self, operation_id: str) -> Optional[OperationState]:
        """Get operation state."""
        return self.operations.get(operation_id)
    
    def get_user_operations(
        self,
        user_id: int,
        status: Optional[OperationStatus] = None
    ) -> List[OperationState]:
        """Get all operations for a user."""
        user_ops = [
            op for op in self.operations.values()
            if op.user_id == user_id
        ]
        
        if status:
            user_ops = [op for op in user_ops if op.status == status]
        
        return sorted(user_ops, key=lambda op: op.created_at, reverse=True)
    
    def serialize_state(self, operation_id: str) -> str:
        """Serialize operation state for storage."""
        if operation_id not in self.operations:
            return ""
        
        operation = self.operations[operation_id]
        state_dict = asdict(operation)
        state_dict["status"] = operation.status.value
        state_dict["created_at"] = operation.created_at.isoformat()
        state_dict["updated_at"] = operation.updated_at.isoformat()
        if operation.paused_at:
            state_dict["paused_at"] = operation.paused_at.isoformat()
        if operation.resumed_at:
            state_dict["resumed_at"] = operation.resumed_at.isoformat()
        
        return json.dumps(state_dict)
    
    def deserialize_state(self, serialized: str) -> Optional[OperationState]:
        """Deserialize operation state from storage."""
        try:
            state_dict = json.loads(serialized)
            state_dict["status"] = OperationStatus(state_dict["status"])
            state_dict["created_at"] = datetime.fromisoformat(state_dict["created_at"])
            state_dict["updated_at"] = datetime.fromisoformat(state_dict["updated_at"])
            if state_dict.get("paused_at"):
                state_dict["paused_at"] = datetime.fromisoformat(state_dict["paused_at"])
            if state_dict.get("resumed_at"):
                state_dict["resumed_at"] = datetime.fromisoformat(state_dict["resumed_at"])
            
            return OperationState(**state_dict)
        except Exception as e:
            print(f"Error deserializing state: {e}")
            return None

