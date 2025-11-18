#!/usr/bin/env python
# -*- coding: utf-8 -*-

print("Python environment test")
print("Hello, world!")

# Try to import jsonpath_ng
print("\nTesting JSONPath-ng import...")
try:
    from jsonpath_ng.ext import parse
    print("✓ Successfully imported parse")
except Exception as e:
    print(f"✗ Failed to import parse: {e}")
    import traceback
    traceback.print_exc()
