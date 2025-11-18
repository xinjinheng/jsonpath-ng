#!/usr/bin/env python3

import pytest
from jsonpath_ng.ext import parse, JSONDelta, calculate_delta, parallelize


def test_type_safe_arithmetic():
    """Test type safe arithmetic operations"""
    data = {"a": 10, "b": 20, "c": "30", "d": "hello"}
    
    # Numeric operations should work
    expr = parse("$.a + $.b")
    result = expr.find(data)
    assert len(result) == 1
    assert result[0].value == 30
    
    # String concatenation should work
    expr = parse("'a' + 'b'")
    result = expr.find(data)
    assert len(result) == 1
    assert result[0].value == "ab"
    
    # Mixed types should raise error
    with pytest.raises(TypeError):
        expr = parse("$.a + $.c")
        result = expr.find(data)
    
    # Multiplication with string should raise error
    with pytest.raises(TypeError):
        expr = parse("$.a * $.d")
        result = expr.find(data)


def test_type_conversion():
    """Test type conversion functions"""
    data = {"num_str": "42", "float_str": "3.14", "true_str": "true", "false_str": "false"}
    
    # int() conversion
    expr = parse("$.num_str.int()")
    result = expr.find(data)
    assert len(result) == 1
    assert result[0].value == 42
    
    # float() conversion
    expr = parse("$.float_str.float()")
    result = expr.find(data)
    assert len(result) == 1
    assert result[0].value == 3.14
    
    # bool() conversion
    expr = parse("$.true_str.bool()")
    result = expr.find(data)
    assert len(result) == 1
    assert result[0].value == True
    
    # Using converted values in arithmetic
    data2 = {"a": "10", "b": "20"}
    expr = parse("$.a.int() + $.b.int()")
    result = expr.find(data2)
    assert len(result) == 1
    assert result[0].value == 30


def test_parallel_execution():
    """Test parallel execution of JSONPath"""
    # Create a large array for testing
    large_data = [{
        "id": i,
        "value": i * 2,
        "nested": {
            "field1": f"value_{i}",
            "field2": i * 3
        }
    } for i in range(1000)]
    
    # Normal execution
    expr = parse("$[*].value")
    result_normal = expr.find(large_data)
    assert len(result_normal) == 1000
    assert result_normal[0].value == 0
    assert result_normal[-1].value == 1998
    
    # Parallel execution
    parallel_expr = parallelize(expr, max_workers=4)
    result_parallel = parallel_expr.find(large_data)
    assert len(result_parallel) == 1000
    assert result_parallel[0].value == 0
    assert result_parallel[-1].value == 1998
    
    # Results should be the same
    assert [r.value for r in result_normal] == [r.value for r in result_parallel]


def test_delta_calculation():
    """Test delta calculation between two JSON objects"""
    old_data = {
        "a": 10,
        "b": "test",
        "c": [1, 2, 3],
        "d": {"x": 1, "y": 2}
    }
    
    new_data = {
        "a": 20,  # Modified
        "b": "test",  # Same
        "c": [1, 4, 3, 5],  # Modified and added
        "e": "new"  # Added
    }
    
    delta = calculate_delta(old_data, new_data)
    
    # Check delta counts
    assert len(delta.added) == 2  # e and c[3]
    assert len(delta.removed) == 1  # d
    assert len(delta.modified) == 2  # a and c[1]
    
    # Check specific changes
    added_paths = [path for path, _ in delta.added]
    assert "$.e" in added_paths
    assert "$.c[3]" in added_paths
    
    removed_paths = [path for path, _ in delta.removed]
    assert "$.d" in removed_paths
    
    modified_paths = [path for path, _, _ in delta.modified]
    assert "$.a" in modified_paths
    assert "$.c[1]" in modified_paths


def test_type_inferring():
    """Test type inference for JSONPath operations"""
    data = {
        "numeric": 123,
        "float_val": 3.14,
        "string_val": "hello",
        "bool_val": True,
        "array_val": [1, 2, 3],
        "object_val": {"a": 1}
    }
    
    from jsonpath_ng.ext.arithmetic import get_type_name
    
    # Test get_type_name
    assert get_type_name(123) == "integer"
    assert get_type_name(3.14) == "float"
    assert get_type_name("hello") == "string"
    assert get_type_name(True) == "boolean"
    assert get_type_name([1, 2]) == "array"
    assert get_type_name({"a": 1}) == "object"
    assert get_type_name(None) == "null"

if __name__ == "__main__":
    test_type_safe_arithmetic()
    print("✓ Type safe arithmetic tests passed")
    
    test_type_conversion()
    print("✓ Type conversion tests passed")
    
    test_parallel_execution()
    print("✓ Parallel execution tests passed")
    
    test_delta_calculation()
    print("✓ Delta calculation tests passed")
    
    test_type_inferring()
    print("✓ Type inferring tests passed")
    
    print("\nAll tests passed!")
