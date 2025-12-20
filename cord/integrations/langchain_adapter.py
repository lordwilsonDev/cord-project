"""Adapter for LangChain agents to work with CORD."""

from typing import Dict, Any, Optional, List
import asyncio


class LangChainAdapter:
    """Wraps LangChain agents to work with CORD runtime."""
    
    def __init__(self, langchain_agent):
        """Initialize adapter with a LangChain agent.
        
        Args:
            langchain_agent: A LangChain agent instance
        """
        self.agent = langchain_agent
        self.execution_count = 0
        
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the LangChain agent.
        
        Args:
            input_data: Input dictionary
            
        Returns:
            Output dictionary
        """
        self.execution_count += 1
        
        try:
            # Convert CORD input to LangChain format
            langchain_input = self._convert_input(input_data)
            
            # Execute agent (handle both sync and async)
            if hasattr(self.agent, 'ainvoke'):
                result = await self.agent.ainvoke(langchain_input)
            elif hasattr(self.agent, 'arun'):
                result = await self.agent.arun(langchain_input)
            else:
                # Fallback to sync execution in thread pool
                loop = asyncio.get_event_loop()
                if hasattr(self.agent, 'invoke'):
                    result = await loop.run_in_executor(None, self.agent.invoke, langchain_input)
                else:
                    result = await loop.run_in_executor(None, self.agent.run, langchain_input)
                    
            # Convert LangChain output to CORD format
            output = self._convert_output(result)
            
            return {
                "success": True,
                "output": output,
                "metadata": {
                    "execution_count": self.execution_count,
                    "framework": "langchain"
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "metadata": {
                    "execution_count": self.execution_count,
                    "framework": "langchain"
                }
            }
            
    def _convert_input(self, cord_input: Dict[str, Any]) -> Any:
        """Convert CORD input format to LangChain format.
        
        Args:
            cord_input: CORD input dictionary
            
        Returns:
            LangChain-compatible input
        """
        # If input has a 'query' or 'input' field, use that
        if 'query' in cord_input:
            return cord_input['query']
        elif 'input' in cord_input:
            return cord_input['input']
        elif 'text' in cord_input:
            return cord_input['text']
        else:
            # Return the whole dict
            return cord_input
            
    def _convert_output(self, langchain_output: Any) -> Dict[str, Any]:
        """Convert LangChain output to CORD format.
        
        Args:
            langchain_output: LangChain output
            
        Returns:
            CORD-compatible output dictionary
        """
        # Handle different LangChain output formats
        if isinstance(langchain_output, dict):
            return langchain_output
        elif isinstance(langchain_output, str):
            return {"text": langchain_output}
        elif hasattr(langchain_output, 'content'):
            return {"text": langchain_output.content}
        else:
            return {"result": str(langchain_output)}
            
    def get_tools(self) -> List[Dict[str, Any]]:
        """Get list of tools available to the agent.
        
        Returns:
            List of tool definitions
        """
        if hasattr(self.agent, 'tools'):
            return [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": getattr(tool, 'args_schema', None)
                }
                for tool in self.agent.tools
            ]
        return []
        
    @staticmethod
    def from_chain(chain, agent_type: str = "zero-shot-react"):
        """Create adapter from a LangChain chain.
        
        Args:
            chain: LangChain chain
            agent_type: Type of agent to create
            
        Returns:
            LangChainAdapter instance
        """
        # This would require LangChain to be installed
        # For now, just wrap the chain
        return LangChainAdapter(chain)
