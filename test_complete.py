#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Complete test suite for the JSONPath-ng extensions
"""

from jsonpath_ng.ext import parse, infer_schema, merge_schemas, validate_type, promote_types, infer_type
from jsonpath_ng.ext import parallelize
from jsonpath_ng.ext import calculate_delta
from jsonpath_ng.ext import Int, Float, Bool

def test_type_system():
    """Test type system and automatic type inference"""
    print("Testing type system...")
    
    # Test data
    data = {
        "int_val": 10,
        "float_val": 20.5,
        "string_val": "30",
        "bool_val": True,
        "null_val": None,
        "array_val": [1, 2, 3],
        "object_val": {"a": 1, "b": "2"}
    }
    
    # Infer schema
    schema = infer_schema(data)
    print(f"✓ Schema inferred: {schema}")
    
    # Validate types
    assert validate_type(10, "integer", schema["properties"]["int_val"]) == True
    assert validate_type(20.5, "number", schema["properties"]["float_val"]) == True
    assert validate_type("30", "string", schema["properties"]["string_val"]) == True
    assert validate_type(True, "boolean", schema["properties"]["bool_val"]) == True
    assert validate_type(None, "null", schema["properties"]["null_val"]) == True
    print("✓ Type validation passed")
    
    # Test type promotion
    assert promote_types(10, 20.5) == (10.0, 20.5)
    assert promote_types(True, 10) == (1, 10)
    assert promote_types("a", "b") == ("a", "b")
    print("✓ Type promotion passed")
    
    # Test type inference
    assert infer_type(10) == "integer"
    assert infer_type(20.5) == "number"
    assert infer_type("30") == "string"
    assert infer_type(True) == "boolean"
    assert infer_type(None) == "null"
    print("✓ Type inference passed")
    
    return True

def test_type_safe_arithmetic():
    """Test type safe arithmetic operations"""
    print("\nTesting type safe arithmetic...")
    
    # Test data
    data = {
        "a": 10,
        "b": 20,
        "c": 30.5,
        "d": "40",
        "e": "50.5",
        "f": "hello",
        "g": True
    }
    
    # Test numeric addition
    expr = parse("$.a + $.b")
    result = expr.find(data)
    assert result[0].value == 30
    assert isinstance(result[0].value, int)
    print("✓ Numeric addition passed")
    
    # Test float addition
    expr = parse("$.a + $.c")
    result = expr.find(data)
    assert result[0].value == 40.5
    assert isinstance(result[0].value, float)
    print("✓ Float addition passed")
    
    # Test string concatenation
    expr = parse("$.f + ' world'")
    result = expr.find(data)
    assert result[0].value == "hello world"
    print("✓ String concatenation passed")
    
    return True

def test_type_conversion():
    """Test type conversion functions"""
    print("\nTesting type conversion...")
    
    # Test data
    data = {
        "int_str": "10",
        "float_str": "20.5",
        "bool_str_true": "true",
        "bool_str_false": "false",
        "int_val": 30,
        "float_val": 40.5,
        "bool_val": True
    }
    
    # Test int() conversion
    expr = parse("$.int_str.int() + $.int_val")
    result = expr.find(data)
    assert result[0].value == 40
    print("✓ int() conversion passed")
    
    # Test float() conversion
    expr = parse("$.float_str.float() + $.float_val")
    result = expr.find(data)
    assert result[0].value == 61.0
    print("✓ float() conversion passed")
    
    # Test bool() conversion
    expr = parse("$.bool_str_true.bool() + $.bool_val.int()")
    result = expr.find(data)
    assert result[0].value == 2
    print("✓ bool() conversion passed")
    
    return True

def test_comparison_operators():
    """Test comparison operators with type safety"""
    print("\nTesting comparison operators...")
    
    # Test data
    data = {
        "a": 10,
        "b": 20,
        "c": 30.5,
        "d": "10",
        "e": "20",
        "f": True,
        "g": False
    }
    
    # Test numeric comparison
    expr = parse("$.a < $.b")
    result = expr.find(data)
    assert result[0].value == True
    print("✓ Numeric comparison passed")
    
    # Test float comparison
    expr = parse("$.c > $.b")
    result = expr.find(data)
    assert result[0].value == True
    print("✓ Float comparison passed")
    
    # Test string comparison
    expr = parse("$.d < $.e")
    result = expr.find(data)
    assert result[0].value == True
    print("✓ String comparison passed")
    
    # Test boolean comparison
    expr = parse("$.f > $.g")
    result = expr.find(data)
    assert result[0].value == True
    print("✓ Boolean comparison passed")
    
    return True

def test_parallel_execution():
    """Test parallel execution engine"""
    print("\nTesting parallel execution...")
    
    # Create large test data
    large_data = [{
        "id": i,
        "value": i * 2,
        "name": f"item_{i}"
    } for i in range(1000)]
    
    # Test basic parallel execution
    expr = parse("$.value")
    parallel_expr = parallelize(expr, max_workers=4)
    result = parallel_expr.find(large_data)
    
    assert len(result) == 1000
    assert result[0].value == 0
    assert result[-1].value == 1998
    print("✓ Parallel execution passed")
    
    # Test parallel with more complex expression
    expr = parse("$.value + $.id")
    parallel_expr = parallelize(expr, max_workers=4)
    result = parallel_expr.find(large_data)
    
    assert len(result) == 1000
    assert result[0].value == 0
    assert result[1].value == 3  # (2 + 1)
    assert result[-1].value == 2997  # (1998 + 999)
    print("✓ Complex parallel execution passed")
    
    return True

def test_delta_calculation():
    """Test incremental updates and delta calculation"""
    print("\nTesting delta calculation...")
    
    # Test data
    old_data = {
        "name": "test",
        "value": 10,
        "items": [1, 2, 3],
        "nested": {
            "a": 1,
            "b": 2
        }
    }
    
    new_data = {
        "name": "test",
        "value": 20,
        "items": [1, 2, 3, 4],
        "nested": {
            "a": 1,
            "c": 3
        },
        "new_field": "added"
    }
    
    # Calculate delta
    delta = calculate_delta(old_data, new_data)
    
    assert len(delta.added) == 2  # items[3], new_field
    assert len(delta.removed) == 1  # nested.b
    assert len(delta.modified) == 1  # value
    print("✓ Delta calculation passed")
    
    # Test delta details
    added_paths = [path for path, _ in delta.added]
    assert "$.items[3]" in added_paths
    assert "$.new_field" in added_paths
    
    removed_paths = [path for path, _ in delta.removed]
    assert "$.nested.b" in removed_paths
    
    modified_paths = [path for path, _, _ in delta.modified]
    assert "$.value" in modified_paths
    print("✓ Delta details passed")
    
    return True

def test_strict_type_conversion():
    """Test strict type conversion rules"""
    print("\nTesting strict type conversion...")
    
    # Test data
    data = {
        "bool_val": True,
        "int_val": 10,
        "float_val": 20.5,
        "string_val": "hello",
        "invalid_bool_str": "yes"
    }
    
    # Test Int conversion on boolean (should fail with strict rules)
    # Note: In the current implementation, it returns empty list on failure
    expr = parse("$.bool_val.int()")
    result = expr.find(data)
    assert len(result) == 0
    print("✓ Int conversion on boolean passed (strict)")
    
    # Test Float conversion on boolean (should fail with strict rules)
    expr = parse("$.bool_val.float()")
    result = expr.find(data)
    assert len(result) == 0
    print("✓ Float conversion on boolean passed (strict)")
    
    # Test Bool conversion on invalid string (should fail with strict rules)
    expr = parse("$.invalid_bool_str.bool()")
    result = expr.find(data)
    assert len(result) == 0
    print("✓ Bool conversion on invalid string passed (strict)")
    
    return True

def main():
    """Run all tests"""
    print("Running complete JSONPath-ng extension tests...")
    print("=" * 60)
    
    test_functions = [
        test_type_system,
        test_type_safe_arithmetic,
        test_type_conversion,
        test_comparison_operators,
        test_parallel_execution,
        test_delta_calculation,
        test_strict_type_conversion
    ]
    
    passed = 0
    failed = 0
    
    for i, test_func in enumerate(test_functions):
        print(f"\nTest {i+1}/{len(test_functions)}: {test_func.__name__}")
        print("-" * 40)
        try:
            if test_func():
                passed += 1
                print(f"✅ PASSED")
        except Exception as e:
            failed += 1
            print(f"❌ FAILED: {e}")
            import traceback
            traceback.print_exc()  # Print full traceback
        
    print(f"\n" + "=" * 60)
    print(f"Test Summary: {passed} passed, {failed} failed out of {len(test_functions)} tests")
    
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        print("❌ Some tests failed!")
        exit(1)

if __name__ == "__main__":
    main()