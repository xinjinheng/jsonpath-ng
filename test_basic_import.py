import sys
import os

print("Python Path:", sys.path)

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("Testing basic import...")
try:
    import jsonpath_ng
    print("✓ Successfully imported jsonpath_ng")
    print("  Version:", jsonpath_ng.__version__)
except Exception as e:
    print(f"✗ Failed to import jsonpath_ng: {e}")
    import traceback
    traceback.print_exc()

print("Testing cache import...")
try:
    from jsonpath_ng.cache import get_cache, configure_cache
    print("✓ Successfully imported cache module")
except Exception as e:
    print(f"✗ Failed to import cache module: {e}")
    import traceback
    traceback.print_exc()
