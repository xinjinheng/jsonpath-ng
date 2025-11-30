print("Testing Python environment...")
print(f"Python version: {__import__('sys').version}")
print(f"Python executable: {__import__('sys').executable}")
print(f"Current working directory: {__import__('os').getcwd()}")
print("\nTesting basic imports...")
try:
    import json
    print("Successfully imported json")
except ImportError as e:
    print(f"Failed to import json: {e}")

try:
    import logging
    print("Successfully imported logging")
except ImportError as e:
    print(f"Failed to import logging: {e}")

try:
    import os
    print("Successfully imported os")
except ImportError as e:
    print(f"Failed to import os: {e}")

try:
    import sys
    print("Successfully imported sys")
except ImportError as e:
    print(f"Failed to import sys: {e}")

try:
    import threading
    print("Successfully imported threading")
except ImportError as e:
    print(f"Failed to import threading: {e}")

try:
    import datetime
    print("Successfully imported datetime")
except ImportError as e:
    print(f"Failed to import datetime: {e}")

try:
    import collections
    print("Successfully imported collections")
except ImportError as e:
    print(f"Failed to import collections: {e}")
