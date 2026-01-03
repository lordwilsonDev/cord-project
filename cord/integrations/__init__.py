"""Integrations with external frameworks and protocols."""

from .langchain_adapter import LangChainAdapter
from .mcp_client import MCPClient
from .sovereign import SovereignAgent

__all__ = ['LangChainAdapter', 'MCPClient', 'SovereignAgent']
