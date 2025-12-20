"""CORD Runtime Package

Provides the execution environment for CORD swarms.
Built on top of Temporal.io for durable execution.
"""

from .executor import SwarmExecutor
from .state_manager import StateManager
from .agent_interface import AgentInterface

__all__ = ['SwarmExecutor', 'StateManager', 'AgentInterface']
