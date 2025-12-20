"""Tests for CORD Protocols"""

import pytest
import asyncio
from cord.protocols.base import Protocol, ProtocolConfig, ProtocolType
from cord.protocols.voting import VotingProtocol
from cord.runtime.agent_interface import AgentConfig, AgentType, FunctionAgent


class MockAgent:
    """Mock agent for testing"""
    def __init__(self, name: str, vote_choice: str):
        self.config = AgentConfig(name=name, agent_type=AgentType.FUNCTION)
        self.vote_choice = vote_choice
    
    async def call(self, method: str, **kwargs):
        if method == 'vote':
            return self.vote_choice
        return None


@pytest.mark.asyncio
async def test_voting_protocol_majority():
    """Test voting protocol with majority consensus"""
    config = ProtocolConfig(
        name="test_vote",
        protocol_type=ProtocolType.VOTING,
        rules={
            'consensus': 'majority',
            'min_voters': 3
        }
    )
    
    protocol = VotingProtocol(config)
    
    # Create mock agents
    agents = [
        MockAgent("agent1", "option_a"),
        MockAgent("agent2", "option_a"),
        MockAgent("agent3", "option_b"),
    ]
    
    initial_data = {
        'question': 'Choose an option',
        'options': ['option_a', 'option_b']
    }
    
    result = await protocol.execute(agents, initial_data)
    
    assert result['winner'] == 'option_a'
    assert result['consensus_reached'] == True
    assert result['total_votes'] == 3


@pytest.mark.asyncio
async def test_voting_protocol_unanimous():
    """Test voting protocol with unanimous consensus"""
    config = ProtocolConfig(
        name="test_vote",
        protocol_type=ProtocolType.VOTING,
        rules={
            'consensus': 'unanimous',
            'min_voters': 2
        }
    )
    
    protocol = VotingProtocol(config)
    
    # All vote the same
    agents = [
        MockAgent("agent1", "option_a"),
        MockAgent("agent2", "option_a"),
    ]
    
    initial_data = {
        'question': 'Choose an option',
        'options': ['option_a', 'option_b']
    }
    
    result = await protocol.execute(agents, initial_data)
    
    assert result['winner'] == 'option_a'
    assert result['consensus_reached'] == True


@pytest.mark.asyncio
async def test_voting_protocol_no_consensus():
    """Test voting protocol when no consensus is reached"""
    config = ProtocolConfig(
        name="test_vote",
        protocol_type=ProtocolType.VOTING,
        rules={
            'consensus': 'unanimous',
            'min_voters': 2
        }
    )
    
    protocol = VotingProtocol(config)
    
    # Split vote
    agents = [
        MockAgent("agent1", "option_a"),
        MockAgent("agent2", "option_b"),
    ]
    
    initial_data = {
        'question': 'Choose an option',
        'options': ['option_a', 'option_b']
    }
    
    result = await protocol.execute(agents, initial_data)
    
    assert result['consensus_reached'] == False
