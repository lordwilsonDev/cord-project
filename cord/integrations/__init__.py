"""Integrations with external frameworks and protocols."""

from .langchain_adapter import LangChainAdapter
from .autogen_adapter import AutoGenAdapter
from .mcp_client import MCPClient
from .temporal_backend import TemporalBackend

__all__ = ['LangChainAdapter', 'AutoGenAdapter', 'MCPClient', 'TemporalBackend']
