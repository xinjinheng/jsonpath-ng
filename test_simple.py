print("Testing simple script...")
import sys
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path}")

# Try a very basic import
try:
    import json
    print("✓ json module imported successfully")
except Exception as e:
    print(f"✗ Failed to import json: {e}")

# Now try to import our module
import os
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    # First, try importing from the jsonpath_ng directory directly
    from jsonpath_ng.jsonpath import Fields
    print("✓ Successfully imported Fields from jsonpath_ng.jsonpath")
except Exception as e:
    print(f"✗ Failed to import Fields: {e}")
    import traceback
    traceback.print_exc()
