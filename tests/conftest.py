"""Pytest configuration and fixtures"""

import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def sample_cord_code():
    """Sample CORD code for testing"""
    return '''
agent "test_agent" {
  model = "gpt-4"
  role  = "Test Agent"
  
  interface {
    input  = string
    output = string
  }
  
  constraints {
    timeout = "30s"
    budget  = "$1.00"
    retries = 3
  }
}

swarm "test_swarm" {
  memory {
    input: string
    result: string
  }

  flow {
    memory.result = test_agent.process(input=memory.input)
    return memory.result
  }
  
  policy {
    on_error = "retry_with_backoff"
    max_iterations = 5
  }
}
'''
