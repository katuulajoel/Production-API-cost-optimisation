"""
Tests for context management
These tests verify conversation history trimming and context window limits.
"""

import pytest


def test_context_does_not_grow_unbounded(wrapper):
    """
    Test that context is limited to prevent cost explosion.

    Tests conversation_manager.py Bug 1 & Bug 2 - Context window limiting
    Tests config.py Bug 4 - MAX_CONTEXT_MESSAGES constant
    """
    user_id = "test_user"

    # Add messages directly to conversation manager (no API calls needed)
    for i in range(50):
        wrapper.conversation_manager.add_message(user_id, "user", f"Message number {i}")
        wrapper.conversation_manager.add_message(user_id, "assistant", f"Response {i}")

    context_size = wrapper.get_context_size(user_id)

    assert context_size <= 20, (
        f"Context size is {context_size} messages after 50 exchanges. "
        f"Without context limiting, this will cause exponential cost growth. "
        f"Check conversation_manager.py Bug 1 (get_history) and Bug 2 (add_message), "
        f"and config.py Bug 4 (MAX_CONTEXT_MESSAGES constant)."
    )


def test_long_conversation_stays_affordable(wrapper):
    """
    Test that long conversations don't have exponentially growing costs.

    Tests conversation_manager.py Bug 1 & Bug 2 - Prevents cost explosion
    Tests cost_tracker.py Bug 1 & Bug 4 - Cost calculation
    """
    user_id = "test_user"

    # Simulate a long conversation without API calls - add messages directly
    for i in range(50):
        wrapper.conversation_manager.add_message(user_id, "user", f"Message {i}")
        wrapper.conversation_manager.add_message(user_id, "assistant", f"Response {i}")

    estimated_cost = wrapper.estimate_request_cost(user_id)

    # First check that cost is being calculated at all
    assert estimated_cost > 0.001, (
        f"Estimated cost is ${estimated_cost:.4f}, which is essentially 0. "
        f"Cost calculation is broken. "
        f"Check cost_tracker.py Bug 1 - use MODEL_COSTS.get() instead of hardcoded zeros."
    )

    # Then check that it's not too high due to unbounded context
    assert estimated_cost < 0.10, (
        f"After 50 messages, next request costs ${estimated_cost:.2f}. "
        f"This indicates unbounded context growth. "
        f"Check conversation_manager.py Bug 1 & Bug 2 for context limiting, "
        f"and cost_tracker.py Bug 4 (token estimation multiplier)."
    )


def test_context_trimming_preserves_recent_messages(wrapper):
    """
    Test that context trimming keeps recent messages, not old ones.

    Tests conversation_manager.py Bug 1 & Bug 2 - Proper trimming logic
    """
    user_id = "test_user"

    # Add messages directly (no API calls needed)
    for i in range(30):
        wrapper.conversation_manager.add_message(user_id, "user", f"Message {i}")
        wrapper.conversation_manager.add_message(user_id, "assistant", f"Response {i}")

    context_size = wrapper.get_context_size(user_id)

    assert context_size <= 20, (
        f"After 30 exchanges, context has {context_size} messages. "
        f"Should be limited to MAX_CONTEXT_MESSAGES. "
        f"Check conversation_manager.py Bug 1 & Bug 2."
    )

    # Verify recent messages are preserved
    history = wrapper.conversation_manager.get_history(user_id)

    if history:
        last_user_message = None
        for msg in reversed(history):
            if msg["role"] == "user":
                last_user_message = msg["content"]
                break

        assert last_user_message and "29" in last_user_message, (
            f"Last user message '{last_user_message}' is not recent. "
            f"Context trimming should preserve RECENT messages, not old ones. "
            f"Check conversation_manager.py Bug 1 & Bug 2 - use [-MAX_CONTEXT_MESSAGES:]."
        )


def test_context_size_returns_message_count(wrapper):
    """
    Test that get_context_size returns message count, not character count.

    Tests conversation_manager.py Bug 3 - get_context_size implementation
    """
    user_id = "test_user"

    # Add messages directly (no API calls needed)
    for i in range(3):
        wrapper.conversation_manager.add_message(user_id, "user", "Hi")
        wrapper.conversation_manager.add_message(user_id, "assistant", "Hello!")

    context_size = wrapper.get_context_size(user_id)

    # After 3 exchanges, we should have ~6 messages (3 user + 3 assistant)
    # If counting characters, "Hi" (2 chars) + "Hello!" (6 chars) * 3 = 24
    assert context_size >= 4 and context_size <= 8, (
        f"After 3 exchanges, context_size is {context_size}. "
        f"Expected ~6 messages (3 user + 3 assistant). "
        f"If much higher (like 24), you're counting characters instead of messages. "
        f"Check conversation_manager.py Bug 3 - use len() not sum(len(content))."
    )


def test_active_conversations_count(wrapper):
    """
    Test that active conversations count returns number of users, not messages.

    Tests conversation_manager.py Bug 4 - get_active_conversations_count implementation
    """
    # Create conversations with 3 different users
    wrapper.chat("user1", "Hello")
    wrapper.chat("user2", "Hi there")
    wrapper.chat("user3", "Hey")
    wrapper.chat("user1", "Another message")

    active_count = wrapper.conversation_manager.get_active_conversations_count()

    assert active_count == 3, (
        f"Active conversations count is {active_count}, expected 3 users. "
        f"If much higher, you're counting total messages instead of conversations. "
        f"Check conversation_manager.py Bug 4 - use len(self.conversations)."
    )
