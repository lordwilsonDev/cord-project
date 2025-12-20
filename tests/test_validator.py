"""Tests for CORD Validator"""

import pytest
from cord.compiler.parser import CordParser
from cord.compiler.validator import CordValidator, ValidationErrorType


@pytest.fixture
def parser():
    return CordParser()


@pytest.fixture
def validator():
    return CordValidator()


def test_validate_valid_program(parser, validator):
    """Test validation of a valid program"""
    code = '''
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
  }
  
  flow {
    result = test_agent.process(input=memory.input)
    return result
  }
  
  policy {
    max_iterations = 5
  }
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    assert result.is_valid == True
    assert len(result.errors) == 0


def test_validate_duplicate_agent(parser, validator):
    """Test detection of duplicate agent definitions"""
    code = '''
agent "test_agent" {
  model = "gpt-4"
}

agent "test_agent" {
  model = "gpt-3.5-turbo"
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    assert result.is_valid == False
    assert any(e.error_type == ValidationErrorType.DUPLICATE_DEFINITION for e in result.errors)


def test_validate_undefined_agent(parser, validator):
    """Test detection of undefined agent reference"""
    code = '''
swarm "test_swarm" {
  memory {
    input: string
  }
  
  flow {
    result = undefined_agent.process(input=memory.input)
  }
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    assert result.is_valid == False
    assert any(e.error_type == ValidationErrorType.UNDEFINED_REFERENCE for e in result.errors)


def test_validate_invalid_timeout(parser, validator):
    """Test detection of invalid timeout format"""
    code = '''
agent "test_agent" {
  model = "gpt-4"
  
  constraints {
    timeout = "invalid"
  }
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    assert result.is_valid == False
    assert any(e.error_type == ValidationErrorType.INVALID_CONSTRAINT for e in result.errors)


def test_validate_missing_model(parser, validator):
    """Test detection of missing model in agent"""
    code = '''
agent "test_agent" {
  role = "Test Agent"
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    assert result.is_valid == False


def test_validate_loop_warning(parser, validator):
    """Test warning for loops without max_iterations"""
    code = '''
agent "test_agent" {
  model = "gpt-4"
  
  interface {
    input  = string
    output = string
  }
}

swarm "test_swarm" {
  memory {
    counter: int
  }
  
  flow {
    while memory.counter {
      result = test_agent.process(input="test")
    }
  }
}
'''
    ast = parser.parse(code)
    result = validator.validate(ast)
    # Should have warnings about infinite loops
    assert len(result.warnings) > 0
