"""Tests for CORD Parser"""

import pytest
from cord.compiler.parser import CordParser
from cord.compiler.ast_nodes import Program, AgentDefinition, SwarmDefinition


@pytest.fixture
def parser():
    return CordParser()


def test_parse_simple_agent(parser):
    """Test parsing a simple agent definition"""
    code = '''
agent "test_agent" {
  model = "gpt-4"
  role  = "Test Agent"
}
'''
    ast = parser.parse(code)
    assert isinstance(ast, Program)
    assert len(ast.definitions) == 1
    assert isinstance(ast.definitions[0], AgentDefinition)
    assert ast.definitions[0].name == "test_agent"


def test_parse_agent_with_interface(parser):
    """Test parsing agent with interface"""
    code = '''
agent "test_agent" {
  model = "gpt-4"
  
  interface {
    input  = string
    output = string
  }
}
'''
    ast = parser.parse(code)
    agent = ast.definitions[0]
    assert agent.interface is not None


def test_parse_simple_swarm(parser):
    """Test parsing a simple swarm"""
    code = '''
swarm "test_swarm" {
  memory {
    input: string
  }
  
  flow {
    return memory.input
  }
}
'''
    ast = parser.parse(code)
    assert isinstance(ast.definitions[0], SwarmDefinition)
    assert ast.definitions[0].name == "test_swarm"


def test_parse_invalid_syntax(parser):
    """Test that invalid syntax raises error"""
    code = '''
agent "test" {
  invalid syntax here
}
'''
    with pytest.raises(SyntaxError):
        parser.parse(code)


def test_validate_syntax(parser):
    """Test syntax validation"""
    valid_code = 'agent "test" { model = "gpt-4" }'
    invalid_code = 'agent "test" { invalid }'
    
    assert parser.validate_syntax(valid_code) == True
    assert parser.validate_syntax(invalid_code) == False
