import json
from jsonpath_ng.ext import parse
from jsonpath_ng.ext import arithmetic as _arithmetic
from jsonpath_ng.ext import parallel as _parallel
from jsonpath_ng.ext import delta as _delta

# Test 1: Type safety arithmetic
print("Test 1: Type safety arithmetic")
data = {
    "a": 10,
    "b": 20,
    "c": "30",
    "d": 40.5,
    "e": "50.5"
}

# Test numeric addition
print("Testing numeric addition: $.a + $.b")
expr = parse("$.a + $.b")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test float addition
print("\nTesting float addition: $.a + $.d")
expr = parse("$.a + $.d")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test string concatenation
print("\nTesting string concatenation: $.c + $.c")
expr = parse("$.c + $.c")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test type conversion
print("\nTesting type conversion: $.a + $.c.int()")
expr = parse("$.a + $.c.int()")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test comparison
print("\nTest 2: Comparison operators")

# Test numeric comparison
print("Testing numeric comparison: $.a < $.b")
expr = parse("$.a < $.b")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test string comparison
print("\nTesting string comparison: $.c == '30'")
expr = parse("$.c == '30'")
result = expr.find(data)
print(f"Result: {result[0].value}")
print(f"Type: {type(result[0].value).__name__}")

# Test parallel execution
print("\nTest 3: Parallel execution")
large_data = [{
    "id": i,
    "value": i * 2
} for i in range(100)]

# Create JSONPath expression
print("Testing parallel execution on large array")
expr = parse("$.value")
parallel_expr = _parallel.parallelize(expr, max_workers=4)
result = parallel_expr.find(large_data)
print(f"Total results: {len(result)}")
print(f"First 5 results: {[r.value for r in result[:5]]}")
print(f"Last 5 results: {[r.value for r in result[-5:]]}")

# Test delta calculation
print("\nTest 4: Delta calculation")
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
    }
}

delta = _delta.calculate_delta(old_data, new_data)
print(f"Delta: {delta}")
print(f"Added: {delta.added}")
print(f"Removed: {delta.removed}")
print(f"Modified: {delta.modified}")

# Test type inference
print("\nTest 5: Type inference")
expr = parse("$.a + $.b")
type_info = expr.infer_type(data)
print(f"Type inference for $.a + $.b: {type_info.name}, numeric: {type_info.is_numeric}, string: {type_info.is_string}, boolean: {type_info.is_boolean}")

expr = parse("$.c + $.c")
type_info = expr.infer_type(data)
print(f"Type inference for $.c + $.c: {type_info.name}, numeric: {type_info.is_numeric}, string: {type_info.is_string}, boolean: {type_info.is_boolean}")

expr = parse("$.a < $.b")
type_info = expr.infer_type(data)
print(f"Type inference for $.a < $.b: {type_info.name}, numeric: {type_info.is_numeric}, string: {type_info.is_string}, boolean: {type_info.is_boolean}")