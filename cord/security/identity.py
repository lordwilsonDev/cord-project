"""Agent identity and authentication system."""

import hashlib
import hmac
import secrets
import time
from typing import Dict, Optional, Set, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json


@dataclass
class AgentIdentity:
    """Cryptographic identity for an agent."""
    agent_id: str
    public_key: str
    private_key: str
    issued_at: float
    expires_at: float
    permissions: Set[str] = field(default_factory=set)
    metadata: Dict[str, str] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if identity has expired."""
        return time.time() > self.expires_at
        
    def has_permission(self, permission: str) -> bool:
        """Check if identity has a specific permission."""
        return permission in self.permissions or "*" in self.permissions
        
    def sign(self, data: str) -> str:
        """Sign data with private key."""
        return hmac.new(
            self.private_key.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        
    def verify(self, data: str, signature: str) -> bool:
        """Verify a signature."""
        expected = self.sign(data)
        return hmac.compare_digest(expected, signature)
        
    def to_dict(self) -> Dict:
        """Convert to dictionary (without private key)."""
        return {
            "agent_id": self.agent_id,
            "public_key": self.public_key,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "permissions": list(self.permissions),
            "metadata": self.metadata
        }


class IdentityManager:
    """Manages agent identities and authentication."""
    
    def __init__(self, rotation_interval: int = 3600):
        """Initialize identity manager.
        
        Args:
            rotation_interval: How often to rotate keys (seconds)
        """
        self.rotation_interval = rotation_interval
        self.identities: Dict[str, AgentIdentity] = {}
        self.revoked_ids: Set[str] = set()
        self.master_key = secrets.token_hex(32)
        
    def issue_identity(self, agent_id: str, permissions: Optional[Set[str]] = None, 
                      ttl: Optional[int] = None, metadata: Optional[Dict[str, str]] = None) -> AgentIdentity:
        """Issue a new identity for an agent.
        
        Args:
            agent_id: Unique identifier for the agent
            permissions: Set of permissions to grant
            ttl: Time to live in seconds (default: rotation_interval)
            metadata: Additional metadata
            
        Returns:
            AgentIdentity object
        """
        if ttl is None:
            ttl = self.rotation_interval
            
        now = time.time()
        
        # Generate key pair
        private_key = secrets.token_hex(32)
        public_key = hashlib.sha256(private_key.encode()).hexdigest()
        
        identity = AgentIdentity(
            agent_id=agent_id,
            public_key=public_key,
            private_key=private_key,
            issued_at=now,
            expires_at=now + ttl,
            permissions=permissions or set(),
            metadata=metadata or {}
        )
        
        self.identities[agent_id] = identity
        return identity
        
    def verify_identity(self, agent_id: str, public_key: str) -> bool:
        """Verify an agent's identity.
        
        Args:
            agent_id: Agent identifier
            public_key: Public key to verify
            
        Returns:
            True if identity is valid
        """
        if agent_id in self.revoked_ids:
            return False
            
        identity = self.identities.get(agent_id)
        if not identity:
            return False
            
        if identity.is_expired():
            return False
            
        return identity.public_key == public_key
        
    def rotate_identity(self, agent_id: str) -> Optional[AgentIdentity]:
        """Rotate an agent's identity (issue new keys).
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            New AgentIdentity or None if agent not found
        """
        old_identity = self.identities.get(agent_id)
        if not old_identity:
            return None
            
        # Issue new identity with same permissions
        new_identity = self.issue_identity(
            agent_id=agent_id,
            permissions=old_identity.permissions,
            metadata=old_identity.metadata
        )
        
        return new_identity
        
    def revoke_identity(self, agent_id: str):
        """Revoke an agent's identity.
        
        Args:
            agent_id: Agent identifier
        """
        self.revoked_ids.add(agent_id)
        if agent_id in self.identities:
            del self.identities[agent_id]
            
    def check_permission(self, agent_id: str, permission: str) -> bool:
        """Check if an agent has a specific permission.
        
        Args:
            agent_id: Agent identifier
            permission: Permission to check
            
        Returns:
            True if agent has permission
        """
        identity = self.identities.get(agent_id)
        if not identity or identity.is_expired():
            return False
            
        return identity.has_permission(permission)
        
    def get_identity(self, agent_id: str) -> Optional[AgentIdentity]:
        """Get an agent's identity.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            AgentIdentity or None
        """
        return self.identities.get(agent_id)
        
    def list_identities(self) -> List[AgentIdentity]:
        """List all active identities.
        
        Returns:
            List of AgentIdentity objects
        """
        return [id for id in self.identities.values() if not id.is_expired()]
        
    def cleanup_expired(self):
        """Remove expired identities."""
        expired = [aid for aid, identity in self.identities.items() if identity.is_expired()]
        for aid in expired:
            del self.identities[aid]
