import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from cord.runtime.agent_interface import AgentConfig, AgentType, AgentRequest
from cord.integrations.sovereign import SovereignAgent

@pytest.fixture
def sovereign_config():
    return AgentConfig(
        name="test_sovereign",
        agent_type=AgentType.SOVEREIGN,
        model="sovereign-v5",
        timeout=10.0
    )

@pytest.mark.asyncio
async def test_sovereign_identity_verification(sovereign_config):
    """Test that the agent verifies identity with the node."""
    agent = SovereignAgent(sovereign_config, base_url="http://mock-node:8000")
    
    with patch('aiohttp.ClientSession') as MockSession:
        mock_session = MockSession.return_value
        mock_session.__aenter__.return_value = mock_session
        
        # Create context managers for each call
        cm_identity = AsyncMock()
        resp_identity = AsyncMock()
        resp_identity.status = 200
        resp_identity.json.return_value = {"silicon_sigil": "TEST_SIGIL_123"}
        cm_identity.__aenter__.return_value = resp_identity
        
        cm_health = AsyncMock()
        resp_health = AsyncMock()
        resp_health.status = 200
        resp_health.json.return_value = {"axioms_verified": True}
        cm_health.__aenter__.return_value = resp_health
        
        # Configure get to return each context manager in sequence
        mock_session.get.side_effect = [cm_identity, cm_health]
        
        await agent._verify_connection()
        
        assert agent.silicon_sigil == "TEST_SIGIL_123"
        assert agent.verified_axioms is True

@pytest.mark.asyncio
async def test_sovereign_execute_request(sovereign_config):
    """Test executing a request via the Sovereign node."""
    agent = SovereignAgent(sovereign_config, base_url="http://mock-node:8000")
    agent.silicon_sigil = "PRE_VERIFIED_SIGIL" # Skip verification
    
    request = AgentRequest(
        method="generate_text",
        arguments={"prompt": "Hello"}
    )
    
    with patch('aiohttp.ClientSession') as MockSession:
        mock_session = MockSession.return_value
        mock_session.__aenter__.return_value = mock_session
        
        cm_post = AsyncMock()
        resp_post = AsyncMock()
        resp_post.status = 200
        resp_post.json.return_value = {
            "choices": [{"message": {"content": "Sovereign Response"}}],
            "usage": {"total_tokens": 10},
            "safety_log": ["Axiom Check: PASS"]
        }
        cm_post.__aenter__.return_value = resp_post
        
        mock_session.post.return_value = cm_post
        
        response = await agent.execute(request)
        
        assert response.success is True
        assert response.result == "Sovereign Response"
        assert response.metadata["verified_safe"] is True
        assert response.metadata["silicon_sigil"] == "PRE_VERIFIED_SIGIL"
