"""
Observability System for ADK Agents

Provides:
1. Structured Logging
2. Distributed Tracing
3. Metrics Collection
"""

import logging
import time
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from functools import wraps
from contextlib import contextmanager
from dataclasses import dataclass, asdict
from collections import defaultdict


# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class TraceSpan:
    """Represents a single trace span."""
    span_id: str
    parent_span_id: Optional[str]
    operation_name: str
    agent_name: str
    start_time: float
    end_time: Optional[float]
    duration_ms: Optional[float]
    status: str  # "success", "error", "timeout"
    metadata: Dict[str, Any]
    error: Optional[str] = None


@dataclass
class AgentMetric:
    """Represents agent performance metrics."""
    agent_name: str
    operation: str
    timestamp: datetime
    input_tokens: int
    output_tokens: int
    duration_ms: float
    success: bool
    cost_usd: float
    metadata: Dict[str, Any]


class Tracer:
    """Distributed tracing for agent operations."""
    
    def __init__(self):
        self.traces: Dict[str, List[TraceSpan]] = {}
        self.active_spans: Dict[str, TraceSpan] = {}
    
    @contextmanager
    def span(
        self,
        trace_id: str,
        operation_name: str,
        agent_name: str,
        parent_span_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Create a trace span context manager."""
        span_id = f"span_{int(time.time() * 1000000)}"
        start_time = time.time()
        
        span = TraceSpan(
            span_id=span_id,
            parent_span_id=parent_span_id,
            operation_name=operation_name,
            agent_name=agent_name,
            start_time=start_time,
            end_time=None,
            duration_ms=None,
            status="success",
            metadata=metadata or {}
        )
        
        self.active_spans[span_id] = span
        
        if trace_id not in self.traces:
            self.traces[trace_id] = []
        
        try:
            yield span_id
            span.status = "success"
        except Exception as e:
            span.status = "error"
            span.error = str(e)
            raise
        finally:
            span.end_time = time.time()
            span.duration_ms = (span.end_time - span.start_time) * 1000
            self.traces[trace_id].append(span)
            del self.active_spans[span_id]
    
    def get_trace(self, trace_id: str) -> List[TraceSpan]:
        """Get all spans for a trace."""
        return self.traces.get(trace_id, [])
    
    def get_trace_summary(self, trace_id: str) -> Dict[str, Any]:
        """Get summary of a trace."""
        spans = self.get_trace(trace_id)
        if not spans:
            return {"error": "Trace not found"}
        
        total_duration = sum(s.duration_ms or 0 for s in spans)
        success_count = sum(1 for s in spans if s.status == "success")
        error_count = len(spans) - success_count
        
        return {
            "trace_id": trace_id,
            "total_spans": len(spans),
            "total_duration_ms": total_duration,
            "success_count": success_count,
            "error_count": error_count,
            "spans": [asdict(s) for s in spans]
        }


class MetricsCollector:
    """Collects and aggregates agent metrics."""
    
    def __init__(self):
        self.metrics: List[AgentMetric] = []
        self.aggregated: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "total_tokens": 0,
            "total_cost": 0.0,
            "total_duration": 0.0,
            "success_count": 0,
            "error_count": 0
        })
    
    def record_metric(
        self,
        agent_name: str,
        operation: str,
        input_tokens: int,
        output_tokens: int,
        duration_ms: float,
        success: bool,
        cost_usd: float,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Record a metric."""
        metric = AgentMetric(
            agent_name=agent_name,
            operation=operation,
            timestamp=datetime.now(),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            duration_ms=duration_ms,
            success=success,
            cost_usd=cost_usd,
            metadata=metadata or {}
        )
        
        self.metrics.append(metric)
        
        # Aggregate
        key = f"{agent_name}:{operation}"
        self.aggregated[key]["count"] += 1
        self.aggregated[key]["total_tokens"] += input_tokens + output_tokens
        self.aggregated[key]["total_cost"] += cost_usd
        self.aggregated[key]["total_duration"] += duration_ms
        if success:
            self.aggregated[key]["success_count"] += 1
        else:
            self.aggregated[key]["error_count"] += 1
    
    def get_agent_stats(self, agent_name: str) -> Dict[str, Any]:
        """Get statistics for a specific agent."""
        agent_metrics = [m for m in self.metrics if m.agent_name == agent_name]
        if not agent_metrics:
            return {"error": "No metrics found for agent"}
        
        total_tokens = sum(m.input_tokens + m.output_tokens for m in agent_metrics)
        total_cost = sum(m.cost_usd for m in agent_metrics)
        total_duration = sum(m.duration_ms for m in agent_metrics)
        success_count = sum(1 for m in agent_metrics if m.success)
        
        return {
            "agent_name": agent_name,
            "total_operations": len(agent_metrics),
            "success_count": success_count,
            "error_count": len(agent_metrics) - success_count,
            "success_rate": success_count / len(agent_metrics) * 100 if agent_metrics else 0,
            "total_tokens": total_tokens,
            "total_cost_usd": round(total_cost, 4),
            "avg_duration_ms": round(total_duration / len(agent_metrics), 2),
            "avg_tokens_per_operation": round(total_tokens / len(agent_metrics), 2),
            "avg_cost_per_operation": round(total_cost / len(agent_metrics), 4)
        }
    
    def get_all_stats(self) -> Dict[str, Any]:
        """Get statistics for all agents."""
        agents = set(m.agent_name for m in self.metrics)
        return {
            agent: self.get_agent_stats(agent)
            for agent in agents
        }


class StructuredLogger:
    """Structured logging for agents."""
    
    @staticmethod
    def log_agent_call(
        agent_name: str,
        operation: str,
        input_data: Dict[str, Any],
        output_data: Optional[Dict[str, Any]] = None,
        duration_ms: Optional[float] = None,
        success: bool = True,
        error: Optional[str] = None
    ):
        """Log an agent call with structured data."""
        log_data = {
            "event": "agent_call",
            "agent": agent_name,
            "operation": operation,
            "timestamp": datetime.now().isoformat(),
            "input": input_data,
            "success": success,
            "duration_ms": duration_ms
        }
        
        if output_data:
            log_data["output"] = output_data
        
        if error:
            log_data["error"] = error
        
        logger.info(json.dumps(log_data, default=str))
    
    @staticmethod
    def log_workflow(
        workflow_id: str,
        status: str,
        steps: List[Dict[str, Any]],
        total_duration_ms: float,
        total_tokens: int
    ):
        """Log a workflow execution."""
        log_data = {
            "event": "workflow_execution",
            "workflow_id": workflow_id,
            "status": status,
            "steps": steps,
            "total_duration_ms": total_duration_ms,
            "total_tokens": total_tokens,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(json.dumps(log_data, default=str))
    
    @staticmethod
    def log_error(
        agent_name: str,
        operation: str,
        error: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Log an error."""
        log_data = {
            "event": "error",
            "agent": agent_name,
            "operation": operation,
            "error": error,
            "context": context or {},
            "timestamp": datetime.now().isoformat()
        }
        
        logger.error(json.dumps(log_data, default=str))


# Global instances
tracer = Tracer()
metrics_collector = MetricsCollector()
structured_logger = StructuredLogger()


def trace_agent_operation(agent_name: str, operation_name: str):
    """Decorator to trace agent operations."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            trace_id = kwargs.get('trace_id', f"trace_{int(time.time() * 1000000)}")
            start_time = time.time()
            
            with tracer.span(trace_id, operation_name, agent_name):
                try:
                    result = await func(*args, **kwargs)
                    duration_ms = (time.time() - start_time) * 1000
                    
                    # Log success
                    structured_logger.log_agent_call(
                        agent_name=agent_name,
                        operation=operation_name,
                        input_data={"args": str(args), "kwargs": str(kwargs)},
                        output_data={"result": str(result)[:200]} if result else None,
                        duration_ms=duration_ms,
                        success=True
                    )
                    
                    return result
                except Exception as e:
                    duration_ms = (time.time() - start_time) * 1000
                    
                    # Log error
                    structured_logger.log_error(
                        agent_name=agent_name,
                        operation=operation_name,
                        error=str(e),
                        context={"args": str(args), "kwargs": str(kwargs)}
                    )
                    
                    raise
        
        return wrapper
    return decorator

