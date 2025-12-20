"""Tests for CORD Runtime"""

import pytest
import asyncio
from cord.runtime.agent_interface import (
    AgentInterface, AgentConfig, AgentType, AgentRequest,
    FunctionAgent, AgentFactory
)
from cord.runtime.state_manager import StateManager


@pytest.fixture
def state_manager():
    return StateManager()  # In-memory storage


@pytest.mark.asyncio
async def test_function_agent():
    """Test function-based agent"""
    def greet(name: str) -> str:
        return f"Hello, {name}!"
    
    config = AgentConfig(
        name="greeter",
        agent_type=AgentType.FUNCTION
    )
    
    agent = FunctionAgent(config, functions={'greet': greet})
    result = await agent.call('greet', name='Alice')
    
    assert result == "Hello, Alice!"
    assert agent.call_count == 1


@pytest.mark.asyncio
async def test_agent_factory():
    """Test agent factory"""
    def add(a: int, b: int) -> int:
        return a + b
    
    config = AgentConfig(
        name="calculator",
        agent_type=AgentType.FUNCTION
    )
    
    agent = AgentFactory.create_agent(config, functions={'add': add})
    result = await agent.call('add', a=5, b=3)
    
    assert result == 8


def test_state_manager_create_execution(state_manager):
    """Test creating an execution"""
    history = state_manager.create_execution("test-123", "test_swarm")
    
    assert history.execution_id == "test-123"
    assert history.swarm_name == "test_swarm"
    assert history.status == "running"


def test_state_manager_save_snapshot(state_manager):
    """Test saving state snapshots"""
    state_manager.create_execution("test-123", "test_swarm")
    
    memory = {"input": "hello", "output": None}
    snapshot = state_manager.save_snapshot("test-123", memory, iteration=0)
    
    assert snapshot.execution_id == "test-123"
    assert snapshot.memory == memory
    assert snapshot.iteration == 0


def test_state_manager_complete_execution(state_manager):
    """Test completing an execution"""
    state_manager.create_execution("test-123", "test_swarm")
    state_manager.complete_execution("test-123", result="success")
    
    history = state_manager.get_execution("test-123")
    assert history.status == "completed"
    assert history.final_result == "success"


def test_state_manager_restore_snapshot(state_manager):
    """Test restoring from snapshot"""
    state_manager.create_execution("test-123", "test_swarm")
    
    memory1 = {"counter": 0}
    state_manager.save_snapshot("test-123", memory1, iteration=0)
    
    memory2 = {"counter": 5}
    state_manager.save_snapshot("test-123", memory2, iteration=1)
    
    # Restore latest
    restored = state_manager.restore_from_snapshot("test-123")
    assert restored["counter"] == 5
    
    # Restore specific snapshot
    restored = state_manager.restore_from_snapshot("test-123", snapshot_index=0)
    assert restored["counter"] == 0
