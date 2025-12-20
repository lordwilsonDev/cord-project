"""Model Context Protocol (MCP) client for CORD."""

import asyncio
import json
from typing import Dict, Any, List, Optional
import aiohttp


class MCPClient:
    """Client for connecting to MCP servers."""
    
    def __init__(self, server_url: str, api_key: Optional[str] = None):
        """Initialize MCP client.
        
        Args:
            server_url: URL of the MCP server
            api_key: Optional API key for authentication
        """
        self.server_url = server_url.rstrip('/')
        self.api_key = api_key
        self.session: Optional[aiohttp.ClientSession] = None
        self.capabilities: Optional[Dict[str, Any]] = None
        self.tools: List[Dict[str, Any]] = []
        
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        await self.discover_capabilities()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
            
    async def discover_capabilities(self) -> Dict[str, Any]:
        """Discover server capabilities.
        
        Returns:
            Dictionary of server capabilities
        """
        if not self.session:
            raise RuntimeError("Client not initialized. Use 'async with MCPClient(...) as client:'")
            
        headers = self._get_headers()
        
        try:
            async with self.session.get(f"{self.server_url}/capabilities", headers=headers) as response:
                response.raise_for_status()
                self.capabilities = await response.json()
                
                # Extract available tools
                if 'tools' in self.capabilities:
                    self.tools = self.capabilities['tools']
                    
                return self.capabilities
                
        except aiohttp.ClientError as e:
            raise MCPConnectionError(f"Failed to connect to MCP server: {e}")
            
    async def call_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the MCP server.
        
        Args:
            tool_name: Name of the tool to call
            parameters: Tool parameters
            
        Returns:
            Tool execution result
        """
        if not self.session:
            raise RuntimeError("Client not initialized")
            
        headers = self._get_headers()
        payload = {
            "tool": tool_name,
            "parameters": parameters
        }
        
        try:
            async with self.session.post(
                f"{self.server_url}/tools/execute",
                headers=headers,
                json=payload
            ) as response:
                response.raise_for_status()
                return await response.json()
                
        except aiohttp.ClientError as e:
            raise MCPExecutionError(f"Tool execution failed: {e}")
            
    async def read_resource(self, resource_uri: str) -> Dict[str, Any]:
        """Read a resource from the MCP server.
        
        Args:
            resource_uri: URI of the resource
            
        Returns:
            Resource data
        """
        if not self.session:
            raise RuntimeError("Client not initialized")
            
        headers = self._get_headers()
        
        try:
            async with self.session.get(
                f"{self.server_url}/resources/{resource_uri}",
                headers=headers
            ) as response:
                response.raise_for_status()
                return await response.json()
                
        except aiohttp.ClientError as e:
            raise MCPResourceError(f"Resource read failed: {e}")
            
    async def list_resources(self) -> List[Dict[str, Any]]:
        """List available resources.
        
        Returns:
            List of resource definitions
        """
        if not self.session:
            raise RuntimeError("Client not initialized")
            
        headers = self._get_headers()
        
        try:
            async with self.session.get(f"{self.server_url}/resources", headers=headers) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get('resources', [])
                
        except aiohttp.ClientError as e:
            raise MCPConnectionError(f"Failed to list resources: {e}")
            
    def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools.
        
        Returns:
            List of tool definitions
        """
        return self.tools
        
    def _get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for requests.
        
        Returns:
            Dictionary of headers
        """
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
            
        return headers


class MCPAgent:
    """CORD agent that uses MCP tools."""
    
    def __init__(self, mcp_client: MCPClient, agent_id: str):
        """Initialize MCP agent.
        
        Args:
            mcp_client: MCP client instance
            agent_id: Agent identifier
        """
        self.mcp_client = mcp_client
        self.agent_id = agent_id
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent using MCP tools.
        
        Args:
            input_data: Input data including tool name and parameters
            
        Returns:
            Execution result
        """
        tool_name = input_data.get('tool')
        parameters = input_data.get('parameters', {})
        
        if not tool_name:
            return {
                "success": False,
                "error": "No tool specified in input"
            }
            
        try:
            result = await self.mcp_client.call_tool(tool_name, parameters)
            return {
                "success": True,
                "output": result,
                "metadata": {
                    "agent_id": self.agent_id,
                    "tool": tool_name,
                    "protocol": "mcp"
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "metadata": {
                    "agent_id": self.agent_id,
                    "tool": tool_name,
                    "protocol": "mcp"
                }
            }


class MCPConnectionError(Exception):
    """Raised when MCP connection fails."""
    pass


class MCPExecutionError(Exception):
    """Raised when MCP tool execution fails."""
    pass


class MCPResourceError(Exception):
    """Raised when MCP resource access fails."""
    pass
