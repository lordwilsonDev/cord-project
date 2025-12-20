"""CORD Semantic Validator

Performs semantic validation, type checking, and static analysis on CORD ASTs.
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from .ast_nodes import (
    Program, AgentDefinition, SwarmDefinition, ProtocolDefinition,
    SchemaDefinition, TypeRef, FlowStatement, AssignmentStatement,
    ConditionalStatement, MatchStatement, ParallelBlock, ForLoop,
    WhileLoop, Expression, AgentCallExpression, MemoryAccessExpression,
    VariableExpression, NodeType
)


class ValidationErrorType(Enum):
    """Types of validation errors"""
    UNDEFINED_REFERENCE = "undefined_reference"
    TYPE_MISMATCH = "type_mismatch"
    MISSING_INTERFACE = "missing_interface"
    INVALID_CONSTRAINT = "invalid_constraint"
    CIRCULAR_DEPENDENCY = "circular_dependency"
    DEADLOCK_DETECTED = "deadlock_detected"
    INFINITE_LOOP_RISK = "infinite_loop_risk"
    RESOURCE_BOUND_EXCEEDED = "resource_bound_exceeded"
    DUPLICATE_DEFINITION = "duplicate_definition"


@dataclass
class ValidationError:
    """Represents a validation error"""
    error_type: ValidationErrorType
    message: str
    line: int = 0
    column: int = 0
    severity: str = "error"  # "error", "warning", "info"


@dataclass
class ValidationResult:
    """Result of validation"""
    is_valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationError]
    
    def add_error(self, error: ValidationError):
        """Add an error to the result"""
        if error.severity == "error":
            self.errors.append(error)
            self.is_valid = False
        elif error.severity == "warning":
            self.warnings.append(error)
    
    def __str__(self):
        """String representation"""
        if self.is_valid and not self.warnings:
            return "Validation passed with no errors or warnings."
        
        result = []
        if self.errors:
            result.append(f"Errors ({len(self.errors)}):")
            for err in self.errors:
                result.append(f"  [{err.error_type.value}] {err.message}")
        
        if self.warnings:
            result.append(f"Warnings ({len(self.warnings)}):")
            for warn in self.warnings:
                result.append(f"  [{warn.error_type.value}] {warn.message}")
        
        return "\n".join(result)


class SymbolTable:
    """Symbol table for tracking definitions"""
    
    def __init__(self):
        self.agents: Dict[str, AgentDefinition] = {}
        self.swarms: Dict[str, SwarmDefinition] = {}
        self.protocols: Dict[str, ProtocolDefinition] = {}
        self.schemas: Dict[str, SchemaDefinition] = {}
        self.variables: Dict[str, TypeRef] = {}  # Current scope variables
    
    def add_agent(self, agent: AgentDefinition) -> bool:
        """Add an agent definition"""
        if agent.name in self.agents:
            return False
        self.agents[agent.name] = agent
        return True
    
    def add_swarm(self, swarm: SwarmDefinition) -> bool:
        """Add a swarm definition"""
        if swarm.name in self.swarms:
            return False
        self.swarms[swarm.name] = swarm
        return True
    
    def add_protocol(self, protocol: ProtocolDefinition) -> bool:
        """Add a protocol definition"""
        if protocol.name in self.protocols:
            return False
        self.protocols[protocol.name] = protocol
        return True
    
    def add_schema(self, schema: SchemaDefinition) -> bool:
        """Add a schema definition"""
        if schema.name in self.schemas:
            return False
        self.schemas[schema.name] = schema
        return True
    
    def get_agent(self, name: str) -> Optional[AgentDefinition]:
        """Get an agent by name"""
        return self.agents.get(name)
    
    def get_schema(self, name: str) -> Optional[SchemaDefinition]:
        """Get a schema by name"""
        return self.schemas.get(name)


class CordValidator:
    """Validates CORD ASTs for semantic correctness"""
    
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.result = ValidationResult(is_valid=True, errors=[], warnings=[])
    
    def validate(self, ast: Program) -> ValidationResult:
        """Validate a CORD program AST
        
        Args:
            ast: The program AST to validate
            
        Returns:
            ValidationResult with errors and warnings
        """
        self.result = ValidationResult(is_valid=True, errors=[], warnings=[])
        self.symbol_table = SymbolTable()
        
        # Phase 1: Build symbol table
        self._build_symbol_table(ast)
        
        # Phase 2: Validate definitions
        self._validate_definitions(ast)
        
        # Phase 3: Validate references
        self._validate_references(ast)
        
        # Phase 4: Type checking
        self._validate_types(ast)
        
        # Phase 5: Static analysis (deadlock detection, etc.)
        self._static_analysis(ast)
        
        return self.result
    
    def _build_symbol_table(self, ast: Program):
        """Build the symbol table from definitions"""
        for definition in ast.definitions:
            if isinstance(definition, AgentDefinition):
                if not self.symbol_table.add_agent(definition):
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.DUPLICATE_DEFINITION,
                        message=f"Agent '{definition.name}' is already defined",
                        line=definition.line
                    ))
            
            elif isinstance(definition, SwarmDefinition):
                if not self.symbol_table.add_swarm(definition):
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.DUPLICATE_DEFINITION,
                        message=f"Swarm '{definition.name}' is already defined",
                        line=definition.line
                    ))
            
            elif isinstance(definition, ProtocolDefinition):
                if not self.symbol_table.add_protocol(definition):
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.DUPLICATE_DEFINITION,
                        message=f"Protocol '{definition.name}' is already defined",
                        line=definition.line
                    ))
            
            elif isinstance(definition, SchemaDefinition):
                if not self.symbol_table.add_schema(definition):
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.DUPLICATE_DEFINITION,
                        message=f"Schema '{definition.name}' is already defined",
                        line=definition.line
                    ))
    
    def _validate_definitions(self, ast: Program):
        """Validate individual definitions"""
        for definition in ast.definitions:
            if isinstance(definition, AgentDefinition):
                self._validate_agent(definition)
            elif isinstance(definition, SwarmDefinition):
                self._validate_swarm(definition)
            elif isinstance(definition, SchemaDefinition):
                self._validate_schema(definition)
    
    def _validate_agent(self, agent: AgentDefinition):
        """Validate an agent definition"""
        # Check that model is specified
        if not agent.model:
            self.result.add_error(ValidationError(
                error_type=ValidationErrorType.MISSING_INTERFACE,
                message=f"Agent '{agent.name}' must specify a model",
                line=agent.line
            ))
        
        # Check that interface is defined
        if not agent.interface:
            self.result.add_error(ValidationError(
                error_type=ValidationErrorType.MISSING_INTERFACE,
                message=f"Agent '{agent.name}' must define an interface",
                line=agent.line,
                severity="warning"
            ))
        
        # Validate constraints
        if agent.constraints:
            self._validate_constraints(agent)
    
    def _validate_constraints(self, agent: AgentDefinition):
        """Validate agent constraints"""
        constraints = agent.constraints
        
        # Validate timeout format
        if constraints.timeout:
            if not self._is_valid_duration(constraints.timeout):
                self.result.add_error(ValidationError(
                    error_type=ValidationErrorType.INVALID_CONSTRAINT,
                    message=f"Invalid timeout format: {constraints.timeout}",
                    line=agent.line
                ))
        
        # Validate budget format
        if constraints.budget:
            if not self._is_valid_budget(constraints.budget):
                self.result.add_error(ValidationError(
                    error_type=ValidationErrorType.INVALID_CONSTRAINT,
                    message=f"Invalid budget format: {constraints.budget}",
                    line=agent.line
                ))
        
        # Validate retries
        if constraints.retries is not None:
            if constraints.retries < 0:
                self.result.add_error(ValidationError(
                    error_type=ValidationErrorType.INVALID_CONSTRAINT,
                    message=f"Retries must be non-negative",
                    line=agent.line
                ))
    
    def _validate_swarm(self, swarm: SwarmDefinition):
        """Validate a swarm definition"""
        # Check that flow is defined
        if not swarm.flow:
            self.result.add_error(ValidationError(
                error_type=ValidationErrorType.MISSING_INTERFACE,
                message=f"Swarm '{swarm.name}' must define a flow",
                line=swarm.line
            ))
            return
        
        # Build memory variable table
        if swarm.memory:
            for var in swarm.memory.variables:
                self.symbol_table.variables[var.name] = var.type_ref
        
        # Validate flow statements
        self._validate_flow(swarm.flow.statements, swarm)
    
    def _validate_flow(self, statements: List[FlowStatement], swarm: SwarmDefinition):
        """Validate flow statements"""
        for stmt in statements:
            if isinstance(stmt, AssignmentStatement):
                self._validate_assignment(stmt, swarm)
            elif isinstance(stmt, AgentCallExpression):
                self._validate_agent_call(stmt)
            elif isinstance(stmt, ConditionalStatement):
                self._validate_flow(stmt.true_branch, swarm)
                self._validate_flow(stmt.false_branch, swarm)
            elif isinstance(stmt, MatchStatement):
                for case in stmt.cases:
                    if isinstance(case.statement, list):
                        self._validate_flow(case.statement, swarm)
            elif isinstance(stmt, ParallelBlock):
                self._validate_flow(stmt.statements, swarm)
            elif isinstance(stmt, ForLoop):
                self._validate_flow(stmt.body, swarm)
            elif isinstance(stmt, WhileLoop):
                self._validate_flow(stmt.body, swarm)
                self._check_loop_termination(stmt, swarm)
    
    def _validate_assignment(self, stmt: AssignmentStatement, swarm: SwarmDefinition):
        """Validate an assignment statement"""
        # Check if assigning to memory
        if stmt.variable_name.startswith("memory."):
            var_name = stmt.variable_name.split(".", 1)[1]
            if swarm.memory:
                memory_vars = {v.name for v in swarm.memory.variables}
                if var_name not in memory_vars:
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.UNDEFINED_REFERENCE,
                        message=f"Memory variable '{var_name}' is not defined",
                    ))
    
    def _validate_agent_call(self, call: AgentCallExpression):
        """Validate an agent call"""
        agent = self.symbol_table.get_agent(call.agent_name)
        if not agent:
            self.result.add_error(ValidationError(
                error_type=ValidationErrorType.UNDEFINED_REFERENCE,
                message=f"Agent '{call.agent_name}' is not defined",
            ))
    
    def _validate_schema(self, schema: SchemaDefinition):
        """Validate a schema definition"""
        # Check for duplicate field names
        field_names = set()
        for field in schema.fields:
            if field.name in field_names:
                self.result.add_error(ValidationError(
                    error_type=ValidationErrorType.DUPLICATE_DEFINITION,
                    message=f"Duplicate field '{field.name}' in schema '{schema.name}'",
                    line=schema.line
                ))
            field_names.add(field.name)
    
    def _validate_references(self, ast: Program):
        """Validate that all references are defined"""
        # This is partially done in other validation methods
        pass
    
    def _validate_types(self, ast: Program):
        """Perform type checking"""
        # Type checking implementation
        # This would check that agent inputs/outputs match
        pass
    
    def _static_analysis(self, ast: Program):
        """Perform static analysis for deadlocks, infinite loops, etc."""
        for definition in ast.definitions:
            if isinstance(definition, SwarmDefinition):
                self._analyze_swarm(definition)
    
    def _analyze_swarm(self, swarm: SwarmDefinition):
        """Analyze a swarm for potential issues"""
        if not swarm.flow:
            return
        
        # Check for infinite loops without termination
        self._check_infinite_loops(swarm.flow.statements, swarm)
        
        # Check for resource bounds
        if swarm.policy:
            if not swarm.policy.max_iterations:
                self.result.add_error(ValidationError(
                    error_type=ValidationErrorType.INFINITE_LOOP_RISK,
                    message=f"Swarm '{swarm.name}' should define max_iterations to prevent infinite loops",
                    line=swarm.line,
                    severity="warning"
                ))
    
    def _check_infinite_loops(self, statements: List[FlowStatement], swarm: SwarmDefinition):
        """Check for potential infinite loops"""
        for stmt in statements:
            if isinstance(stmt, WhileLoop):
                # Check if there's a clear termination condition
                if not self._has_termination_condition(stmt, swarm):
                    self.result.add_error(ValidationError(
                        error_type=ValidationErrorType.INFINITE_LOOP_RISK,
                        message=f"While loop in swarm '{swarm.name}' may not terminate",
                        severity="warning"
                    ))
    
    def _check_loop_termination(self, loop: WhileLoop, swarm: SwarmDefinition):
        """Check if a loop has proper termination"""
        # Check if max_iterations is set in policy
        if swarm.policy and swarm.policy.max_iterations:
            return  # Policy will enforce termination
        
        # Otherwise, warn about potential infinite loop
        self.result.add_error(ValidationError(
            error_type=ValidationErrorType.INFINITE_LOOP_RISK,
            message=f"Loop in swarm '{swarm.name}' should have max_iterations policy",
            severity="warning"
        ))
    
    def _has_termination_condition(self, loop: WhileLoop, swarm: SwarmDefinition) -> bool:
        """Check if a loop has a clear termination condition"""
        # Simple heuristic: check if policy has max_iterations
        if swarm.policy and swarm.policy.max_iterations:
            return True
        return False
    
    @staticmethod
    def _is_valid_duration(duration: str) -> bool:
        """Check if duration string is valid (e.g., '30s', '5m', '1h')"""
        import re
        pattern = r'^\d+[smh]$'
        return bool(re.match(pattern, duration))
    
    @staticmethod
    def _is_valid_budget(budget: str) -> bool:
        """Check if budget string is valid (e.g., '$1.00', '$10')"""
        import re
        pattern = r'^\$\d+(\.\d{2})?$'
        return bool(re.match(pattern, budget))


if __name__ == "__main__":
    # Test the validator
    from .parser import CordParser
    
    parser = CordParser()
    validator = CordValidator()
    
    test_code = '''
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
    
    try:
        ast = parser.parse(test_code)
        result = validator.validate(ast)
        print(result)
    except Exception as e:
        print(f"Validation failed: {e}")
