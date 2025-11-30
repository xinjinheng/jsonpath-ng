import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")
try:
    from jsonpath_ng import parse
    print("✓ Successfully imported parse from jsonpath_ng")
except ImportError as e:
    print(f"✗ Failed to import parse: {e}")

try:
    from jsonpath_ng.cache import get_cache, configure_cache
    print("✓ Successfully imported cache module")
except ImportError as e:
    print(f"✗ Failed to import cache module: {e}")

print("Import test completed!")
