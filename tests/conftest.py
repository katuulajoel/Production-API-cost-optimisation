"""
Pytest configuration and shared fixtures for Production API Challenge tests.
"""

import sys
from pathlib import Path
import pytest

# Add src directory to path so tests can import modules
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


class SmartAIWrapper:
    """
    Test wrapper that composes all modules together.
    Students will fix bugs in the individual modules.
    """

    def __init__(self):
        from cache import ResponseCache
        from cost_tracker import CostTracker
        from conversation_manager import ConversationManager
        from openai_client import OpenAIClient

        self.client = OpenAIClient()
        self.cache = ResponseCache()
        self.cost_tracker = CostTracker()
        self.conversation_manager = ConversationManager()

    def chat(self, user_id: str, message: str) -> str:
        """Process a chat message with caching and conversation history."""
        # Add user message to history
        self.conversation_manager.add_message(user_id, "user", message)

        # Check cache first
        cached_response = self.cache.get(message)
        if cached_response:
            return cached_response

        # Get conversation history and make API call
        history = self.conversation_manager.get_history(user_id)
        response, input_tokens, output_tokens = self.client.chat_completion(history)

        # Track cost
        cost = self.cost_tracker.calculate_cost("gpt-4.1", input_tokens, output_tokens)
        self.cost_tracker.add_cost(cost)

        # Cache response
        self.cache.set(message, response)

        # Add assistant response to history
        self.conversation_manager.add_message(user_id, "assistant", response)

        return response

    def get_context_size(self, user_id: str) -> int:
        """Get the number of messages in a user's conversation."""
        return self.conversation_manager.get_context_size(user_id)

    def get_cache_hit_rate(self) -> float:
        """Get cache hit rate as a percentage."""
        return self.cache.get_hit_rate()

    def estimate_request_cost(self, user_id: str) -> float:
        """Estimate the cost of the next request for a user."""
        history_size = self.get_context_size(user_id)
        return self.cost_tracker.estimate_request_cost(history_size)

    def get_stats(self):
        """Get comprehensive statistics about API usage."""
        cache_stats = self.cache.get_stats()
        return {
            "total_requests": self.client.get_request_count(),
            "cache_hits": cache_stats["cache_hits"],
            "cache_misses": cache_stats["cache_misses"],
            "cache_hit_rate": self.get_cache_hit_rate(),
            "active_conversations": self.conversation_manager.get_active_conversations_count(),
            "total_cost": self.cost_tracker.get_total_cost(),
        }

    # Expose internal methods for testing
    @property
    def request_count(self) -> int:
        """Exposed for testing: Get request count."""
        return self.client.get_request_count()

    def _get_cache_key(self, message: str):
        """Exposed for testing: Get cache key for a message."""
        return self.cache._get_cache_key(message)

    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Exposed for testing: Calculate cost."""
        return self.cost_tracker.calculate_cost(model, input_tokens, output_tokens)

    def _make_request(self, model: str, messages: list, temperature: float = 0.7):
        """Exposed for testing: Make a request."""
        return self.client._make_request(model, messages, temperature)


@pytest.fixture
def wrapper():
    """
    Fixture providing a fresh SmartAIWrapper instance for each test.

    Returns:
        SmartAIWrapper: A new wrapper instance that calls OpenAI API
    """
    return SmartAIWrapper()