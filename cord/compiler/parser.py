"""CORD Parser

Parses .cord files into Abstract Syntax Trees using Lark.
"""

import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from lark import Lark, Transformer, Token, Tree
from lark.exceptions import LarkError

from .ast_nodes import (
    Program, AgentDefinition, SwarmDefinition, ProtocolDefinition,
    SchemaDefinition, ImportStatement, TypeRef, InterfaceBlock,
    ConstraintsBlock, MemoryBlock, MemoryVariable, FlowBlock,
    PolicyBlock, RulesBlock, SchemaField, Expression,
    LiteralExpression, VariableExpression, MemoryAccessExpression,
    AgentCallExpression, ListExpression, MapExpression,
    FlowStatement, AssignmentStatement, ConditionalStatement,
    MatchStatement, MatchCase, ParallelBlock, ForLoop, WhileLoop,
    ReturnStatement
)


class CordTransformer(Transformer):
    """Transforms Lark parse tree into CORD AST"""
    
    def program(self, items):
        """Transform program node"""
        return Program(definitions=items)
    
    def import_stmt(self, items):
        """Transform import statement"""
        path = items[0].value.strip('"\'')
        alias = items[1].value if len(items) > 1 else None
        return ImportStatement(path=path, alias=alias)
    
    def agent_def(self, items):
        """Transform agent definition"""
        name = items[0].value.strip('"\'')
        agent = AgentDefinition(name=name)
        
        # Process agent body properties
        for item in items[1:]:
            if isinstance(item, dict):
                for key, value in item.items():
                    setattr(agent, key, value)
            elif isinstance(item, InterfaceBlock):
                agent.interface = item
            elif isinstance(item, ConstraintsBlock):
                agent.constraints = item
        
        return agent
    
    def agent_body(self, items):
        """Transform agent body"""
        result = {}
        for item in items:
            if isinstance(item, dict):
                result.update(item)
            elif isinstance(item, (InterfaceBlock, ConstraintsBlock)):
                return item
        return result
    
    def interface_block(self, items):
        """Transform interface block"""
        interface = InterfaceBlock()
        for item in items:
            if isinstance(item, dict):
                if 'input' in item:
                    interface.input_type = item['input']
                if 'output' in item:
                    interface.output_type = item['output']
        return interface
    
    def constraints_block(self, items):
        """Transform constraints block"""
        constraints = ConstraintsBlock()
        for item in items:
            if isinstance(item, dict):
                for key, value in item.items():
                    setattr(constraints, key, value)
        return constraints
    
    def swarm_def(self, items):
        """Transform swarm definition"""
        name = items[0].value.strip('"\'')
        swarm = SwarmDefinition(name=name)
        
        for item in items[1:]:
            if isinstance(item, MemoryBlock):
                swarm.memory = item
            elif isinstance(item, FlowBlock):
                swarm.flow = item
            elif isinstance(item, PolicyBlock):
                swarm.policy = item
        
        return swarm
    
    def memory_block(self, items):
        """Transform memory block"""
        variables = []
        for item in items:
            if isinstance(item, MemoryVariable):
                variables.append(item)
        return MemoryBlock(variables=variables)
    
    def memory_property(self, items):
        """Transform memory property"""
        name = items[0].value
        type_ref = items[1]
        return MemoryVariable(name=name, type_ref=type_ref)
    
    def flow_block(self, items):
        """Transform flow block"""
        return FlowBlock(statements=items)
    
    def assignment(self, items):
        """Transform assignment statement"""
        var_name = items[0].value
        expression = items[1]
        return AssignmentStatement(variable_name=var_name, expression=expression)
    
    def agent_call(self, items):
        """Transform agent call"""
        agent_name = items[0].value
        method_name = items[1].value
        arguments = items[2] if len(items) > 2 else {}
        return AgentCallExpression(
            agent_name=agent_name,
            method_name=method_name,
            arguments=arguments
        )
    
    def argument_list(self, items):
        """Transform argument list"""
        args = {}
        for item in items:
            if isinstance(item, dict):
                args.update(item)
        return args
    
    def argument(self, items):
        """Transform single argument"""
        name = items[0].value
        expression = items[1]
        return {name: expression}
    
    def conditional(self, items):
        """Transform conditional statement"""
        condition = items[0]
        true_branch = items[1] if len(items) > 1 else []
        false_branch = items[2] if len(items) > 2 else []
        return ConditionalStatement(
            condition=condition,
            true_branch=true_branch,
            false_branch=false_branch
        )
    
    def match_statement(self, items):
        """Transform match statement"""
        expression = items[0]
        cases = items[1:]
        return MatchStatement(expression=expression, cases=cases)
    
    def match_case(self, items):
        """Transform match case"""
        pattern = items[0].value.strip('"\'')
        statement = items[1]
        return MatchCase(pattern=pattern, statement=statement)
    
    def parallel_block(self, items):
        """Transform parallel block"""
        return ParallelBlock(statements=items)
    
    def loop_statement(self, items):
        """Transform loop statement"""
        if len(items) == 3:  # for loop
            var_name = items[0].value
            iterable = items[1]
            body = items[2]
            return ForLoop(variable_name=var_name, iterable=iterable, body=body)
        else:  # while loop
            condition = items[0]
            body = items[1]
            return WhileLoop(condition=condition, body=body)
    
    def return_statement(self, items):
        """Transform return statement"""
        return ReturnStatement(expression=items[0])
    
    def policy_block(self, items):
        """Transform policy block"""
        policy = PolicyBlock()
        for item in items:
            if isinstance(item, dict):
                for key, value in item.items():
                    setattr(policy, key, value)
        return policy
    
    def protocol_def(self, items):
        """Transform protocol definition"""
        name = items[0].value.strip('"\'')
        protocol = ProtocolDefinition(name=name)
        
        for item in items[1:]:
            if isinstance(item, dict):
                for key, value in item.items():
                    setattr(protocol, key, value)
            elif isinstance(item, RulesBlock):
                protocol.rules = item
        
        return protocol
    
    def rules_block(self, items):
        """Transform rules block"""
        rules = {}
        for item in items:
            if isinstance(item, dict):
                rules.update(item)
        return RulesBlock(rules=rules)
    
    def schema_def(self, items):
        """Transform schema definition"""
        name = items[0].value
        fields = items[1:]
        return SchemaDefinition(name=name, fields=fields)
    
    def schema_field(self, items):
        """Transform schema field"""
        name = items[0].value
        type_ref = items[1]
        default_value = items[2] if len(items) > 2 else None
        return SchemaField(name=name, type_ref=type_ref, default_value=default_value)
    
    def type_ref(self, items):
        """Transform type reference"""
        if len(items) == 1:
            return items[0]
        return items[0]  # Handle complex types
    
    def primitive_type(self, items):
        """Transform primitive type"""
        type_name = items[0].value
        return TypeRef(name=type_name, is_primitive=True)
    
    def complex_type(self, items):
        """Transform complex type"""
        # Handle list<T>, map<K,V>, optional<T>
        type_name = str(items[0])
        inner_types = items[1:]
        return TypeRef(
            name=type_name,
            is_primitive=False,
            is_complex=True,
            inner_types=inner_types
        )
    
    def expression(self, items):
        """Transform expression"""
        return items[0]
    
    def NAME(self, token):
        """Transform NAME token"""
        return VariableExpression(name=token.value)
    
    def STRING(self, token):
        """Transform STRING token"""
        value = token.value.strip('"\'')
        return LiteralExpression(value=value, value_type="string")
    
    def NUMBER(self, token):
        """Transform NUMBER token"""
        value = token.value
        if '.' in value:
            return LiteralExpression(value=float(value), value_type="float")
        return LiteralExpression(value=int(value), value_type="int")


class CordParser:
    """Main parser class for CORD language"""
    
    def __init__(self):
        """Initialize the parser with the grammar"""
        grammar_path = Path(__file__).parent / "grammar.lark"
        
        if not grammar_path.exists():
            raise FileNotFoundError(f"Grammar file not found: {grammar_path}")
        
        with open(grammar_path, 'r') as f:
            grammar = f.read()
        
        self.parser = Lark(
            grammar,
            start='program',
            parser='lalr',
            transformer=CordTransformer()
        )
    
    def parse(self, source_code: str) -> Program:
        """Parse CORD source code into an AST
        
        Args:
            source_code: The CORD source code as a string
            
        Returns:
            Program AST node
            
        Raises:
            LarkError: If parsing fails
        """
        try:
            ast = self.parser.parse(source_code)
            return ast
        except LarkError as e:
            raise SyntaxError(f"Failed to parse CORD code: {e}")
    
    def parse_file(self, file_path: str) -> Program:
        """Parse a CORD file into an AST
        
        Args:
            file_path: Path to the .cord file
            
        Returns:
            Program AST node
            
        Raises:
            FileNotFoundError: If file doesn't exist
            SyntaxError: If parsing fails
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"CORD file not found: {file_path}")
        
        with open(path, 'r') as f:
            source_code = f.read()
        
        return self.parse(source_code)
    
    def validate_syntax(self, source_code: str) -> bool:
        """Check if source code has valid syntax
        
        Args:
            source_code: The CORD source code as a string
            
        Returns:
            True if syntax is valid, False otherwise
        """
        try:
            self.parse(source_code)
            return True
        except (LarkError, SyntaxError):
            return False


if __name__ == "__main__":
    # Test the parser
    parser = CordParser()
    
    test_code = '''
agent "test_agent" {
  model = "gpt-4"
  role  = "Test Agent"
}

swarm "test_swarm" {
  memory {
    input: string
  }
  
  flow {
    result = test_agent.process(input=memory.input)
    return result
  }
}
'''
    
    try:
        ast = parser.parse(test_code)
        print("Parsing successful!")
        print(f"AST: {ast}")
    except Exception as e:
        print(f"Parsing failed: {e}")
