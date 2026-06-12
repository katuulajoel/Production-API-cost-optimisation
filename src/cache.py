"""
Simple caching mechanism for API responses.
"""

import hashlib
from typing import Dict, Optional


class ResponseCache:
    """Cache for storing and retrieving API responses."""

    def __init__(self) -> None:
        self.cache: Dict[str, str] = {}
        self.hits = 0
        self.misses = 0

    def get(self, message: str) -> Optional[str]:
        """
        Retrieve a cached response for a message.

        Args:
            message: The user message to look up

        Returns:
            Cached response if found, None otherwise
        """
        cache_key = self._get_cache_key(message)
        if cache_key in self.cache:
            self.hits += 1
            return self.cache[cache_key]
        self.misses += 1
        return None

    def set(self, message: str, response: str) -> None:
        """
        Store a response in the cache.

        Args:
            message: The user message (key)
            response: The API response (value)
        """
        cache_key = self._get_cache_key(message)
        self.cache[cache_key] = response

    def _get_cache_key(self, message: str) -> str:
        """Generate a cache key from a message."""
        return hashlib.md5(message.encode()).hexdigest()

    def get_hit_rate(self) -> float:
        """Calculate cache hit rate as a percentage."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100

    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return {
            "cache_hits": self.hits,
            "cache_misses": self.misses,
        }
