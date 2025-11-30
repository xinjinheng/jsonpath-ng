import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from jsonpath_ng.cache import get_cache, configure_cache
from jsonpath_ng import parse

def test_cache_basic_operations():
    """Test basic cache operations."""
    print("Testing basic cache operations...")
    
    # Get the cache instance
    cache = get_cache()
    
    # Test put and get
    cache.put("test1", "value1")
    value = cache.get("test1")
    assert value == "value1", f"Expected 'value1', got {value}"
    print("✓ put and get operations work")
    
    # Test delete
    cache.delete("test1")
    value = cache.get("test1")
    assert value is None, f"Expected None, got {value}"
    print("✓ delete operation works")
    
    # Test clear
    cache.put("test1", "value1")
    cache.put("test2", "value2")
    cache.clear()
    value1 = cache.get("test1")
    value2 = cache.get("test2")
    assert value1 is None and value2 is None, f"Expected both to be None, got {value1} and {value2}"
    print("✓ clear operation works")
    
    print("All basic cache operations passed!")

def test_cache_with_config():
    """Test cache with different configurations."""
    print("\nTesting cache with different configurations...")
    
    # Get the cache instance
    cache = get_cache()
    
    # Test put and get with different configs
    cache.put("test", "value1", {"config": "config1"})
    cache.put("test", "value2", {"config": "config2"})
    
    value1 = cache.get("test", {"config": "config1"})
    value2 = cache.get("test", {"config": "config2"})
    
    assert value1 == "value1", f"Expected 'value1', got {value1}"
    assert value2 == "value2", f"Expected 'value2', got {value2}"
    print("✓ cache with different configurations works")
    
    print("All config-related cache operations passed!")

def test_jsonpath_cache_integration():
    """Test cache integration with JSONPath parser."""
    print("\nTesting cache integration with JSONPath parser...")
    
    # Reset the cache
    configure_cache(max_size=1000)
    
    # Parse a JSONPath expression
    expr = parse("$.store.book[0].title")
    
    # Get cache stats
    cache = get_cache()
    stats = cache.get_stats()
    
    assert stats["requests"] == 1, f"Expected 1 request, got {stats['requests']}"
    assert stats["misses"] == 1, f"Expected 1 miss, got {stats['misses']}"
    assert stats["hits"] == 0, f"Expected 0 hits, got {stats['hits']}"
    print("✓ first parse results in cache miss")
    
    # Parse the same expression again
    expr2 = parse("$.store.book[0].title")
    
    # Get updated cache stats
    stats = cache.get_stats()
    
    assert stats["requests"] == 2, f"Expected 2 requests, got {stats['requests']}"
    assert stats["misses"] == 1, f"Expected 1 miss, got {stats['misses']}"
    assert stats["hits"] == 1, f"Expected 1 hit, got {stats['hits']}"
    print("✓ second parse results in cache hit")
    
    print("All JSONPath cache integration tests passed!")

if __name__ == "__main__":
    try:
        test_cache_basic_operations()
        test_cache_with_config()
        test_jsonpath_cache_integration()
        print("\n🎉 All cache tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
