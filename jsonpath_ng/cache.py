import os
import json
import logging
from collections import OrderedDict
from threading import RLock
from typing import Any, Dict, Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a single cache entry with metadata."""
    def __init__(self, key: str, value: Any, created_at: Optional[datetime] = None):
        self.key = key
        self.value = value
        self.created_at = created_at or datetime.utcnow()
        self.last_accessed = datetime.utcnow()

    def to_dict(self) -> Dict:
        """Convert cache entry to dictionary for serialization."""
        return {
            "key": self.key,
            "value": self.value,
            "created_at": self.created_at.isoformat(),
            "last_accessed": self.last_accessed.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'CacheEntry':
        """Create cache entry from dictionary."""
        return cls(
            key=data["key"],
            value=data["value"],
            created_at=datetime.fromisoformat(data["created_at"])
        )


class CacheStrategy:
    """Base class for cache strategies."""
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size

    def get(self, key: str) -> Optional[CacheEntry]:
        """Get a value from the cache."""
        raise NotImplementedError()

    def put(self, key: str, value: Any) -> None:
        """Put a value into the cache."""
        raise NotImplementedError()

    def delete(self, key: str) -> None:
        """Delete a value from the cache."""
        raise NotImplementedError()

    def clear(self) -> None:
        """Clear all values from the cache."""
        raise NotImplementedError()

    def get_size(self) -> int:
        """Get the current size of the cache."""
        raise NotImplementedError()


class LRUCacheStrategy(CacheStrategy):
    """LRU (Least Recently Used) cache strategy."""
    def __init__(self, max_size: int = 1000):
        super().__init__(max_size)
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.lock = RLock()

    def get(self, key: str) -> Optional[CacheEntry]:
        """Get a value from the cache, updating its last accessed time."""
        with self.lock:
            if key not in self.cache:
                return None
            # Move to end to mark as recently used
            entry = self.cache.pop(key)
            entry.last_accessed = datetime.utcnow()
            self.cache[key] = entry
            return entry

    def put(self, key: str, value: Any) -> None:
        """Put a value into the cache, evicting the least recently used if necessary."""
        with self.lock:
            if key in self.cache:
                # Remove existing entry to update it
                self.cache.pop(key)
            elif len(self.cache) >= self.max_size:
                # Evict least recently used item (first in OrderedDict)
                self.cache.popitem(last=False)
            
            # Add new entry
            self.cache[key] = CacheEntry(key, value)

    def delete(self, key: str) -> None:
        """Delete a value from the cache."""
        with self.lock:
            if key in self.cache:
                del self.cache[key]

    def clear(self) -> None:
        """Clear all values from the cache."""
        with self.lock:
            self.cache.clear()

    def get_size(self) -> int:
        """Get the current size of the cache."""
        with self.lock:
            return len(self.cache)


class CacheManager:
    """Manages JSONPath expression caching with configurable strategies."""
    def __init__(self, 
                 strategy: Optional[CacheStrategy] = None,
                 max_size: int = 1000,
                 persist: bool = False,
                 persist_path: str = ".jsonpath_cache.json",
                 key_generator: Optional[Callable[[str, Optional[Dict]], str]] = None):
        self.strategy = strategy or LRUCacheStrategy(max_size)
        self.persist = persist
        self.persist_path = persist_path
        self.key_generator = key_generator or self._default_key_generator
        self.lock = RLock()
        
        # Cache statistics
        self.stats = {
            "hits": 0,
            "misses": 0,
            "requests": 0
        }
        
        # Load persisted cache if enabled
        if self.persist:
            self._load_persisted_cache()

    def _default_key_generator(self, expression: str, config: Optional[Dict]) -> str:
        """Default key generator using expression and config hash."""
        # Create a string representation of the config for hashing
        config_str = json.dumps(config or {}, sort_keys=True)
        # Use a simple hash of the expression and config
        return f"{hash(expression + config_str):x}"

    def get(self, expression: str, config: Dict = None) -> Optional[Any]:
        """Get a parsed JSONPath expression from the cache."""
        config = config or {}
        key = self.key_generator(expression, config)
        
        with self.lock:
            entry = self.strategy.get(key)
            self.stats["requests"] += 1
            
            if entry:
                self.stats["hits"] += 1
                logger.debug(f"Cache hit for key: {key}")
                return entry.value
            else:
                self.stats["misses"] += 1
                logger.debug(f"Cache miss for key: {key}")
                return None

    def put(self, expression: str, value: Any, config: Dict = None) -> None:
        """Put a parsed JSONPath expression into the cache."""
        config = config or {}
        key = self.key_generator(expression, config)
        
        with self.lock:
            self.strategy.put(key, value)
            logger.debug(f"Cache put for key: {key}")
            
            # Persist cache if enabled
            if self.persist:
                self._persist_cache()

    def delete(self, expression: str, config: Dict = None) -> None:
        """Delete a parsed JSONPath expression from the cache."""
        config = config or {}
        key = self.key_generator(expression, config)
        
        with self.lock:
            self.strategy.delete(key)
            logger.debug(f"Cache delete for key: {key}")
            
            # Persist cache if enabled
            if self.persist:
                self._persist_cache()

    def clear(self) -> None:
        """Clear all entries from the cache."""
        with self.lock:
            self.strategy.clear()
            logger.debug("Cache cleared")
            
            # Persist cache if enabled
            if self.persist:
                self._persist_cache()

    def get_stats(self) -> Dict:
        """Get cache statistics."""
        with self.lock:
            return self.stats.copy()

    def _persist_cache(self) -> None:
        """Persist the current cache state to disk."""
        try:
            with open(self.persist_path, 'w') as f:
                # Convert cache entries to dictionaries for serialization
                cache_data = {
                    "entries": [entry.to_dict() for entry in self.strategy.cache.values()],
                    "stats": self.stats,
                    "persisted_at": datetime.utcnow().isoformat()
                }
                json.dump(cache_data, f, indent=2, default=str)
            logger.debug(f"Cache persisted to {self.persist_path}")
        except Exception as e:
            logger.error(f"Failed to persist cache: {e}")

    def _load_persisted_cache(self) -> None:
        """Load persisted cache from disk."""
        if not os.path.exists(self.persist_path):
            logger.debug(f"No persisted cache found at {self.persist_path}")
            return
            
        try:
            with open(self.persist_path, 'r') as f:
                cache_data = json.load(f)
                
            # Rebuild cache entries
            for entry_data in cache_data.get("entries", []):
                entry = CacheEntry.from_dict(entry_data)
                self.strategy.put(entry.key, entry.value)
                
            # Update stats
            self.stats.update(cache_data.get("stats", {}))
            
            logger.debug(f"Loaded {len(self.strategy.cache)} entries from persisted cache")
        except Exception as e:
            logger.error(f"Failed to load persisted cache: {e}")


# Global cache instance
_cache_instance: Optional[CacheManager] = None


def get_cache() -> CacheManager:
    """Get the global cache instance."""
    global _cache_instance
    if _cache_instance is None:
        # Initialize with default settings
        max_size = int(os.environ.get("JSONPATH_CACHE_MAX_SIZE", "1000"))
        persist = os.environ.get("JSONPATH_CACHE_PERSIST", "false").lower() == "true"
        persist_path = os.environ.get("JSONPATH_CACHE_PERSIST_PATH", ".jsonpath_cache.json")
        
        _cache_instance = CacheManager(
            max_size=max_size,
            persist=persist,
            persist_path=persist_path
        )
    return _cache_instance


def configure_cache(**kwargs) -> None:
    """Configure the global cache instance."""
    global _cache_instance
    _cache_instance = CacheManager(**kwargs)
