"""CORD Protocol Library

Provides standard interaction protocols for agent coordination.
"""

from .base import Protocol, ProtocolType
from .debate import DebateProtocol
from .voting import VotingProtocol
from .auction import AuctionProtocol
from .handoff import HandoffProtocol

__all__ = [
    'Protocol',
    'ProtocolType',
    'DebateProtocol',
    'VotingProtocol',
    'AuctionProtocol',
    'HandoffProtocol'
]
