import unittest
import json
import threading
import time
from datetime import datetime
from jsonpath_ng import parse as standard_parse
from jsonpath_ng.ext import parse as extended_parse
from jsonpath_ng.cache import get_cache, configure_cache, CacheManager, LRUCacheStrategy


class TestJsonPathCache(unittest.TestCase):
    """Test JSONPath expression caching functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Configure a fresh cache for each test
        configure_cache(strategy=LRUCacheStrategy(max_size=100), persist=False)
        self.cache = get_cache()
        
        # Test data
        self.test_data = {
            "store": {
                "book": [
                    {"category": "reference", "author": "Nigel Rees", "title": "Sayings of the Century", "price": 8.95},
                    {"category": "fiction", "author": "Evelyn Waugh", "title": "Sword of Honour", "price": 12.99},
                    {"category": "fiction", "author": "Herman Melville", "title": "Moby Dick", "isbn": "0-553-21311-3", "price": 8.99},
                    {"category": "fiction", "author": "J. R. R. Tolkien", "title": "The Lord of the Rings", "isbn": "0-395-19395-8", "price": 22.99}
                ],
                "bicycle": {"color": "red", "price": 19.95}
            }
        }

    def test_basic_cache_hit_standard_parser(self):
        """Test basic cache hit for standard parser."""
        expression = "$.store.book[*].author"
        
        # First parse - should be a miss
        parsed1 = standard_parse(expression)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 1)
        self.assertEqual(stats["hits"], 0)
        self.assertEqual(stats["misses"], 1)
        
        # Second parse - should be a hit
        parsed2 = standard_parse(expression)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 2)
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)
        
        # Both parsed objects should be the same instance
        self.assertIs(parsed1, parsed2)

    def test_basic_cache_hit_extended_parser(self):
        """Test basic cache hit for extended parser."""
        expression = "$.store.book[?(@.price < 10)].title"
        
        # First parse - should be a miss
        parsed1 = extended_parse(expression)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 1)
        self.assertEqual(stats["hits"], 0)
        self.assertEqual(stats["misses"], 1)
        
        # Second parse - should be a hit
        parsed2 = extended_parse(expression)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 2)
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)
        
        # Both parsed objects should be the same instance
        self.assertIs(parsed1, parsed2)

    def test_cache_disabled(self):
        """Test cache disabled functionality."""
        expression = "$.store.bicycle.color"
        
        # Parse with cache disabled
        parsed1 = standard_parse(expression, use_cache=False)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 0)  # No cache requests
        
        # Parse again with cache disabled
        parsed2 = standard_parse(expression, use_cache=False)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 0)  # Still no cache requests
        
        # Parsed objects should be different instances
        self.assertIsNot(parsed1, parsed2)

    def test_cache_different_configs(self):
        """Test that different configs produce different cache keys."""
        expression = "$.store.book[*].price"
        
        # Standard parser
        parsed_standard = standard_parse(expression)
        
        # Extended parser (different config)
        parsed_extended = extended_parse(expression)
        
        # They should be different instances
        self.assertIsNot(parsed_standard, parsed_extended)
        
        # Cache should have both entries
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 2)
        self.assertEqual(stats["hits"], 0)
        self.assertEqual(stats["misses"], 2)

    def test_cache_eviction(self):
        """Test LRU cache eviction strategy."""
        # Configure a small cache for testing eviction
        configure_cache(strategy=LRUCacheStrategy(max_size=3), persist=False)
        cache = get_cache()
        
        # Parse 4 expressions
        expr1 = standard_parse("$.store.book[0]")
        expr2 = standard_parse("$.store.book[1]")
        expr3 = standard_parse("$.store.book[2]")
        expr4 = standard_parse("$.store.book[3]")
        
        # Cache size should be 3 (LRU eviction)
        self.assertEqual(cache.strategy.get_size(), 3)
        
        # Access expr1 again (should make it most recently used)
        standard_parse("$.store.book[0]")
        
        # Parse a 5th expression - should evict expr2 (now LRU)
        expr5 = standard_parse("$.store.bicycle")
        
        # Cache size should still be 3
        self.assertEqual(cache.strategy.get_size(), 3)
        
        # Check which entries are in cache
        self.assertIsNotNone(cache.get("$.store.book[0]"))  # Should be present
        self.assertIsNone(cache.get("$.store.book[1]"))    # Should be evicted
        self.assertIsNotNone(cache.get("$.store.book[2]"))  # Should be present
        self.assertIsNotNone(cache.get("$.store.book[3]"))  # Should be present
        self.assertIsNotNone(cache.get("$.store.bicycle"))  # Should be present

    def test_cache_concurrent_access(self):
        """Test cache concurrent access from multiple threads."""
        expression = "$.store.book[?(@.category == 'fiction')].title"
        results = []
        
        def parse_expression():
            """Parse expression in a thread."""
            parsed = extended_parse(expression)
            result = parsed.find(self.test_data)
            results.append(len(result))
        
        # Create multiple threads to parse the same expression
        threads = []
        for _ in range(10):
            t = threading.Thread(target=parse_expression)
            threads.append(t)
            t.start()
        
        # Wait for all threads to complete
        for t in threads:
            t.join()
        
        # All threads should get the same result
        self.assertTrue(all(r == 3 for r in results))
        
        # Cache should have only one miss (the first parse)
        stats = self.cache.get_stats()
        self.assertEqual(stats["requests"], 10)
        self.assertEqual(stats["hits"], 9)
        self.assertEqual(stats["misses"], 1)

    def test_cache_clear(self):
        """Test cache clear functionality."""
        # Parse some expressions
        standard_parse("$.store.book[0]")
        standard_parse("$.store.book[1]")
        extended_parse("$.store.book[?(@.price > 10)]")
        
        # Cache should have 3 entries
        self.assertEqual(self.cache.strategy.get_size(), 3)
        
        # Clear the cache
        self.cache.clear()
        
        # Cache should be empty
        self.assertEqual(self.cache.strategy.get_size(), 0)
        
        # Parse again - should be misses
        standard_parse("$.store.book[0]")
        stats = self.cache.get_stats()
        self.assertEqual(stats["misses"], 1)  # Miss count reset

    def test_cache_delete(self):
        """Test cache delete functionality."""
        expr1 = "$.store.book[0]"
        expr2 = "$.store.book[1]"
        
        # Parse both expressions
        standard_parse(expr1)
        standard_parse(expr2)
        
        # Cache should have 2 entries
        self.assertEqual(self.cache.strategy.get_size(), 2)
        
        # Delete one entry
        self.cache.delete(expr1)
        
        # Cache should have 1 entry left
        self.assertEqual(self.cache.strategy.get_size(), 1)
        
        # Check that expr1 is not in cache, but expr2 is
        self.assertIsNone(self.cache.get(expr1))
        self.assertIsNotNone(self.cache.get(expr2))

    def test_cache_performance(self):
        """Test cache performance improvement."""
        expression = "$.store.book[?(@.price < 10) & @.category == 'fiction']"
        
        # Time without cache (first parse)
        start_time = time.time()
        parsed = extended_parse(expression, use_cache=False)
        without_cache = time.time() - start_time
        
        # Time with cache (second parse)
        extended_parse(expression, use_cache=True)  # Warm up cache
        start_time = time.time()
        parsed = extended_parse(expression, use_cache=True)
        with_cache = time.time() - start_time
        
        # Cache should be significantly faster
        self.assertLess(with_cache, without_cache * 0.1)  # At least 10x faster


if __name__ == '__main__':
    unittest.main()
