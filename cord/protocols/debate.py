"""Debate Protocol

Implements turn-based debate between agents.
"""

import asyncio
from typing import List, Any, Dict
from .base import Protocol, ProtocolConfig, ProtocolMessage, ProtocolType


class DebateProtocol(Protocol):
    """Turn-based debate protocol"""
    
    def __init__(self, config: ProtocolConfig):
        super().__init__(config)
        
        # Extract rules
        self.max_rounds = config.rules.get('rounds', 5)
        self.forbid_repetition = config.rules.get('forbid_repetition', True)
        self.require_citation = config.rules.get('require_citation', False)
        self.consensus_method = config.rules.get('consensus', 'majority_vote')
    
    async def execute(self, participants: List[Any], initial_data: Any) -> Any:
        """
        Execute a debate between participants
        
        Args:
            participants: List of agent participants
            initial_data: The topic or question to debate
            
        Returns:
            The consensus result or final positions
        """
        self.state.participants = [p.config.name for p in participants]
        self.logger.info(f"Starting debate with {len(participants)} participants")
        
        topic = initial_data
        previous_arguments = set()
        
        for round_num in range(self.max_rounds):
            self.state.round = round_num + 1
            self.logger.info(f"Debate round {self.state.round}/{self.max_rounds}")
            
            # Each participant takes a turn
            for participant in participants:
                # Build context from previous messages
                context = self._build_context()
                
                # Get participant's argument
                prompt = self._build_debate_prompt(topic, context, round_num)
                
                try:
                    response = await participant.call('debate', prompt=prompt)
                    
                    # Check for repetition
                    if self.forbid_repetition:
                        if response in previous_arguments:
                            self.logger.warning(f"{participant.config.name} repeated an argument")
                            continue
                        previous_arguments.add(response)
                    
                    # Record the message
                    message = ProtocolMessage(
                        sender=participant.config.name,
                        receiver=None,  # Broadcast
                        content=response,
                        message_type="argument",
                        metadata={'round': round_num}
                    )
                    self.add_message(message)
                
                except Exception as e:
                    self.logger.error(f"Error getting argument from {participant.config.name}: {e}")
            
            # Check for early consensus
            if await self._check_consensus(participants):
                self.logger.info(f"Consensus reached in round {round_num + 1}")
                break
        
        # Determine final result
        result = await self._determine_result(participants)
        self.state.result = result
        self.state.is_complete = True
        
        return result
    
    def _build_context(self) -> str:
        """Build context from previous messages"""
        context = "Previous arguments:\n"
        for msg in self.state.messages:
            context += f"- {msg.sender}: {msg.content}\n"
        return context
    
    def _build_debate_prompt(self, topic: str, context: str, round_num: int) -> str:
        """Build the debate prompt"""
        prompt = f"Topic: {topic}\n\n"
        prompt += context
        prompt += f"\nRound {round_num + 1}: Provide your argument or response."
        
        if self.require_citation:
            prompt += " Please include citations for your claims."
        
        return prompt
    
    async def _check_consensus(self, participants: List[Any]) -> bool:
        """Check if consensus has been reached"""
        # Simple implementation: check if all recent arguments are similar
        # In a real implementation, this would use semantic similarity
        return False
    
    async def _determine_result(self, participants: List[Any]) -> Dict[str, Any]:
        """Determine the final result of the debate"""
        if self.consensus_method == 'majority_vote':
            # Have participants vote on the best argument
            votes = await self._conduct_vote(participants)
            winner = max(votes, key=votes.get)
            
            return {
                'method': 'majority_vote',
                'winner': winner,
                'votes': votes,
                'all_arguments': [msg.content for msg in self.state.messages]
            }
        
        else:
            # Return all arguments
            return {
                'method': 'no_consensus',
                'all_arguments': [msg.content for msg in self.state.messages]
            }
    
    async def _conduct_vote(self, participants: List[Any]) -> Dict[str, int]:
        """Conduct a vote among participants"""
        votes = {p.config.name: 0 for p in participants}
        
        for participant in participants:
            try:
                # Ask participant to vote
                vote = await participant.call('vote', 
                    options=[p.config.name for p in participants],
                    context=self._build_context()
                )
                
                if vote in votes:
                    votes[vote] += 1
            
            except Exception as e:
                self.logger.error(f"Error getting vote from {participant.config.name}: {e}")
        
        return votes


if __name__ == "__main__":
    print("Debate protocol loaded successfully")
