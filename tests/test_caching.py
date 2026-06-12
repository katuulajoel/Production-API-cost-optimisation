"""
Tests for caching functionality
These tests verify basic cache operations and cache key generation.
"""

import pytest


def test_cache_works_for_duplicate_queries(wrapper):
    """
    Test that duplicate queries hit the cache.

    Tests cache.py Bug 1 & Bug 2 - Cache lookup and storage
    """
    user_id = "test_user"
    message = "What is Python?"

    initial_requests = wrapper.request_count

    # First call should make API request
    wrapper.chat(user_id, message)
    # Second call should hit cache
    wrapper.chat("different_user", message)

    new_requests = wrapper.request_count - initial_requests

    assert new_requests == 1, (
        f"Expected second call to hit cache, but API was called {new_requests} times. "
        f"Check cache.py Bug 1 (cache lookup) and Bug 2 (cache storage)."
    )


def test_cache_key_type_is_string(wrapper):
    """
    Test that cache keys are strings, not integers.

    Tests cache.py Bug 3 - Cache key generation using hash() vs hashlib
    """
    test_msg = "Test message"
    cache_key = wrapper._get_cache_key(test_msg)

    assert isinstance(cache_key, str), (
        f"Cache key is type {type(cache_key).__name__}, not str. "
        f"Using hash() returns int which is not stable across sessions. "
        f"Check cache.py Bug 3 - use hashlib.md5().hexdigest() instead."
    )


def test_cache_hit_rate_is_effective(wrapper):
    """
    Test that cache hit rate is calculated correctly.

    Tests cache.py Bug 1, Bug 2, and Bug 4 - Cache operations and hit rate calculation
    """
    user_id = "test_user"

    # Send messages with many duplicates (reduced to 6 for speed)
    messages = [
        "Hello",
        "What is AI?",
        "Hello",  # duplicate
        "What is AI?",  # duplicate
        "Hello",  # duplicate
        "What is AI?",  # duplicate
    ]

    for msg in messages:
        wrapper.chat(user_id, msg)

    hit_rate = wrapper.get_cache_hit_rate()

    # With 6 messages and 2 unique, we should have ~67% hit rate (4 hits / 6 total)
    assert hit_rate >= 50.0, (
        f"Cache hit rate is only {hit_rate:.1f}% with many duplicates. "
        f"Expected at least 50% hit rate. "
        f"Check cache.py Bug 1 (lookup), Bug 2 (storage), and Bug 4 (hit rate calculation)."
    )


def test_cache_key_stability(wrapper):
    """
    Test that cache keys are stable and long enough.

    Tests cache.py Bug 3 - Stable hashing
    """
    message = "Test message for caching"

    cache_key = wrapper._get_cache_key(message)

    assert isinstance(cache_key, str), (
        f"Cache key is {type(cache_key).__name__}, not str. "
        f"Check cache.py Bug 3."
    )
    assert len(cache_key) >= 16, (
        f"Cache key '{cache_key}' seems too short (length {len(cache_key)}). "
        f"MD5 hashes should be 32 characters. "
        f"Check cache.py Bug 3 - use hashlib.md5().hexdigest()."
    )


def test_different_messages_have_different_cache_keys(wrapper):
    """
    Test that different messages produce different cache keys.

    Tests cache.py Bug 3 - Hash collision
    """
    msg1 = "What is Python?"
    msg2 = "What is JavaScript?"

    key1 = wrapper._get_cache_key(msg1)
    key2 = wrapper._get_cache_key(msg2)

    assert isinstance(key1, str) and isinstance(key2, str), (
        f"Cache keys must be strings. Got {type(key1).__name__} and {type(key2).__name__}. "
        f"Check cache.py Bug 3."
    )
    assert key1 != key2, (
        f"Different messages generate the same cache key! "
        f"This will cause incorrect responses. "
        f"Check cache.py Bug 3."
    )
