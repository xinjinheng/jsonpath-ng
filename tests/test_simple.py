#!/usr/bin/env python3

from jsonpath_ng.ext import parse

print("Testing type safe arithmetic...")

data = {"a": 10, "b": 20, "c": "30", "d": "hello"}

# Test 1: Numeric addition
print("Test 1: Numeric addition ($.a + $.b)")
expr = parse("$.a + $.b")
result = expr.find(data)
print(f"Result: {result[0].value}")
assert result[0].value == 30, f"Expected 30, got {result[0].value}"
print("✓ Passed")

# Test 2: String concatenation
print("\nTest 2: String concatenation ('a' + 'b')")
expr = parse("'a' + 'b'")
result = expr.find(data)
print(f"Result: {result[0].value}")
assert result[0].value == "ab", f"Expected 'ab', got {result[0].value}"
print("✓ Passed")

# Test 3: Type conversion
print("\nTest 3: Type conversion ($.c.int())")
expr = parse("$.c.int()")
result = expr.find(data)
print(f"Result: {result[0].value}")
assert result[0].value == 30, f"Expected 30, got {result[0].value}"
print("✓ Passed")

# Test 4: Converted arithmetic
print("\nTest 4: Converted arithmetic ($.c.int() * 2)")
expr = parse("$.c.int() * 2")
result = expr.find(data)
print(f"Result: {result[0].value}")
assert result[0].value == 60, f"Expected 60, got {result[0].value}"
print("✓ Passed")

print("\nAll tests passed!")
