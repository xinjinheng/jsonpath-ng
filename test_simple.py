#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing JSONPath-ng extension...")
    
    # Test basic import
    from jsonpath_ng.ext import parse
    print("✓ Import successful")
    
    # Test basic arithmetic
    data = {"a": 10, "b": 20}
    expr = parse("$.a + $.b")
    result = expr.find(data)
    print(f"✓ Basic arithmetic: $.a + $.b = {result[0].value}")
    
    # Test type conversion
    data = {"a": "10", "b": 20}
    expr = parse("$.a.int() + $.b")
    result = expr.find(data)
    print(f"✓ Type conversion: $.a.int() + $.b = {result[0].value}")
    
    # Test comparison operator
    data = {"a": 10, "b": 20}
    expr = parse("$.a < $.b")
    result = expr.find(data)
    print(f"✓ Comparison: $.a < $.b = {result[0].value}")
    
    print("All tests passed!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
