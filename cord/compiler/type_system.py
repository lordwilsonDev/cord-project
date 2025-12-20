"""CORD Type System and Schema Validation

Provides type checking, schema validation, and type inference for CORD programs.
"""

from typing import Dict, List, Optional, Set, Any, Union
from dataclasses import dataclass
from enum import Enum
import json

from .ast_nodes import (
    TypeRef, SchemaDefinition, SchemaField, Expression,
    LiteralExpression, VariableExpression, AgentCallExpression,
    ListExpression, MapExpression
)


class PrimitiveType(Enum):
    """Built-in primitive types"""
    STRING = "string"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    FILE = "file"
    IMAGE = "image"
    EMBEDDING = "embedding"
    ANY = "any"  # For dynamic typing


class ComplexTypeKind(Enum):
    """Kinds of complex types"""
    LIST = "list"
    MAP = "map"
    OPTIONAL = "optional"
    UNION = "union"


@dataclass
class Type:
    """Represents a type in the CORD type system"""
    kind: str  # "primitive", "complex", "schema"
    name: str
    inner_types: List['Type'] = None
    schema_def: Optional[SchemaDefinition] = None
    
    def __post_init__(self):
        if self.inner_types is None:
            self.inner_types = []
    
    def is_primitive(self) -> bool:
        """Check if this is a primitive type"""
        return self.kind == "primitive"
    
    def is_complex(self) -> bool:
        """Check if this is a complex type"""
        return self.kind == "complex"
    
    def is_schema(self) -> bool:
        """Check if this is a schema type"""
        return self.kind == "schema"
    
    def is_compatible_with(self, other: 'Type') -> bool:
        """Check if this type is compatible with another type"""
        # Any type is compatible with any
        if self.name == "any" or other.name == "any":
            return True
        
        # Same primitive types are compatible
        if self.is_primitive() and other.is_primitive():
            return self.name == other.name
        
        # Schema types must match exactly
        if self.is_schema() and other.is_schema():
            return self.name == other.name
        
        # Complex types must have same structure
        if self.is_complex() and other.is_complex():
            if self.name != other.name:
                return False
            
            # Check inner types
            if len(self.inner_types) != len(other.inner_types):
                return False
            
            for t1, t2 in zip(self.inner_types, other.inner_types):
                if not t1.is_compatible_with(t2):
                    return False
            
            return True
        
        return False
    
    def __str__(self) -> str:
        """String representation of the type"""
        if self.is_primitive():
            return self.name
        elif self.is_schema():
            return f"schema.{self.name}"
        elif self.is_complex():
            if self.name == "list":
                return f"list<{self.inner_types[0]}>"
            elif self.name == "map":
                return f"map<{self.inner_types[0]}, {self.inner_types[1]}>"
            elif self.name == "optional":
                return f"optional<{self.inner_types[0]}>"
        return "unknown"


class TypeRegistry:
    """Registry for all types in a CORD program"""
    
    def __init__(self):
        self.schemas: Dict[str, SchemaDefinition] = {}
        self.types: Dict[str, Type] = {}
        
        # Register primitive types
        for prim in PrimitiveType:
            self.types[prim.value] = Type(kind="primitive", name=prim.value)
    
    def register_schema(self, schema: SchemaDefinition):
        """Register a schema definition"""
        self.schemas[schema.name] = schema
        schema_type = Type(
            kind="schema",
            name=schema.name,
            schema_def=schema
        )
        self.types[f"schema.{schema.name}"] = schema_type
    
    def get_type(self, type_ref: TypeRef) -> Optional[Type]:
        """Get a Type from a TypeRef"""
        if type_ref.is_primitive:
            return self.types.get(type_ref.name)
        
        if type_ref.is_schema:
            return self.types.get(f"schema.{type_ref.schema_name}")
        
        if type_ref.is_complex:
            # Build complex type
            inner_types = [self.get_type(t) for t in type_ref.inner_types]
            return Type(
                kind="complex",
                name=type_ref.name,
                inner_types=inner_types
            )
        
        return None
    
    def get_schema(self, name: str) -> Optional[SchemaDefinition]:
        """Get a schema by name"""
        return self.schemas.get(name)


class SchemaValidator:
    """Validates data against CORD schemas"""
    
    def __init__(self, type_registry: TypeRegistry):
        self.registry = type_registry
    
    def validate(self, data: Any, type_ref: TypeRef) -> tuple[bool, Optional[str]]:
        """Validate data against a type
        
        Args:
            data: The data to validate
            type_ref: The type to validate against
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        type_obj = self.registry.get_type(type_ref)
        if not type_obj:
            return False, f"Unknown type: {type_ref.name}"
        
        return self._validate_type(data, type_obj)
    
    def _validate_type(self, data: Any, type_obj: Type) -> tuple[bool, Optional[str]]:
        """Validate data against a Type object"""
        if type_obj.name == "any":
            return True, None
        
        if type_obj.is_primitive():
            return self._validate_primitive(data, type_obj)
        
        if type_obj.is_schema():
            return self._validate_schema(data, type_obj)
        
        if type_obj.is_complex():
            return self._validate_complex(data, type_obj)
        
        return False, f"Unknown type kind: {type_obj.kind}"
    
    def _validate_primitive(self, data: Any, type_obj: Type) -> tuple[bool, Optional[str]]:
        """Validate primitive type"""
        type_name = type_obj.name
        
        if type_name == "string":
            if not isinstance(data, str):
                return False, f"Expected string, got {type(data).__name__}"
        
        elif type_name == "int":
            if not isinstance(data, int) or isinstance(data, bool):
                return False, f"Expected int, got {type(data).__name__}"
        
        elif type_name == "float":
            if not isinstance(data, (int, float)) or isinstance(data, bool):
                return False, f"Expected float, got {type(data).__name__}"
        
        elif type_name == "bool":
            if not isinstance(data, bool):
                return False, f"Expected bool, got {type(data).__name__}"
        
        elif type_name in ["file", "image", "embedding"]:
            # These would require more sophisticated validation
            # For now, just check if it's a string (path/reference)
            if not isinstance(data, str):
                return False, f"Expected {type_name} reference, got {type(data).__name__}"
        
        return True, None
    
    def _validate_schema(self, data: Any, type_obj: Type) -> tuple[bool, Optional[str]]:
        """Validate schema type"""
        if not isinstance(data, dict):
            return False, f"Expected object for schema {type_obj.name}, got {type(data).__name__}"
        
        schema = type_obj.schema_def
        if not schema:
            return False, f"Schema definition not found: {type_obj.name}"
        
        # Check all required fields
        for field in schema.fields:
            if field.name not in data:
                # Check if field has default value
                if field.default_value is None:
                    return False, f"Missing required field: {field.name}"
            else:
                # Validate field type
                field_type = self.registry.get_type(field.type_ref)
                if field_type:
                    is_valid, error = self._validate_type(data[field.name], field_type)
                    if not is_valid:
                        return False, f"Field '{field.name}': {error}"
        
        # Check for extra fields
        schema_field_names = {f.name for f in schema.fields}
        for key in data.keys():
            if key not in schema_field_names:
                return False, f"Unknown field: {key}"
        
        return True, None
    
    def _validate_complex(self, data: Any, type_obj: Type) -> tuple[bool, Optional[str]]:
        """Validate complex type"""
        if type_obj.name == "list":
            if not isinstance(data, list):
                return False, f"Expected list, got {type(data).__name__}"
            
            if type_obj.inner_types:
                element_type = type_obj.inner_types[0]
                for i, item in enumerate(data):
                    is_valid, error = self._validate_type(item, element_type)
                    if not is_valid:
                        return False, f"List element {i}: {error}"
        
        elif type_obj.name == "map":
            if not isinstance(data, dict):
                return False, f"Expected map, got {type(data).__name__}"
            
            if len(type_obj.inner_types) >= 2:
                key_type = type_obj.inner_types[0]
                value_type = type_obj.inner_types[1]
                
                for key, value in data.items():
                    # Validate key
                    is_valid, error = self._validate_type(key, key_type)
                    if not is_valid:
                        return False, f"Map key '{key}': {error}"
                    
                    # Validate value
                    is_valid, error = self._validate_type(value, value_type)
                    if not is_valid:
                        return False, f"Map value for key '{key}': {error}"
        
        elif type_obj.name == "optional":
            if data is None:
                return True, None
            
            if type_obj.inner_types:
                inner_type = type_obj.inner_types[0]
                return self._validate_type(data, inner_type)
        
        return True, None


class TypeChecker:
    """Performs type checking on CORD expressions and statements"""
    
    def __init__(self, type_registry: TypeRegistry):
        self.registry = type_registry
        self.variable_types: Dict[str, Type] = {}  # Track variable types
    
    def infer_expression_type(self, expr: Expression) -> Optional[Type]:
        """Infer the type of an expression"""
        if isinstance(expr, LiteralExpression):
            return self._infer_literal_type(expr)
        
        elif isinstance(expr, VariableExpression):
            return self.variable_types.get(expr.name)
        
        elif isinstance(expr, ListExpression):
            return self._infer_list_type(expr)
        
        elif isinstance(expr, MapExpression):
            return self._infer_map_type(expr)
        
        elif isinstance(expr, AgentCallExpression):
            # Would need agent definition to infer output type
            return Type(kind="primitive", name="any")
        
        return None
    
    def _infer_literal_type(self, expr: LiteralExpression) -> Type:
        """Infer type from literal expression"""
        type_name = expr.value_type
        return Type(kind="primitive", name=type_name)
    
    def _infer_list_type(self, expr: ListExpression) -> Type:
        """Infer type from list expression"""
        if not expr.elements:
            # Empty list, use any
            element_type = Type(kind="primitive", name="any")
        else:
            # Infer from first element
            element_type = self.infer_expression_type(expr.elements[0])
            if not element_type:
                element_type = Type(kind="primitive", name="any")
        
        return Type(
            kind="complex",
            name="list",
            inner_types=[element_type]
        )
    
    def _infer_map_type(self, expr: MapExpression) -> Type:
        """Infer type from map expression"""
        # Default to string keys and any values
        key_type = Type(kind="primitive", name="string")
        value_type = Type(kind="primitive", name="any")
        
        if expr.entries:
            # Infer from first entry
            first_value = next(iter(expr.entries.values()))
            inferred_value_type = self.infer_expression_type(first_value)
            if inferred_value_type:
                value_type = inferred_value_type
        
        return Type(
            kind="complex",
            name="map",
            inner_types=[key_type, value_type]
        )
    
    def check_assignment(self, target_type: Type, value_type: Type) -> tuple[bool, Optional[str]]:
        """Check if an assignment is type-safe"""
        if target_type.is_compatible_with(value_type):
            return True, None
        
        return False, f"Type mismatch: cannot assign {value_type} to {target_type}"


def create_type_from_python(value: Any) -> Type:
    """Create a Type from a Python value"""
    if isinstance(value, str):
        return Type(kind="primitive", name="string")
    elif isinstance(value, bool):
        return Type(kind="primitive", name="bool")
    elif isinstance(value, int):
        return Type(kind="primitive", name="int")
    elif isinstance(value, float):
        return Type(kind="primitive", name="float")
    elif isinstance(value, list):
        if value:
            element_type = create_type_from_python(value[0])
        else:
            element_type = Type(kind="primitive", name="any")
        return Type(kind="complex", name="list", inner_types=[element_type])
    elif isinstance(value, dict):
        key_type = Type(kind="primitive", name="string")
        value_type = Type(kind="primitive", name="any")
        if value:
            first_value = next(iter(value.values()))
            value_type = create_type_from_python(first_value)
        return Type(kind="complex", name="map", inner_types=[key_type, value_type])
    else:
        return Type(kind="primitive", name="any")


if __name__ == "__main__":
    # Test the type system
    registry = TypeRegistry()
    
    # Create a test schema
    from .ast_nodes import SchemaDefinition, SchemaField, TypeRef
    
    user_schema = SchemaDefinition(
        name="User",
        fields=[
            SchemaField(
                name="name",
                type_ref=TypeRef(name="string", is_primitive=True)
            ),
            SchemaField(
                name="age",
                type_ref=TypeRef(name="int", is_primitive=True)
            ),
            SchemaField(
                name="email",
                type_ref=TypeRef(name="string", is_primitive=True)
            )
        ]
    )
    
    registry.register_schema(user_schema)
    
    # Test validation
    validator = SchemaValidator(registry)
    
    valid_user = {
        "name": "Alice",
        "age": 30,
        "email": "alice@example.com"
    }
    
    invalid_user = {
        "name": "Bob",
        "age": "thirty",  # Wrong type
        "email": "bob@example.com"
    }
    
    user_type_ref = TypeRef(name="User", is_schema=True, schema_name="User")
    
    is_valid, error = validator.validate(valid_user, user_type_ref)
    print(f"Valid user: {is_valid}, Error: {error}")
    
    is_valid, error = validator.validate(invalid_user, user_type_ref)
    print(f"Invalid user: {is_valid}, Error: {error}")
