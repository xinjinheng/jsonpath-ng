import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing cache module import...")

try:
    from jsonpath_ng.cache import CacheEntry, LRUCacheStrategy, CacheManager
    print("✓ Successfully imported cache classes")
except Exception as e:
    print(f"❌ Failed to import cache classes: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nTesting CacheEntry class...")

try:
    entry = CacheEntry("key1", "value1")
    print(f"✓ Created CacheEntry: key={entry.key}, value={entry.value}")
    
    # Test to_dict and from_dict
    entry_dict = entry.to_dict()
    print(f"✓ Converted to dict: {entry_dict}")
    
    new_entry = CacheEntry.from_dict(entry_dict)
    print(f"✓ Created from dict: key={new_entry.key}, value={new_entry.value}")
    
    assert new_entry.key == entry.key, "Keys should match"
    assert new_entry.value == entry.value, "Values should match"
    print("✓ CacheEntry roundtrip conversion successful")
except Exception as e:
    print(f"❌ CacheEntry test failed: {e}")
    import traceback
    traceback.print_exc()

print("\nTesting LRUCacheStrategy class...")

try:
    lru = LRUCacheStrategy(max_size=3)
    
    # Test put and get
    lru.put("key1", "value1")
    lru.put("key2", "value2")
    lru.put("key3", "value3")
    
    value1 = lru.get("key1")
    value2 = lru.get("key2")
    value3 = lru.get("key3")
    
    assert value1.value == "value1", f"Expected 'value1', got {value1.value}"
    assert value2.value == "value2", f"Expected 'value2', got {value2.value}"
    assert value3.value == "value3", f"Expected 'value3', got {value3.value}"
    
    print("✓ LRU put and get operations work")
    
    # Test LRU eviction
    lru.put("key4", "value4")
    value = lru.get("key1")
    assert value is None, f"Expected None (key1 evicted), got {value}"
    print("✓ LRU eviction works")
    
    # Test delete
    lru.delete("key2")
    value = lru.get("key2")
    assert value is None, f"Expected None (key2 deleted), got {value}"
    print("✓ LRU delete works")
    
    # Test clear
    lru.clear()
    value1 = lru.get("key3")
    value2 = lru.get("key4")
    assert value1 is None and value2 is None, f"Expected both to be None, got {value1} and {value2}"
    print("✓ LRU clear works")
    
    print("✓ All LRUCacheStrategy tests passed!")
except Exception as e:
    print(f"❌ LRUCacheStrategy test failed: {e}")
    import traceback
    traceback.print_exc()

print("\nTesting CacheManager class...")

try:
    manager = CacheManager(max_size=2, persist=False)
    
    # Test put and get
    manager.put("expr1", "value1", {"config": "config1"})
    manager.put("expr2", "value2", {"config": "config2"})
    
    value1 = manager.get("expr1", {"config": "config1"})
    value2 = manager.get("expr2", {"config": "config2"})
    
    assert value1 == "value1", f"Expected 'value1', got {value1}"
    assert value2 == "value2", f"Expected 'value2', got {value2}"
    print("✓ CacheManager put and get operations work")
    
    # Test config handling
    manager.put("expr1", "value3", {"config": "config3"})
    value3 = manager.get("expr1", {"config": "config3"})
    assert value3 == "value3", f"Expected 'value3', got {value3}"
    print("✓ CacheManager config handling works")
    
    # Test stats
    stats = manager.get_stats()
    assert stats["requests"] == 3, f"Expected 3 requests, got {stats['requests']}"
    assert stats["hits"] == 0, f"Expected 0 hits, got {stats['hits']}"
    assert stats["misses"] == 3, f"Expected 3 misses, got {stats['misses']}"
    print("✓ CacheManager stats work")
    
    print("✓ All CacheManager tests passed!")
except Exception as e:
    print(f"❌ CacheManager test failed: {e}")
    import traceback
    traceback.print_exc()

print("\nTesting global cache functions...")

try:
    from jsonpath_ng.cache import get_cache, configure_cache
    
    # Test get_cache
    cache = get_cache()
    assert isinstance(cache, CacheManager), "get_cache should return a CacheManager instance"
    print("✓ get_cache works")
    
    # Test configure_cache
    configure_cache(max_size=500, persist=False)
    cache2 = get_cache()
    assert cache2.strategy.max_size == 500, f"Expected max_size 500, got {cache2.strategy.max_size}"
    print("✓ configure_cache works")
    
    print("✓ All global cache function tests passed!")
except Exception as e:
    print(f"❌ Global cache function test failed: {e}")
    import traceback
    traceback.print_exc()

print("\n🎉 All cache module tests completed!")
