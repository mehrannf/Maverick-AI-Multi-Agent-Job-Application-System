"""
Token usage tracking and cost analysis utilities.

This module provides functions to:
- Track token usage per agent, user, and operation
- Calculate costs based on token usage
- Store token usage history
- Generate cost reports
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
from sqlalchemy.orm import Session
from models import User
from database import get_db

# Token pricing (Gemini Pro pricing as of 2024)
# These are approximate and should be updated based on actual pricing
TOKEN_PRICING = {
    'input': 0.0000005,  # $0.50 per 1M tokens
    'output': 0.0000015,  # $1.50 per 1M tokens
}


class TokenTracker:
    """Tracks token usage and calculates costs."""
    
    def __init__(self):
        """Initialize the token tracker."""
        self.usage_history: List[Dict[str, Any]] = []
        self.agent_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'total_input_tokens': 0,
            'total_output_tokens': 0,
            'total_cost': 0.0,
            'call_count': 0
        })
        self.user_stats: Dict[int, Dict[str, Any]] = defaultdict(lambda: {
            'total_input_tokens': 0,
            'total_output_tokens': 0,
            'total_cost': 0.0,
            'call_count': 0
        })
    
    def record_usage(
        self,
        agent_name: str,
        input_tokens: int,
        output_tokens: int,
        user_id: Optional[int] = None,
        operation: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Record token usage for an agent call.
        
        Args:
            agent_name: Name of the agent
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            user_id: Optional user ID
            operation: Optional operation name
            metadata: Optional metadata
            
        Returns:
            Usage record with cost calculation
        """
        cost = self._calculate_cost(input_tokens, output_tokens)
        
        record = {
            'timestamp': datetime.now(),
            'agent_name': agent_name,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': input_tokens + output_tokens,
            'cost': cost,
            'user_id': user_id,
            'operation': operation,
            'metadata': metadata or {}
        }
        
        # Add to history
        self.usage_history.append(record)
        
        # Update agent stats
        self.agent_stats[agent_name]['total_input_tokens'] += input_tokens
        self.agent_stats[agent_name]['total_output_tokens'] += output_tokens
        self.agent_stats[agent_name]['total_cost'] += cost
        self.agent_stats[agent_name]['call_count'] += 1
        
        # Update user stats
        if user_id:
            self.user_stats[user_id]['total_input_tokens'] += input_tokens
            self.user_stats[user_id]['total_output_tokens'] += output_tokens
            self.user_stats[user_id]['total_cost'] += cost
            self.user_stats[user_id]['call_count'] += 1
        
        return record
    
    def _calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost based on token usage."""
        input_cost = input_tokens * TOKEN_PRICING['input']
        output_cost = output_tokens * TOKEN_PRICING['output']
        return input_cost + output_cost
    
    def get_agent_stats(self, agent_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get statistics for an agent or all agents.
        
        Args:
            agent_name: Optional agent name to filter by
            
        Returns:
            Statistics dictionary
        """
        if agent_name:
            stats = self.agent_stats.get(agent_name, {})
            return {
                **stats,
                'average_tokens_per_call': (
                    (stats['total_input_tokens'] + stats['total_output_tokens']) / stats['call_count']
                    if stats['call_count'] > 0 else 0
                ),
                'average_cost_per_call': (
                    stats['total_cost'] / stats['call_count']
                    if stats['call_count'] > 0 else 0
                )
            }
        else:
            # Aggregate stats for all agents
            total_input = sum(s['total_input_tokens'] for s in self.agent_stats.values())
            total_output = sum(s['total_output_tokens'] for s in self.agent_stats.values())
            total_cost = sum(s['total_cost'] for s in self.agent_stats.values())
            total_calls = sum(s['call_count'] for s in self.agent_stats.values())
            
            return {
                'total_input_tokens': total_input,
                'total_output_tokens': total_output,
                'total_tokens': total_input + total_output,
                'total_cost': total_cost,
                'total_calls': total_calls,
                'average_tokens_per_call': (
                    (total_input + total_output) / total_calls if total_calls > 0 else 0
                ),
                'average_cost_per_call': (
                    total_cost / total_calls if total_calls > 0 else 0
                ),
                'agents': {
                    name: self.get_agent_stats(name) for name in self.agent_stats.keys()
                }
            }
    
    def get_user_stats(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get statistics for a user or all users.
        
        Args:
            user_id: Optional user ID to filter by
            
        Returns:
            Statistics dictionary
        """
        if user_id:
            stats = self.user_stats.get(user_id, {})
            return {
                **stats,
                'average_tokens_per_call': (
                    (stats['total_input_tokens'] + stats['total_output_tokens']) / stats['call_count']
                    if stats['call_count'] > 0 else 0
                ),
                'average_cost_per_call': (
                    stats['total_cost'] / stats['call_count']
                    if stats['call_count'] > 0 else 0
                )
            }
        else:
            # Aggregate stats for all users
            total_input = sum(s['total_input_tokens'] for s in self.user_stats.values())
            total_output = sum(s['total_output_tokens'] for s in self.user_stats.values())
            total_cost = sum(s['total_cost'] for s in self.user_stats.values())
            total_calls = sum(s['call_count'] for s in self.user_stats.values())
            
            return {
                'total_input_tokens': total_input,
                'total_output_tokens': total_output,
                'total_tokens': total_input + total_output,
                'total_cost': total_cost,
                'total_calls': total_calls,
                'average_tokens_per_call': (
                    (total_input + total_output) / total_calls if total_calls > 0 else 0
                ),
                'average_cost_per_call': (
                    total_cost / total_calls if total_calls > 0 else 0
                ),
                'user_count': len(self.user_stats)
            }
    
    def get_usage_history(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        agent_name: Optional[str] = None,
        user_id: Optional[int] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get usage history with filters.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            agent_name: Optional agent name filter
            user_id: Optional user ID filter
            limit: Maximum number of records to return
            
        Returns:
            List of usage records
        """
        filtered = self.usage_history
        
        if start_date:
            filtered = [r for r in filtered if r['timestamp'] >= start_date]
        if end_date:
            filtered = [r for r in filtered if r['timestamp'] <= end_date]
        if agent_name:
            filtered = [r for r in filtered if r['agent_name'] == agent_name]
        if user_id:
            filtered = [r for r in filtered if r['user_id'] == user_id]
        
        # Sort by timestamp descending
        filtered.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return filtered[:limit]
    
    def get_cost_summary(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get cost summary for a time period.
        
        Args:
            start_date: Optional start date
            end_date: Optional end date
            
        Returns:
            Cost summary dictionary
        """
        history = self.get_usage_history(start_date, end_date, limit=10000)
        
        total_cost = sum(r['cost'] for r in history)
        total_tokens = sum(r['total_tokens'] for r in history)
        
        # Group by agent
        agent_costs = defaultdict(float)
        agent_tokens = defaultdict(int)
        for record in history:
            agent_costs[record['agent_name']] += record['cost']
            agent_tokens[record['agent_name']] += record['total_tokens']
        
        # Group by day
        daily_costs = defaultdict(float)
        for record in history:
            day = record['timestamp'].date()
            daily_costs[str(day)] += record['cost']
        
        return {
            'total_cost': total_cost,
            'total_tokens': total_tokens,
            'record_count': len(history),
            'agent_breakdown': {
                name: {
                    'cost': cost,
                    'tokens': agent_tokens[name],
                    'percentage': (cost / total_cost * 100) if total_cost > 0 else 0
                }
                for name, cost in agent_costs.items()
            },
            'daily_breakdown': dict(daily_costs),
            'average_cost_per_day': (
                total_cost / len(daily_costs) if daily_costs else 0
            )
        }
    
    def clear_history(self, days_to_keep: int = 30) -> None:
        """Clear old history, keeping only recent records."""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        self.usage_history = [
            r for r in self.usage_history
            if r['timestamp'] >= cutoff_date
        ]


# Global instance
token_tracker = TokenTracker()

