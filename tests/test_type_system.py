"""Tests for CORD Type System"""

import pytest
from cord.compiler.type_system import (
    Type, TypeRegistry, SchemaValidator, TypeChecker,
    PrimitiveType, create_type_from_python
)
from cord.compiler.ast_nodes import (
    SchemaDefinition, SchemaField, TypeRef,
    LiteralExpression
)


@pytest.fixture
def registry():
    return TypeRegistry()


def test_primitive_types(registry):
    """Test primitive type registration"""
    string_type = registry.get_type(TypeRef(name="string", is_primitive=True))
    assert string_type is not None
    assert string_type.name == "string"
    assert string_type.is_primitive()


def test_schema_registration(registry):
    """Test schema registration"""
    schema = SchemaDefinition(
        name="User",
        fields=[
            SchemaField(
                name="name",
                type_ref=TypeRef(name="string", is_primitive=True)
            ),
            SchemaField(
                name="age",
                type_ref=TypeRef(name="int", is_primitive=True)
            )
        ]
    )
    
    registry.register_schema(schema)
    
    user_type = registry.get_type(TypeRef(name="User", is_schema=True, schema_name="User"))
    assert user_type is not None
    assert user_type.is_schema()


def test_type_compatibility():
    """Test type compatibility checking"""
    string_type = Type(kind="primitive", name="string")
    int_type = Type(kind="primitive", name="int")
    any_type = Type(kind="primitive", name="any")
    
    assert string_type.is_compatible_with(string_type)
    assert not string_type.is_compatible_with(int_type)
    assert string_type.is_compatible_with(any_type)
    assert any_type.is_compatible_with(int_type)


def test_schema_validation(registry):
    """Test schema validation"""
    schema = SchemaDefinition(
        name="User",
        fields=[
            SchemaField(
                name="name",
                type_ref=TypeRef(name="string", is_primitive=True)
            ),
            SchemaField(
                name="age",
                type_ref=TypeRef(name="int", is_primitive=True)
            )
        ]
    )
    
    registry.register_schema(schema)
    validator = SchemaValidator(registry)
    
    # Valid data
    valid_data = {"name": "Alice", "age": 30}
    is_valid, error = validator.validate(
        valid_data,
        TypeRef(name="User", is_schema=True, schema_name="User")
    )
    assert is_valid == True
    assert error is None
    
    # Invalid data (wrong type)
    invalid_data = {"name": "Bob", "age": "thirty"}
    is_valid, error = validator.validate(
        invalid_data,
        TypeRef(name="User", is_schema=True, schema_name="User")
    )
    assert is_valid == False
    assert error is not None


def test_create_type_from_python():
    """Test creating types from Python values"""
    string_type = create_type_from_python("hello")
    assert string_type.name == "string"
    
    int_type = create_type_from_python(42)
    assert int_type.name == "int"
    
    list_type = create_type_from_python([1, 2, 3])
    assert list_type.name == "list"
    assert list_type.is_complex()


def test_type_inference():
    """Test type inference from expressions"""
    registry = TypeRegistry()
    checker = TypeChecker(registry)
    
    # Literal expression
    literal = LiteralExpression(value="hello", value_type="string")
    inferred_type = checker.infer_expression_type(literal)
    assert inferred_type.name == "string"
