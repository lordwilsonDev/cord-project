"""CORD Swarm Executor

Executes CORD swarms with durable execution guarantees.
"""

import asyncio
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import logging
import time
from datetime import timedelta

from ..compiler.ast_nodes import (
    SwarmDefinition, FlowStatement, AssignmentStatement,
    AgentCallExpression, ConditionalStatement, MatchStatement,
    ParallelBlock, ForLoop, WhileLoop, ReturnStatement,
    Expression, LiteralExpression, VariableExpression,
    MemoryAccessExpression
)

logger = logging.getLogger(__name__)


@dataclass
class ExecutionContext:
    """Context for swarm execution"""
    swarm_name: str
    execution_id: str
    memory: Dict[str, Any]
    agents: Dict[str, Any]  # Agent instances
    iteration_count: int = 0
    start_time: float = 0
    
    def __post_init__(self):
        if self.start_time == 0:
            self.start_time = time.time()


@dataclass
class ExecutionResult:
    """Result of swarm execution"""
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0
    iterations: int = 0
    memory_snapshot: Dict[str, Any] = None


class SwarmExecutor:
    """Executes CORD swarms"""
    
    def __init__(self, swarm_def: SwarmDefinition, agents: Dict[str, Any]):
        """
        Initialize the executor
        
        Args:
            swarm_def: The swarm definition to execute
            agents: Dictionary of agent name -> agent instance
        """
        self.swarm_def = swarm_def
        self.agents = agents
        self.logger = logging.getLogger(f"cord.executor.{swarm_def.name}")
    
    async def execute(self, initial_memory: Dict[str, Any]) -> ExecutionResult:
        """
        Execute the swarm
        
        Args:
            initial_memory: Initial memory state
            
        Returns:
            ExecutionResult with the outcome
        """
        execution_id = self._generate_execution_id()
        
        context = ExecutionContext(
            swarm_name=self.swarm_def.name,
            execution_id=execution_id,
            memory=initial_memory.copy(),
            agents=self.agents
        )
        
        self.logger.info(f"Starting execution {execution_id} for swarm {self.swarm_def.name}")
        
        try:
            # Execute the flow
            result = await self._execute_flow(context)
            
            execution_time = time.time() - context.start_time
            
            return ExecutionResult(
                success=True,
                result=result,
                execution_time=execution_time,
                iterations=context.iteration_count,
                memory_snapshot=context.memory.copy()
            )
        
        except Exception as e:
            self.logger.error(f"Execution failed: {e}", exc_info=True)
            execution_time = time.time() - context.start_time
            
            return ExecutionResult(
                success=False,
                error=str(e),
                execution_time=execution_time,
                iterations=context.iteration_count,
                memory_snapshot=context.memory.copy()
            )
    
    async def _execute_flow(self, context: ExecutionContext) -> Any:
        """Execute the flow block"""
        if not self.swarm_def.flow:
            raise ValueError("Swarm has no flow defined")
        
        result = None
        max_iterations = self._get_max_iterations()
        
        for statement in self.swarm_def.flow.statements:
            # Check iteration limit
            if max_iterations and context.iteration_count >= max_iterations:
                raise RuntimeError(f"Max iterations ({max_iterations}) exceeded")
            
            result = await self._execute_statement(statement, context)
            
            # If statement is a return, stop execution
            if isinstance(statement, ReturnStatement):
                return result
        
        return result
    
    async def _execute_statement(self, statement: FlowStatement, context: ExecutionContext) -> Any:
        """Execute a single flow statement"""
        context.iteration_count += 1
        
        if isinstance(statement, AssignmentStatement):
            return await self._execute_assignment(statement, context)
        
        elif isinstance(statement, AgentCallExpression):
            return await self._execute_agent_call(statement, context)
        
        elif isinstance(statement, ConditionalStatement):
            return await self._execute_conditional(statement, context)
        
        elif isinstance(statement, MatchStatement):
            return await self._execute_match(statement, context)
        
        elif isinstance(statement, ParallelBlock):
            return await self._execute_parallel(statement, context)
        
        elif isinstance(statement, ForLoop):
            return await self._execute_for_loop(statement, context)
        
        elif isinstance(statement, WhileLoop):
            return await self._execute_while_loop(statement, context)
        
        elif isinstance(statement, ReturnStatement):
            return await self._evaluate_expression(statement.expression, context)
        
        else:
            raise ValueError(f"Unknown statement type: {type(statement)}")
    
    async def _execute_assignment(self, statement: AssignmentStatement, context: ExecutionContext) -> Any:
        """Execute an assignment statement"""
        value = await self._evaluate_expression(statement.expression, context)
        
        # Handle memory assignment
        if statement.variable_name.startswith("memory."):
            var_name = statement.variable_name.split(".", 1)[1]
            context.memory[var_name] = value
            self.logger.debug(f"Set memory.{var_name} = {value}")
        else:
            # Local variable (not implemented yet)
            context.memory[statement.variable_name] = value
        
        return value
    
    async def _execute_agent_call(self, call: AgentCallExpression, context: ExecutionContext) -> Any:
        """Execute an agent call"""
        agent = context.agents.get(call.agent_name)
        if not agent:
            raise ValueError(f"Agent '{call.agent_name}' not found")
        
        # Evaluate arguments
        args = {}
        for arg_name, arg_expr in call.arguments.items():
            args[arg_name] = await self._evaluate_expression(arg_expr, context)
        
        self.logger.info(f"Calling {call.agent_name}.{call.method_name}({args})")
        
        # Call the agent method
        if hasattr(agent, call.method_name):
            method = getattr(agent, call.method_name)
            result = await self._call_with_retry(method, args, context)
            return result
        else:
            raise ValueError(f"Agent '{call.agent_name}' has no method '{call.method_name}'")
    
    async def _call_with_retry(self, method, args: Dict[str, Any], context: ExecutionContext) -> Any:
        """Call a method with retry logic"""
        max_retries = 3  # Default, should come from agent constraints
        
        for attempt in range(max_retries):
            try:
                # Check if method is async
                if asyncio.iscoroutinefunction(method):
                    result = await method(**args)
                else:
                    result = method(**args)
                return result
            
            except Exception as e:
                if attempt < max_retries - 1:
                    self.logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying...")
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self.logger.error(f"All retry attempts failed: {e}")
                    raise
    
    async def _execute_conditional(self, statement: ConditionalStatement, context: ExecutionContext) -> Any:
        """Execute a conditional statement"""
        condition = await self._evaluate_expression(statement.condition, context)
        
        if condition:
            result = None
            for stmt in statement.true_branch:
                result = await self._execute_statement(stmt, context)
            return result
        else:
            result = None
            for stmt in statement.false_branch:
                result = await self._execute_statement(stmt, context)
            return result
    
    async def _execute_match(self, statement: MatchStatement, context: ExecutionContext) -> Any:
        """Execute a match statement"""
        value = await self._evaluate_expression(statement.expression, context)
        
        # Convert value to string for matching
        value_str = str(value)
        
        for case in statement.cases:
            if case.pattern == value_str:
                return await self._execute_statement(case.statement, context)
        
        # No match found
        return None
    
    async def _execute_parallel(self, block: ParallelBlock, context: ExecutionContext) -> List[Any]:
        """Execute statements in parallel"""
        tasks = []
        for statement in block.statements:
            task = asyncio.create_task(self._execute_statement(statement, context))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check for exceptions
        for result in results:
            if isinstance(result, Exception):
                raise result
        
        return results
    
    async def _execute_for_loop(self, loop: ForLoop, context: ExecutionContext) -> Any:
        """Execute a for loop"""
        iterable = await self._evaluate_expression(loop.iterable, context)
        
        if not isinstance(iterable, (list, tuple)):
            raise ValueError(f"For loop iterable must be a list or tuple, got {type(iterable)}")
        
        result = None
        for item in iterable:
            # Set loop variable
            context.memory[loop.variable_name] = item
            
            # Execute loop body
            for statement in loop.body:
                result = await self._execute_statement(statement, context)
        
        return result
    
    async def _execute_while_loop(self, loop: WhileLoop, context: ExecutionContext) -> Any:
        """Execute a while loop"""
        max_iterations = self._get_max_iterations()
        iteration = 0
        result = None
        
        while True:
            # Check iteration limit
            if max_iterations and iteration >= max_iterations:
                raise RuntimeError(f"While loop exceeded max iterations ({max_iterations})")
            
            # Evaluate condition
            condition = await self._evaluate_expression(loop.condition, context)
            if not condition:
                break
            
            # Execute loop body
            for statement in loop.body:
                result = await self._execute_statement(statement, context)
            
            iteration += 1
        
        return result
    
    async def _evaluate_expression(self, expr: Expression, context: ExecutionContext) -> Any:
        """Evaluate an expression"""
        if isinstance(expr, LiteralExpression):
            return expr.value
        
        elif isinstance(expr, VariableExpression):
            return context.memory.get(expr.name)
        
        elif isinstance(expr, MemoryAccessExpression):
            return context.memory.get(expr.variable_name)
        
        elif isinstance(expr, AgentCallExpression):
            return await self._execute_agent_call(expr, context)
        
        else:
            raise ValueError(f"Unknown expression type: {type(expr)}")
    
    def _get_max_iterations(self) -> Optional[int]:
        """Get max iterations from policy"""
        if self.swarm_def.policy and self.swarm_def.policy.max_iterations:
            return self.swarm_def.policy.max_iterations
        return None
    
    def _generate_execution_id(self) -> str:
        """Generate a unique execution ID"""
        import uuid
        return str(uuid.uuid4())


if __name__ == "__main__":
    # Test the executor
    import asyncio
    
    # Create a simple test agent
    class TestAgent:
        async def process(self, input: str) -> str:
            return f"Processed: {input}"
    
    # This would normally come from parsing a .cord file
    # For now, we'll create a simple test
    print("Executor module loaded successfully")
