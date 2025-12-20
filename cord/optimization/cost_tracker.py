"""Cost tracking and budget enforcement for agent operations."""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class CostEntry:
    """A single cost entry."""
    timestamp: float
    agent_id: str
    operation: str
    cost: float
    tokens_used: int = 0
    model: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    

class CostTracker:
    """Tracks and enforces budget limits for agent operations."""
    
    def __init__(self, budget_limit: Optional[float] = None):
        """Initialize cost tracker.
        
        Args:
            budget_limit: Maximum allowed cost (USD)
        """
        self.budget_limit = budget_limit
        self.entries: List[CostEntry] = []
        self.agent_costs: Dict[str, float] = {}
        self.model_costs: Dict[str, float] = {}
        self.total_cost = 0.0
        self.total_tokens = 0
        self.start_time = time.time()
        
    def record_cost(self, agent_id: str, operation: str, cost: float, 
                   tokens_used: int = 0, model: str = "", metadata: Optional[Dict[str, Any]] = None):
        """Record a cost entry.
        
        Args:
            agent_id: ID of the agent
            operation: Operation performed
            cost: Cost in USD
            tokens_used: Number of tokens used
            model: Model name
            metadata: Additional metadata
            
        Raises:
            BudgetExceededError: If budget limit is exceeded
        """
        entry = CostEntry(
            timestamp=time.time(),
            agent_id=agent_id,
            operation=operation,
            cost=cost,
            tokens_used=tokens_used,
            model=model,
            metadata=metadata or {}
        )
        
        self.entries.append(entry)
        self.total_cost += cost
        self.total_tokens += tokens_used
        
        # Update per-agent costs
        if agent_id not in self.agent_costs:
            self.agent_costs[agent_id] = 0.0
        self.agent_costs[agent_id] += cost
        
        # Update per-model costs
        if model:
            if model not in self.model_costs:
                self.model_costs[model] = 0.0
            self.model_costs[model] += cost
            
        # Check budget limit
        if self.budget_limit and self.total_cost > self.budget_limit:
            raise BudgetExceededError(
                f"Budget limit ${self.budget_limit:.2f} exceeded. Current cost: ${self.total_cost:.2f}"
            )
            
    def get_agent_cost(self, agent_id: str) -> float:
        """Get total cost for a specific agent."""
        return self.agent_costs.get(agent_id, 0.0)
        
    def get_model_cost(self, model: str) -> float:
        """Get total cost for a specific model."""
        return self.model_costs.get(model, 0.0)
        
    def get_remaining_budget(self) -> Optional[float]:
        """Get remaining budget."""
        if self.budget_limit is None:
            return None
        return max(0, self.budget_limit - self.total_cost)
        
    def is_budget_exceeded(self) -> bool:
        """Check if budget is exceeded."""
        if self.budget_limit is None:
            return False
        return self.total_cost > self.budget_limit
        
    def get_cost_per_hour(self) -> float:
        """Get average cost per hour."""
        elapsed_hours = (time.time() - self.start_time) / 3600
        if elapsed_hours == 0:
            return 0.0
        return self.total_cost / elapsed_hours
        
    def get_summary(self) -> Dict[str, Any]:
        """Get cost summary."""
        elapsed_time = time.time() - self.start_time
        
        return {
            "total_cost": self.total_cost,
            "total_tokens": self.total_tokens,
            "budget_limit": self.budget_limit,
            "remaining_budget": self.get_remaining_budget(),
            "budget_used_percent": (self.total_cost / self.budget_limit * 100) if self.budget_limit else None,
            "cost_per_hour": self.get_cost_per_hour(),
            "elapsed_time_seconds": elapsed_time,
            "total_operations": len(self.entries),
            "agent_costs": dict(self.agent_costs),
            "model_costs": dict(self.model_costs),
            "top_agents": self._get_top_agents(5),
            "top_models": self._get_top_models(5)
        }
        
    def _get_top_agents(self, n: int) -> List[Dict[str, Any]]:
        """Get top N agents by cost."""
        sorted_agents = sorted(self.agent_costs.items(), key=lambda x: x[1], reverse=True)
        return [{"agent_id": aid, "cost": cost} for aid, cost in sorted_agents[:n]]
        
    def _get_top_models(self, n: int) -> List[Dict[str, Any]]:
        """Get top N models by cost."""
        sorted_models = sorted(self.model_costs.items(), key=lambda x: x[1], reverse=True)
        return [{"model": model, "cost": cost} for model, cost in sorted_models[:n]]
        
    def export_csv(self) -> str:
        """Export cost entries as CSV."""
        lines = ["timestamp,agent_id,operation,cost,tokens_used,model"]
        for entry in self.entries:
            lines.append(
                f"{entry.timestamp},{entry.agent_id},{entry.operation},"
                f"{entry.cost},{entry.tokens_used},{entry.model}"
            )
        return "\n".join(lines)
        
    def export_json(self) -> str:
        """Export cost summary as JSON."""
        return json.dumps(self.get_summary(), indent=2)
        
    def reset(self):
        """Reset all cost tracking."""
        self.entries.clear()
        self.agent_costs.clear()
        self.model_costs.clear()
        self.total_cost = 0.0
        self.total_tokens = 0
        self.start_time = time.time()


class ModelPricing:
    """Standard pricing for common LLM models."""
    
    # Prices per 1M tokens (as of 2024)
    PRICES = {
        "gpt-4": {"input": 30.0, "output": 60.0},
        "gpt-4-turbo": {"input": 10.0, "output": 30.0},
        "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
        "claude-3-opus": {"input": 15.0, "output": 75.0},
        "claude-3-sonnet": {"input": 3.0, "output": 15.0},
        "claude-3-haiku": {"input": 0.25, "output": 1.25},
        "gemini-pro": {"input": 0.5, "output": 1.5},
    }
    
    @classmethod
    def calculate_cost(cls, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for a model call.
        
        Args:
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Cost in USD
        """
        if model not in cls.PRICES:
            # Unknown model, use GPT-4 pricing as default
            pricing = cls.PRICES["gpt-4"]
        else:
            pricing = cls.PRICES[model]
            
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        
        return input_cost + output_cost


class BudgetExceededError(Exception):
    """Raised when budget limit is exceeded."""
    pass
