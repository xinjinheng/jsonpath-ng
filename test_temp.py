from jsonpath_ng.ext import parse

# Test basic arithmetic
data = {"a": 10, "b": 20}
expr = parse("$.a + $.b")
result = expr.find(data)
print(f"10 + 20 = {result[0].value}")

# Test type conversion
data2 = {"a": "10", "b": 20}
expr2 = parse("$.a.int() + $.b")
result2 = expr2.find(data2)
print(f"'10'.int() + 20 = {result2[0].value}")
