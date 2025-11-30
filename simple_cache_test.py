import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("Current working directory:", os.getcwd())
print("Project root added to path:", os.path.dirname(os.path.abspath(__file__)))

print("\nAttempting to import cache module...")

try:
    from jsonpath_ng import cache
    print("✓ Successfully imported cache module")
    print("Cache module path:", cache.__file__)
    
    print("\nAvailable classes in cache module:")
    for name in dir(cache):
        if not name.startswith('_'):
            print(f"  - {name}")
except Exception as e:
    print(f"❌ Failed to import cache module: {e}")
    import traceback
    traceback.print_exc()
