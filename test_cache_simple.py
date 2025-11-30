import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from jsonpath_ng import parse
from jsonpath_ng.cache import get_cache, configure_cache

# Test basic cache functionality
print("Testing basic cache functionality...")

# Configure cache
configure_cache(max_size=100, persist=False)
cache = get_cache()

# Test 1: Standard parser cache hit
expression = "$.store.book[*].author"
print(f"Parsing expression: {expression}")

# First parse - should be a miss
parsed1 = parse(expression)
stats = cache.get_stats()
print(f"First parse - Stats: requests={stats['requests']}, hits={stats['hits']}, misses={stats['misses']}")

# Second parse - should be a hit
parsed2 = parse(expression)
stats = cache.get_stats()
print(f"Second parse - Stats: requests={stats['requests']}, hits={stats['hits']}, misses={stats['misses']}")

# Check if both parsed objects are the same instance
print(f"Are both parsed objects the same instance? {parsed1 is parsed2}")

# Test 2: Cache disabled
print(f"\nParsing with cache disabled: {expression}")
parsed3 = parse(expression, use_cache=False)
stats = cache.get_stats()
print(f"Cache disabled - Stats: requests={stats['requests']}, hits={stats['hits']}, misses={stats['misses']}")

print("\nCache test completed!")
