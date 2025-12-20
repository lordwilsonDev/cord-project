"""Voting Protocol

Implements various voting mechanisms for agent consensus.
"""

import asyncio
from typing import List, Any, Dict
from collections import Counter
from .base import Protocol, ProtocolConfig, ProtocolMessage, ProtocolType


class VotingProtocol(Protocol):
    """Voting protocol for agent consensus"""
    
    def __init__(self, config: ProtocolConfig):
        super().__init__(config)
        
        # Extract rules
        self.consensus_type = config.rules.get('consensus', 'majority')  # majority, unanimous, plurality
        self.min_voters = config.rules.get('min_voters', 1)
        self.allow_abstain = config.rules.get('allow_abstain', False)
        self.weighted = config.rules.get('weighted', False)
    
    async def execute(self, participants: List[Any], initial_data: Any) -> Any:
        """
        Execute a vote among participants
        
        Args:
            participants: List of agent participants
            initial_data: Dictionary with 'question' and 'options'
            
        Returns:
            The voting result
        """
        self.state.participants = [p.config.name for p in participants]
        
        if len(participants) < self.min_voters:
            raise ValueError(f"Not enough voters: {len(participants)} < {self.min_voters}")
        
        question = initial_data.get('question', 'Vote on the following:')
        options = initial_data.get('options', [])
        
        if not options:
            raise ValueError("No voting options provided")
        
        self.logger.info(f"Starting vote: {question}")
        self.logger.info(f"Options: {options}")
        
        # Collect votes
        votes = await self._collect_votes(participants, question, options)
        
        # Determine result based on consensus type
        result = self._determine_result(votes, options)
        
        self.state.result = result
        self.state.is_complete = True
        
        return result
    
    async def _collect_votes(self, participants: List[Any], 
                            question: str, options: List[str]) -> Dict[str, str]:
        """Collect votes from all participants"""
        votes = {}
        
        for participant in participants:
            try:
                # Ask participant to vote
                vote = await participant.call('vote',
                    question=question,
                    options=options
                )
                
                # Validate vote
                if vote not in options:
                    if self.allow_abstain and vote == 'abstain':
                        votes[participant.config.name] = 'abstain'
                    else:
                        self.logger.warning(f"Invalid vote from {participant.config.name}: {vote}")
                        continue
                else:
                    votes[participant.config.name] = vote
                
                # Record the vote
                message = ProtocolMessage(
                    sender=participant.config.name,
                    receiver=None,
                    content=vote,
                    message_type="vote"
                )
                self.add_message(message)
            
            except Exception as e:
                self.logger.error(f"Error getting vote from {participant.config.name}: {e}")
        
        return votes
    
    def _determine_result(self, votes: Dict[str, str], options: List[str]) -> Dict[str, Any]:
        """Determine the voting result"""
        # Count votes
        vote_counts = Counter(votes.values())
        
        # Remove abstentions from count
        if 'abstain' in vote_counts:
            abstentions = vote_counts.pop('abstain')
        else:
            abstentions = 0
        
        total_votes = sum(vote_counts.values())
        
        if total_votes == 0:
            return {
                'winner': None,
                'consensus_reached': False,
                'reason': 'No valid votes',
                'votes': dict(vote_counts),
                'abstentions': abstentions
            }
        
        # Get the winner
        winner = vote_counts.most_common(1)[0][0] if vote_counts else None
        winner_count = vote_counts[winner] if winner else 0
        
        # Check consensus based on type
        consensus_reached = False
        
        if self.consensus_type == 'unanimous':
            consensus_reached = (winner_count == total_votes)
        
        elif self.consensus_type == 'majority':
            consensus_reached = (winner_count > total_votes / 2)
        
        elif self.consensus_type == 'plurality':
            # Winner just needs most votes
            consensus_reached = True
        
        return {
            'winner': winner,
            'consensus_reached': consensus_reached,
            'consensus_type': self.consensus_type,
            'votes': dict(vote_counts),
            'abstentions': abstentions,
            'total_votes': total_votes,
            'winner_percentage': (winner_count / total_votes * 100) if total_votes > 0 else 0
        }


if __name__ == "__main__":
    print("Voting protocol loaded successfully")
