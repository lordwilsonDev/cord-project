"""CORD Agent Interface

Defines the standard interface for CORD agents.
Supports multiple agent types: LLM-based, human, external API, etc.
"""

import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass
from enum import Enum
import logging
import time

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Types of agents"""
    LLM = "llm"  # LLM-based agent
    HUMAN = "human"  # Requires human input
    EXTERNAL = "external"  # External API/service
    FUNCTION = "function"  # Simple function wrapper
    MCP = "mcp"  # Model Context Protocol agent
    SOVEREIGN = "sovereign"  # SovereignCore hardware-bound agent


@dataclass
class AgentConfig:
    """Configuration for an agent"""
    name: str
    agent_type: AgentType
    model: Optional[str] = None
    role: Optional[str] = None
    timeout: float = 30.0  # seconds
    max_retries: int = 3
    budget: Optional[float] = None  # dollars
    tools: List[str] = None
    
    def __post_init__(self):
        if self.tools is None:
            self.tools = []


@dataclass
class AgentRequest:
    """Request to an agent"""
    method: str
    arguments: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None
    request_id: Optional[str] = None
    
    def __post_init__(self):
        if self.request_id is None:
            import uuid
            self.request_id = str(uuid.uuid4())


@dataclass
class AgentResponse:
    """Response from an agent"""
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0
    cost: float = 0  # dollars
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class AgentInterface(ABC):
    """Base interface for all CORD agents"""
    
    def __init__(self, config: AgentConfig):
        """
        Initialize the agent
        
        Args:
            config: Agent configuration
        """
        self.config = config
        self.logger = logging.getLogger(f"cord.agent.{config.name}")
        self.total_cost = 0.0
        self.call_count = 0
    
    @abstractmethod
    async def execute(self, request: AgentRequest) -> AgentResponse:
        """
        Execute an agent request
        
        Args:
            request: The request to execute
            
        Returns:
            AgentResponse with the result
        """
        pass
    
    async def call(self, method: str, **kwargs) -> Any:
        """
        Convenience method to call an agent
        
        Args:
            method: The method name to call
            **kwargs: Arguments to pass to the method
            
        Returns:
            The result of the agent call
        """
        request = AgentRequest(method=method, arguments=kwargs)
        response = await self.execute(request)
        
        if not response.success:
            raise RuntimeError(f"Agent call failed: {response.error}")
        
        return response.result
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics"""
        return {
            'name': self.config.name,
            'type': self.config.agent_type.value,
            'call_count': self.call_count,
            'total_cost': self.total_cost
        }


class LLMAgent(AgentInterface):
    """LLM-based agent implementation"""
    
    def __init__(self, config: AgentConfig, llm_client: Optional[Any] = None):
        """
        Initialize LLM agent
        
        Args:
            config: Agent configuration
            llm_client: LLM client (e.g., OpenAI client)
        """
        super().__init__(config)
        self.llm_client = llm_client
        
        if not config.model:
            raise ValueError("LLM agent requires a model to be specified")
    
    async def execute(self, request: AgentRequest) -> AgentResponse:
        """Execute LLM agent request"""
        start_time = time.time()
        self.call_count += 1
        
        try:
            # Build the prompt
            prompt = self._build_prompt(request)
            
            # Call the LLM
            result = await self._call_llm(prompt, request.arguments)
            
            execution_time = time.time() - start_time
            
            # Estimate cost (simplified)
            cost = self._estimate_cost(prompt, result)
            self.total_cost += cost
            
            self.logger.info(f"LLM call completed in {execution_time:.2f}s, cost: ${cost:.4f}")
            
            return AgentResponse(
                success=True,
                result=result,
                execution_time=execution_time,
                cost=cost
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"LLM call failed: {e}")
            
            return AgentResponse(
                success=False,
                error=str(e),
                execution_time=execution_time
            )
    
    def _build_prompt(self, request: AgentRequest) -> str:
        """Build the prompt for the LLM"""
        role = self.config.role or "AI Assistant"
        
        prompt = f"You are a {role}.\n\n"
        prompt += f"Task: {request.method}\n\n"
        
        if request.arguments:
            prompt += "Input:\n"
            for key, value in request.arguments.items():
                prompt += f"- {key}: {value}\n"
        
        return prompt
    
    async def _call_llm(self, prompt: str, arguments: Dict[str, Any]) -> str:
        """Call the LLM (placeholder implementation)"""
        # This would integrate with actual LLM APIs (OpenAI, Anthropic, etc.)
        # For now, return a mock response
        
        if self.llm_client:
            # Use the provided client
            # Example for OpenAI:
            # response = await self.llm_client.chat.completions.create(
            #     model=self.config.model,
            #     messages=[{"role": "user", "content": prompt}]
            # )
            # return response.choices[0].message.content
            pass
        
        # Mock response
        await asyncio.sleep(0.1)  # Simulate API call
        return f"Mock response for: {prompt[:50]}..."
    
    def _estimate_cost(self, prompt: str, response: str) -> float:
        """Estimate the cost of the LLM call"""
        # Simplified cost estimation
        # Real implementation would use token counts and model pricing
        input_tokens = len(prompt.split())
        output_tokens = len(response.split())
        
        # Example pricing (GPT-4 rates)
        input_cost_per_1k = 0.03
        output_cost_per_1k = 0.06
        
        cost = (input_tokens / 1000 * input_cost_per_1k + 
                output_tokens / 1000 * output_cost_per_1k)
        
        return cost


class HumanAgent(AgentInterface):
    """Human-in-the-loop agent"""
    
    def __init__(self, config: AgentConfig, callback: Optional[Callable] = None):
        """
        Initialize human agent
        
        Args:
            config: Agent configuration
            callback: Callback function to request human input
        """
        super().__init__(config)
        self.callback = callback
        self.pending_requests: Dict[str, asyncio.Future] = {}
    
    async def execute(self, request: AgentRequest) -> AgentResponse:
        """Execute human agent request"""
        start_time = time.time()
        self.call_count += 1
        
        try:
            self.logger.info(f"Requesting human input for: {request.method}")
            
            # Create a future to wait for human response
            future = asyncio.Future()
            self.pending_requests[request.request_id] = future
            
            # Trigger callback to notify human
            if self.callback:
                await self.callback(request)
            else:
                self.logger.warning("No callback configured for human agent")
            
            # Wait for human response (with timeout)
            timeout = self.config.timeout
            try:
                result = await asyncio.wait_for(future, timeout=timeout)
            except asyncio.TimeoutError:
                raise TimeoutError(f"Human response timeout after {timeout}s")
            
            execution_time = time.time() - start_time
            
            return AgentResponse(
                success=True,
                result=result,
                execution_time=execution_time
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Human agent request failed: {e}")
            
            return AgentResponse(
                success=False,
                error=str(e),
                execution_time=execution_time
            )
        
        finally:
            # Clean up pending request
            if request.request_id in self.pending_requests:
                del self.pending_requests[request.request_id]
    
    def provide_response(self, request_id: str, response: Any):
        """Provide human response to a pending request"""
        if request_id in self.pending_requests:
            future = self.pending_requests[request_id]
            if not future.done():
                future.set_result(response)
                self.logger.info(f"Human response received for request {request_id}")
        else:
            self.logger.warning(f"No pending request found for {request_id}")


class FunctionAgent(AgentInterface):
    """Simple function-based agent"""
    
    def __init__(self, config: AgentConfig, functions: Dict[str, Callable]):
        """
        Initialize function agent
        
        Args:
            config: Agent configuration
            functions: Dictionary of method name -> function
        """
        super().__init__(config)
        self.functions = functions
    
    async def execute(self, request: AgentRequest) -> AgentResponse:
        """Execute function agent request"""
        start_time = time.time()
        self.call_count += 1
        
        try:
            if request.method not in self.functions:
                raise ValueError(f"Method '{request.method}' not found")
            
            func = self.functions[request.method]
            
            # Call the function
            if asyncio.iscoroutinefunction(func):
                result = await func(**request.arguments)
            else:
                result = func(**request.arguments)
            
            execution_time = time.time() - start_time
            
            return AgentResponse(
                success=True,
                result=result,
                execution_time=execution_time
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Function call failed: {e}")
            
            return AgentResponse(
                success=False,
                error=str(e),
                execution_time=execution_time
            )


class ExternalAgent(AgentInterface):
    """Agent that calls external APIs"""
    
    def __init__(self, config: AgentConfig, endpoint: str, api_key: Optional[str] = None):
        """
        Initialize external agent
        
        Args:
            config: Agent configuration
            endpoint: API endpoint URL
            api_key: Optional API key for authentication
        """
        super().__init__(config)
        self.endpoint = endpoint
        self.api_key = api_key
    
    async def execute(self, request: AgentRequest) -> AgentResponse:
        """Execute external agent request"""
        start_time = time.time()
        self.call_count += 1
        
        try:
            # Make HTTP request to external API
            import aiohttp
            
            headers = {}
            if self.api_key:
                headers['Authorization'] = f"Bearer {self.api_key}"
            
            payload = {
                'method': request.method,
                'arguments': request.arguments
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.endpoint,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.config.timeout)
                ) as response:
                    response.raise_for_status()
                    result = await response.json()
            
            execution_time = time.time() - start_time
            
            return AgentResponse(
                success=True,
                result=result,
                execution_time=execution_time
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"External API call failed: {e}")
            
            return AgentResponse(
                success=False,
                error=str(e),
                execution_time=execution_time
            )


class AgentFactory:
    """Factory for creating agents"""
    
    @staticmethod
    def create_agent(config: AgentConfig, **kwargs) -> AgentInterface:
        """
        Create an agent based on configuration
        
        Args:
            config: Agent configuration
            **kwargs: Additional arguments for specific agent types
            
        Returns:
            AgentInterface instance
        """
        if config.agent_type == AgentType.LLM:
            return LLMAgent(config, llm_client=kwargs.get('llm_client'))
        
        elif config.agent_type == AgentType.HUMAN:
            return HumanAgent(config, callback=kwargs.get('callback'))
        
        elif config.agent_type == AgentType.FUNCTION:
            return FunctionAgent(config, functions=kwargs.get('functions', {}))
        
        elif config.agent_type == AgentType.EXTERNAL:
            return ExternalAgent(
                config,
                endpoint=kwargs.get('endpoint', ''),
                api_key=kwargs.get('api_key')
            )
        
        elif config.agent_type == AgentType.SOVEREIGN:
            from cord.integrations.sovereign import SovereignAgent
            return SovereignAgent(
                config, 
                base_url=kwargs.get('base_url', 'http://localhost:8000')
            )

        else:
            raise ValueError(f"Unknown agent type: {config.agent_type}")


if __name__ == "__main__":
    # Test the agent interface
    import asyncio
    
    async def test_agents():
        # Test function agent
        def greet(name: str) -> str:
            return f"Hello, {name}!"
        
        config = AgentConfig(
            name="greeter",
            agent_type=AgentType.FUNCTION
        )
        
        agent = AgentFactory.create_agent(config, functions={'greet': greet})
        result = await agent.call('greet', name='Alice')
        print(f"Function agent result: {result}")
        
        # Test LLM agent (mock)
        llm_config = AgentConfig(
            name="assistant",
            agent_type=AgentType.LLM,
            model="gpt-4"
        )
        
        llm_agent = AgentFactory.create_agent(llm_config)
        result = await llm_agent.call('analyze', text='Sample text')
        print(f"LLM agent result: {result}")
    
    asyncio.run(test_agents())
