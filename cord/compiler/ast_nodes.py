"""Abstract Syntax Tree Node Definitions

Defines the data structures representing parsed CORD code.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union
from enum import Enum


class NodeType(Enum):
    """Types of AST nodes"""
    PROGRAM = "program"
    AGENT = "agent"
    SWARM = "swarm"
    PROTOCOL = "protocol"
    SCHEMA = "schema"
    IMPORT = "import"
    FLOW = "flow"
    MEMORY = "memory"
    POLICY = "policy"


@dataclass
class ASTNode:
    """Base class for all AST nodes"""
    node_type: NodeType
    line: int = 0
    column: int = 0


@dataclass
class Program(ASTNode):
    """Root node of the AST"""
    definitions: List[ASTNode] = field(default_factory=list)
    
    def __post_init__(self):
        self.node_type = NodeType.PROGRAM


@dataclass
class ImportStatement(ASTNode):
    """Import statement"""
    path: str = ""
    alias: Optional[str] = None
    
    def __post_init__(self):
        self.node_type = NodeType.IMPORT


@dataclass
class TypeRef:
    """Type reference"""
    name: str
    is_primitive: bool = True
    is_complex: bool = False
    inner_types: List['TypeRef'] = field(default_factory=list)
    is_schema: bool = False
    schema_name: Optional[str] = None


@dataclass
class InterfaceBlock:
    """Agent interface definition"""
    input_type: Optional[TypeRef] = None
    output_type: Optional[TypeRef] = None


@dataclass
class ConstraintsBlock:
    """Agent constraints"""
    timeout: Optional[str] = None
    budget: Optional[str] = None
    retries: Optional[int] = None
    max_tokens: Optional[int] = None


@dataclass
class AgentDefinition(ASTNode):
    """Agent definition"""
    name: str = ""
    model: Optional[str] = None
    role: Optional[str] = None
    agent_type: Optional[str] = None
    interface: Optional[InterfaceBlock] = None
    constraints: Optional[ConstraintsBlock] = None
    tools: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        self.node_type = NodeType.AGENT


@dataclass
class MemoryVariable:
    """Memory variable definition"""
    name: str
    type_ref: TypeRef


@dataclass
class MemoryBlock:
    """Swarm memory block"""
    variables: List[MemoryVariable] = field(default_factory=list)


@dataclass
class Expression:
    """Base expression class"""
    pass


@dataclass
class LiteralExpression(Expression):
    """Literal value"""
    value: Any
    value_type: str  # "string", "int", "float", "bool"


@dataclass
class VariableExpression(Expression):
    """Variable reference"""
    name: str


@dataclass
class MemoryAccessExpression(Expression):
    """Memory access (memory.variable)"""
    variable_name: str


@dataclass
class AgentCallExpression(Expression):
    """Agent method call"""
    agent_name: str
    method_name: str
    arguments: Dict[str, Expression] = field(default_factory=dict)


@dataclass
class ListExpression(Expression):
    """List literal"""
    elements: List[Expression] = field(default_factory=list)


@dataclass
class MapExpression(Expression):
    """Map literal"""
    entries: Dict[str, Expression] = field(default_factory=dict)


@dataclass
class FlowStatement:
    """Base flow statement"""
    pass


@dataclass
class AssignmentStatement(FlowStatement):
    """Variable assignment"""
    variable_name: str
    expression: Expression


@dataclass
class ConditionalStatement(FlowStatement):
    """If-else statement"""
    condition: Expression
    true_branch: List[FlowStatement] = field(default_factory=list)
    false_branch: List[FlowStatement] = field(default_factory=list)


@dataclass
class MatchCase:
    """Single match case"""
    pattern: str
    statement: FlowStatement


@dataclass
class MatchStatement(FlowStatement):
    """Pattern matching statement"""
    expression: Expression
    cases: List[MatchCase] = field(default_factory=list)


@dataclass
class ParallelBlock(FlowStatement):
    """Parallel execution block"""
    statements: List[FlowStatement] = field(default_factory=list)


@dataclass
class ForLoop(FlowStatement):
    """For loop"""
    variable_name: str
    iterable: Expression
    body: List[FlowStatement] = field(default_factory=list)


@dataclass
class WhileLoop(FlowStatement):
    """While loop"""
    condition: Expression
    body: List[FlowStatement] = field(default_factory=list)


@dataclass
class ReturnStatement(FlowStatement):
    """Return statement"""
    expression: Expression


@dataclass
class FlowBlock:
    """Swarm flow block"""
    statements: List[FlowStatement] = field(default_factory=list)


@dataclass
class PolicyBlock:
    """Swarm policy block"""
    on_error: Optional[str] = None
    concurrency: Optional[int] = None
    max_iterations: Optional[int] = None
    circuit_breaker: Optional[str] = None
    rate_limit: Optional[str] = None


@dataclass
class SwarmDefinition(ASTNode):
    """Swarm definition"""
    name: str = ""
    memory: Optional[MemoryBlock] = None
    flow: Optional[FlowBlock] = None
    policy: Optional[PolicyBlock] = None
    
    def __post_init__(self):
        self.node_type = NodeType.SWARM


@dataclass
class RulesBlock:
    """Protocol rules block"""
    rules: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProtocolDefinition(ASTNode):
    """Protocol definition"""
    name: str = ""
    protocol_type: Optional[str] = None
    rounds: Optional[int] = None
    consensus: Optional[str] = None
    rules: Optional[RulesBlock] = None
    
    def __post_init__(self):
        self.node_type = NodeType.PROTOCOL


@dataclass
class SchemaField:
    """Schema field definition"""
    name: str
    type_ref: TypeRef
    default_value: Optional[Expression] = None


@dataclass
class SchemaDefinition(ASTNode):
    """Schema definition"""
    name: str = ""
    fields: List[SchemaField] = field(default_factory=list)
    
    def __post_init__(self):
        self.node_type = NodeType.SCHEMA
