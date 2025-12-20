"""Base Protocol Classes

Defines the base interface for all CORD protocols.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ProtocolType(Enum):
    """Types of protocols"""
    TURN_BASED = "turn_based"
    VOTING = "voting"
    AUCTION = "auction"
    HANDOFF = "handoff"
    MAP_REDUCE = "map_reduce"
    CONSENSUS = "consensus"


@dataclass
class ProtocolConfig:
    """Configuration for a protocol"""
    name: str
    protocol_type: ProtocolType
    rules: Dict[str, Any]
    timeout: Optional[float] = None


@dataclass
class ProtocolMessage:
    """Message exchanged in a protocol"""
    sender: str
    receiver: Optional[str]  # None for broadcast
    content: Any
    message_type: str  # "proposal", "vote", "response", etc.
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ProtocolState:
    """State of a protocol execution"""
    round: int = 0
    messages: List[ProtocolMessage] = None
    participants: List[str] = None
    is_complete: bool = False
    result: Any = None
    
    def __post_init__(self):
        if self.messages is None:
            self.messages = []
        if self.participants is None:
            self.participants = []


class Protocol(ABC):
    """Base class for all protocols"""
    
    def __init__(self, config: ProtocolConfig):
        """
        Initialize the protocol
        
        Args:
            config: Protocol configuration
        """
        self.config = config
        self.state = ProtocolState()
        self.logger = logging.getLogger(f"cord.protocol.{config.name}")
    
    @abstractmethod
    async def execute(self, participants: List[Any], initial_data: Any) -> Any:
        """
        Execute the protocol
        
        Args:
            participants: List of agent participants
            initial_data: Initial data for the protocol
            
        Returns:
            The result of the protocol execution
        """
        pass
    
    def add_message(self, message: ProtocolMessage):
        """Add a message to the protocol state"""
        self.state.messages.append(message)
        self.logger.debug(f"Message from {message.sender}: {message.message_type}")
    
    def get_messages(self, sender: Optional[str] = None, 
                    message_type: Optional[str] = None) -> List[ProtocolMessage]:
        """Get messages, optionally filtered"""
        messages = self.state.messages
        
        if sender:
            messages = [m for m in messages if m.sender == sender]
        
        if message_type:
            messages = [m for m in messages if m.message_type == message_type]
        
        return messages
    
    def is_complete(self) -> bool:
        """Check if protocol is complete"""
        return self.state.is_complete
    
    def get_result(self) -> Any:
        """Get the protocol result"""
        return self.state.result
    
    def reset(self):
        """Reset the protocol state"""
        self.state = ProtocolState()
        self.logger.info("Protocol state reset")


class ProtocolRegistry:
    """Registry for protocol implementations"""
    
    _protocols: Dict[str, type] = {}
    
    @classmethod
    def register(cls, name: str, protocol_class: type):
        """Register a protocol implementation"""
        cls._protocols[name] = protocol_class
        logger.info(f"Registered protocol: {name}")
    
    @classmethod
    def get(cls, name: str) -> Optional[type]:
        """Get a protocol class by name"""
        return cls._protocols.get(name)
    
    @classmethod
    def list_protocols(cls) -> List[str]:
        """List all registered protocols"""
        return list(cls._protocols.keys())


if __name__ == "__main__":
    print("Protocol base module loaded successfully")
