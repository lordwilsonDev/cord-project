"""CORD - Coordination of Resilient Decentralized Intelligence

A Domain-Specific Language and runtime for multi-agent AI coordination.
"""

__version__ = '0.1.0'
__author__ = 'CORD Team'
__license__ = 'MIT'

from .compiler.parser import CordParser
from .compiler.validator import CordValidator
from .runtime.executor import SwarmExecutor
from .runtime.agent_interface import AgentInterface, AgentFactory

__all__ = [
    'CordParser',
    'CordValidator',
    'SwarmExecutor',
    'AgentInterface',
    'AgentFactory',
]
