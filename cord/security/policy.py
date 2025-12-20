"""Policy engine for access control and governance."""

from typing import Dict, List, Optional, Set, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import re


class Effect(Enum):
    """Policy effect."""
    ALLOW = "allow"
    DENY = "deny"


class Action(Enum):
    """Standard actions."""
    EXECUTE = "execute"
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    COMMUNICATE = "communicate"
    SPAWN = "spawn"
    TERMINATE = "terminate"


@dataclass
class Policy:
    """Access control policy."""
    name: str
    effect: Effect
    principals: List[str]  # Agent IDs or patterns (e.g., "agent:*")
    actions: List[str]  # Actions allowed/denied
    resources: List[str]  # Resources affected (e.g., "swarm:*", "agent:analyzer")
    conditions: Dict[str, Any] = field(default_factory=dict)
    priority: int = 0  # Higher priority policies evaluated first
    
    def matches_principal(self, principal: str) -> bool:
        """Check if principal matches policy."""
        for pattern in self.principals:
            if self._matches_pattern(pattern, principal):
                return True
        return False
        
    def matches_action(self, action: str) -> bool:
        """Check if action matches policy."""
        for pattern in self.actions:
            if self._matches_pattern(pattern, action):
                return True
        return False
        
    def matches_resource(self, resource: str) -> bool:
        """Check if resource matches policy."""
        for pattern in self.resources:
            if self._matches_pattern(pattern, resource):
                return True
        return False
        
    def evaluate_conditions(self, context: Dict[str, Any]) -> bool:
        """Evaluate policy conditions."""
        if not self.conditions:
            return True
            
        for key, expected_value in self.conditions.items():
            actual_value = context.get(key)
            
            # Handle different condition types
            if isinstance(expected_value, dict):
                # Complex condition (e.g., {"gt": 100})
                if "eq" in expected_value and actual_value != expected_value["eq"]:
                    return False
                if "gt" in expected_value and not (actual_value > expected_value["gt"]):
                    return False
                if "lt" in expected_value and not (actual_value < expected_value["lt"]):
                    return False
                if "in" in expected_value and actual_value not in expected_value["in"]:
                    return False
            else:
                # Simple equality check
                if actual_value != expected_value:
                    return False
                    
        return True
        
    @staticmethod
    def _matches_pattern(pattern: str, value: str) -> bool:
        """Check if value matches pattern (supports wildcards)."""
        if pattern == "*":
            return True
        if "*" in pattern:
            regex = re.escape(pattern).replace(r"\*", ".*")
            return bool(re.match(f"^{regex}$", value))
        return pattern == value


class PolicyEngine:
    """Evaluates policies for access control."""
    
    def __init__(self):
        self.policies: List[Policy] = []
        self.default_effect = Effect.DENY
        self.audit_log: List[Dict[str, Any]] = []
        
    def add_policy(self, policy: Policy):
        """Add a policy to the engine."""
        self.policies.append(policy)
        # Sort by priority (higher first)
        self.policies.sort(key=lambda p: p.priority, reverse=True)
        
    def remove_policy(self, policy_name: str):
        """Remove a policy by name."""
        self.policies = [p for p in self.policies if p.name != policy_name]
        
    def evaluate(self, principal: str, action: str, resource: str, 
                context: Optional[Dict[str, Any]] = None) -> bool:
        """Evaluate if an action is allowed.
        
        Args:
            principal: The agent requesting access
            action: The action being performed
            resource: The resource being accessed
            context: Additional context for condition evaluation
            
        Returns:
            True if action is allowed, False otherwise
        """
        context = context or {}
        
        # Track for audit
        decision = {
            "principal": principal,
            "action": action,
            "resource": resource,
            "context": context,
            "result": None,
            "matched_policy": None
        }
        
        # Evaluate policies in priority order
        for policy in self.policies:
            if (policy.matches_principal(principal) and 
                policy.matches_action(action) and 
                policy.matches_resource(resource) and
                policy.evaluate_conditions(context)):
                
                decision["matched_policy"] = policy.name
                decision["result"] = policy.effect == Effect.ALLOW
                self.audit_log.append(decision)
                
                return policy.effect == Effect.ALLOW
                
        # No matching policy, use default
        decision["result"] = self.default_effect == Effect.ALLOW
        self.audit_log.append(decision)
        
        return self.default_effect == Effect.ALLOW
        
    def get_audit_log(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get audit log entries.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of audit log entries
        """
        if limit:
            return self.audit_log[-limit:]
        return self.audit_log
        
    def clear_audit_log(self):
        """Clear the audit log."""
        self.audit_log.clear()


class StandardPolicies:
    """Pre-defined standard policies."""
    
    @staticmethod
    def allow_all() -> Policy:
        """Policy that allows all actions."""
        return Policy(
            name="allow_all",
            effect=Effect.ALLOW,
            principals=["*"],
            actions=["*"],
            resources=["*"],
            priority=0
        )
        
    @staticmethod
    def deny_all() -> Policy:
        """Policy that denies all actions."""
        return Policy(
            name="deny_all",
            effect=Effect.DENY,
            principals=["*"],
            actions=["*"],
            resources=["*"],
            priority=0
        )
        
    @staticmethod
    def allow_read_only() -> Policy:
        """Policy that allows only read actions."""
        return Policy(
            name="read_only",
            effect=Effect.ALLOW,
            principals=["*"],
            actions=["read"],
            resources=["*"],
            priority=10
        )
        
    @staticmethod
    def require_approval_for_write() -> Policy:
        """Policy requiring approval for write operations."""
        return Policy(
            name="require_approval_write",
            effect=Effect.ALLOW,
            principals=["*"],
            actions=["write", "delete"],
            resources=["*"],
            conditions={"approved": True},
            priority=20
        )
        
    @staticmethod
    def isolate_agent(agent_id: str) -> Policy:
        """Policy that prevents an agent from communicating."""
        return Policy(
            name=f"isolate_{agent_id}",
            effect=Effect.DENY,
            principals=[agent_id],
            actions=["communicate"],
            resources=["*"],
            priority=100
        )
        
    @staticmethod
    def budget_limit(max_cost: float) -> Policy:
        """Policy that enforces budget limits."""
        return Policy(
            name="budget_limit",
            effect=Effect.DENY,
            principals=["*"],
            actions=["execute"],
            resources=["*"],
            conditions={"total_cost": {"gt": max_cost}},
            priority=50
        )
