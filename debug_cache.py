import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing cache functionality...")

try:
    from jsonpath_ng.cache import get_cache, configure_cache, LRUCacheStrategy
    print("✓ Successfully imported cache module")
    
    # Configure cache
    configure_cache(strategy=LRUCacheStrategy(max_size=100), persist=False)
    cache = get_cache()
    print("✓ Cache configured successfully")
    
    # Test basic cache operations
    key = "test_key"
    value = "test_value"
    
    # Put value in cache
    cache.put(key, value)
    print("✓ Value put in cache")
    
    # Get value from cache
    retrieved = cache.get(key)
    print(f"✓ Value retrieved from cache: {retrieved}")
    
    # Check if values match
    assert retrieved == value, f"Expected {value}, got {retrieved}"
    print("✓ Cache get/put works correctly")
    
    # Check cache size
    size = cache.strategy.get_size()
    print(f"✓ Cache size: {size}")
    
    # Delete value from cache
    cache.delete(key)
    print("✓ Value deleted from cache")
    
    # Check cache size after deletion
    size = cache.strategy.get_size()
    print(f"✓ Cache size after deletion: {size}")
    
    # Clear cache
    cache.clear()
    print("✓ Cache cleared")
    
    print("All cache tests passed!")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
