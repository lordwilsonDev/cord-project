"""Handoff Protocol

Implements agent-to-agent handoff with acknowledgment and escalation.
"""

import asyncio
from typing import List, Any, Dict, Optional
from dataclasses import dataclass
from .base import Protocol, ProtocolConfig, ProtocolMessage, ProtocolType


@dataclass
class HandoffRequest:
    """Represents a handoff request"""
    from_agent: str
    to_agent: str
    task: Any
    context: Dict[str, Any]
    reason: Optional[str] = None


@dataclass
class HandoffResponse:
    """Response to a handoff request"""
    accepted: bool
    reason: Optional[str] = None
    alternative_agent: Optional[str] = None


class HandoffProtocol(Protocol):
    """Protocol for handing off tasks between agents"""
    
    def __init__(self, config: ProtocolConfig):
        super().__init__(config)
        
        # Extract rules
        self.require_acknowledgment = config.rules.get('require_acknowledgment', True)
        self.max_handoffs = config.rules.get('max_handoffs', 3)
        self.timeout_per_handoff = config.rules.get('timeout_per_handoff', 30.0)
        self.escalation_on_reject = config.rules.get('escalation_on_reject', True)
        self.escalation_agent = config.rules.get('escalation_agent', 'supervisor')
    
    async def execute(self, participants: List[Any], initial_data: Any) -> Any:
        """
        Execute a handoff protocol
        
        Args:
            participants: List of agents (must include source and target)
            initial_data: Dictionary with 'from_agent', 'to_agent', 'task', 'context'
            
        Returns:
            The result of the handoff
        """
        from_agent_name = initial_data.get('from_agent')
        to_agent_name = initial_data.get('to_agent')
        task = initial_data.get('task')
        context = initial_data.get('context', {})
        
        # Find agents
        from_agent = self._find_agent(participants, from_agent_name)
        to_agent = self._find_agent(participants, to_agent_name)
        
        if not from_agent or not to_agent:
            raise ValueError(f"Could not find agents: {from_agent_name}, {to_agent_name}")
        
        self.logger.info(f"Initiating handoff from {from_agent_name} to {to_agent_name}")
        
        handoff_count = 0
        current_agent = from_agent
        target_agent = to_agent
        
        while handoff_count < self.max_handoffs:
            handoff_count += 1
            
            # Create handoff request
            request = HandoffRequest(
                from_agent=current_agent.config.name,
                to_agent=target_agent.config.name,
                task=task,
                context=context,
                reason=f"Handoff attempt {handoff_count}"
            )
            
            # Request handoff
            response = await self._request_handoff(target_agent, request)
            
            if response.accepted:
                self.logger.info(f"Handoff accepted by {target_agent.config.name}")
                
                # Execute task with new agent
                result = await self._execute_with_agent(target_agent, task, context)
                
                return {
                    'success': True,
                    'final_agent': target_agent.config.name,
                    'handoff_count': handoff_count,
                    'result': result
                }
            
            else:
                self.logger.warning(f"Handoff rejected by {target_agent.config.name}: {response.reason}")
                
                # Check if alternative agent suggested
                if response.alternative_agent:
                    alt_agent = self._find_agent(participants, response.alternative_agent)
                    if alt_agent:
                        self.logger.info(f"Trying alternative agent: {response.alternative_agent}")
                        current_agent = target_agent
                        target_agent = alt_agent
                        continue
                
                # Escalate if configured
                if self.escalation_on_reject and handoff_count >= self.max_handoffs:
                    return await self._escalate(participants, task, context, handoff_count)
                
                # Max handoffs reached
                if handoff_count >= self.max_handoffs:
                    break
        
        # Failed to handoff
        return {
            'success': False,
            'reason': f'Max handoffs ({self.max_handoffs}) exceeded',
            'handoff_count': handoff_count
        }
    
    async def _request_handoff(self, agent: Any, request: HandoffRequest) -> HandoffResponse:
        """Request a handoff from an agent"""
        try:
            # Ask agent if they can accept the handoff
            response = await asyncio.wait_for(
                agent.call('accept_handoff',
                    task=request.task,
                    context=request.context,
                    from_agent=request.from_agent
                ),
                timeout=self.timeout_per_handoff
            )
            
            # Record the handoff request
            message = ProtocolMessage(
                sender=request.from_agent,
                receiver=request.to_agent,
                content=request,
                message_type="handoff_request"
            )
            self.add_message(message)
            
            # Parse response
            if isinstance(response, dict):
                return HandoffResponse(
                    accepted=response.get('accepted', False),
                    reason=response.get('reason'),
                    alternative_agent=response.get('alternative_agent')
                )
            else:
                # Simple boolean response
                return HandoffResponse(accepted=bool(response))
        
        except asyncio.TimeoutError:
            self.logger.error(f"Handoff request to {agent.config.name} timed out")
            return HandoffResponse(accepted=False, reason="Timeout")
        
        except Exception as e:
            self.logger.error(f"Error requesting handoff: {e}")
            return HandoffResponse(accepted=False, reason=str(e))
    
    async def _execute_with_agent(self, agent: Any, task: Any, context: Dict[str, Any]) -> Any:
        """Execute the task with the accepting agent"""
        try:
            result = await agent.call('execute_task',
                task=task,
                context=context
            )
            return result
        
        except Exception as e:
            self.logger.error(f"Error executing task with {agent.config.name}: {e}")
            raise
    
    async def _escalate(self, participants: List[Any], task: Any, 
                       context: Dict[str, Any], handoff_count: int) -> Dict[str, Any]:
        """Escalate to supervisor or designated escalation agent"""
        self.logger.info(f"Escalating after {handoff_count} failed handoffs")
        
        # Find escalation agent
        escalation_agent = self._find_agent(participants, self.escalation_agent)
        
        if not escalation_agent:
            return {
                'success': False,
                'reason': f'Escalation agent "{self.escalation_agent}" not found',
                'handoff_count': handoff_count
            }
        
        # Execute with escalation agent
        try:
            result = await self._execute_with_agent(escalation_agent, task, context)
            
            return {
                'success': True,
                'final_agent': escalation_agent.config.name,
                'escalated': True,
                'handoff_count': handoff_count,
                'result': result
            }
        
        except Exception as e:
            return {
                'success': False,
                'reason': f'Escalation failed: {e}',
                'handoff_count': handoff_count
            }
    
    def _find_agent(self, participants: List[Any], name: str) -> Optional[Any]:
        """Find an agent by name"""
        for agent in participants:
            if agent.config.name == name:
                return agent
        return None


if __name__ == "__main__":
    print("Handoff protocol loaded successfully")
