"""
Tests for cost tracking functionality
These tests verify cost calculations and accumulation.
"""

import pytest


def test_costs_are_accumulated(wrapper):
    """
    Test that costs are being tracked and accumulated.

    Tests cost_tracker.py Bug 2 - Cost accumulation
    Tests cost_tracker.py Bug 1 - Cost calculation
    """
    user_id = "test_user"

    initial_cost = wrapper.cost_tracker.get_total_cost()

    # Mock a request with known token counts
    original_chat_completion = wrapper.client.chat_completion

    def mock_completion(messages, temperature=0.7):
        return ("Response", 1000, 500)  # 1000 input, 500 output tokens

    wrapper.client.chat_completion = mock_completion

    # Make a few requests
    wrapper.chat(user_id, "test1")
    wrapper.chat(user_id, "test2")
    wrapper.chat(user_id, "test3")

    wrapper.client.chat_completion = original_chat_completion

    final_cost = wrapper.cost_tracker.get_total_cost()

    assert final_cost > initial_cost, (
        f"Total cost is ${final_cost:.4f}, which didn't increase from ${initial_cost:.4f}. "
        f"Costs are not being accumulated. "
        f"Check cost_tracker.py Bug 2 - uncomment self.total_cost += cost."
    )

    # Each request: 1000 input tokens * $0.03/1k + 500 output * $0.06/1k = $0.06
    # 3 requests = $0.18 total
    assert final_cost > 0.15, (
        f"After 3 requests, total cost is only ${final_cost:.4f}. "
        f"Expected ~$0.18 (3 * $0.06). "
        f"Check cost_tracker.py Bug 1 (MODEL_COSTS lookup) and Bug 2 (accumulation)."
    )


def test_request_count_increments(wrapper):
    """
    Test that request count is being incremented.

    Tests openai_client.py Bug 2 - Request count tracking
    """
    user_id = "test_user"

    initial_count = wrapper.request_count

    # Make 3 real requests
    for i in range(3):
        wrapper.chat(user_id, f"Count test {i}")

    final_count = wrapper.request_count

    assert final_count == initial_count + 3, (
        f"Request count is {final_count}, expected {initial_count + 3}. "
        f"Request count is not being incremented. "
        f"Check openai_client.py Bug 2 - uncomment self.request_count += 1."
    )


def test_token_counts_not_swapped(wrapper):
    """
    Test that input and output token counts are not swapped.

    Tests openai_client.py Bug 4 - Token count assignment
    """
    user_id = "test_user"

    # Add several messages to build up context
    for i in range(5):
        wrapper.conversation_manager.add_message(user_id, "user", f"This is message number {i} with some content")
        wrapper.conversation_manager.add_message(user_id, "assistant", f"Response {i}")

    # Track token counts
    token_counts = []

    original_make_request = wrapper.client._make_request

    def track_tokens(model, messages, temperature):
        content, input_tokens, output_tokens = original_make_request(model, messages, temperature)
        token_counts.append((input_tokens, output_tokens))
        return content, input_tokens, output_tokens

    wrapper.client._make_request = track_tokens

    # Make a request
    wrapper.chat(user_id, "This is a longer message to ensure we have more input tokens than output")

    wrapper.client._make_request = original_make_request

    if token_counts:
        input_tokens, output_tokens = token_counts[0]

        # With context, input tokens should be much higher than output tokens
        # Output is limited to MAX_TOKENS=200, but input includes all context
        assert input_tokens > output_tokens, (
            f"Input tokens ({input_tokens}) should be greater than output tokens ({output_tokens}) "
            f"when there's conversation context. If not, tokens might be swapped. "
            f"Check openai_client.py Bug 4 - verify input_tokens = prompt_tokens, "
            f"output_tokens = completion_tokens."
        )


def test_cost_estimation_uses_correct_multiplier(wrapper):
    """
    Test that cost estimation uses correct token multiplier.

    Tests cost_tracker.py Bug 4 - Token estimation multiplier
    """
    user_id = "test_user"

    # Mock some conversation history
    for i in range(5):
        wrapper.conversation_manager.add_message(user_id, "user", f"Message {i}")
        wrapper.conversation_manager.add_message(user_id, "assistant", f"Response {i}")

    # Get context size
    context_size = wrapper.get_context_size(user_id)

    # Estimate cost
    estimated_cost = wrapper.estimate_request_cost(user_id)

    # The multiplier should be 40, not 4
    # With 10 messages and multiplier of 4, cost would be ~$0.001
    # With 10 messages and multiplier of 40, cost would be ~$0.02

    assert estimated_cost > 0.005, (
        f"Estimated cost is ${estimated_cost:.4f} for {context_size} messages. "
        f"This seems too low. "
        f"Check cost_tracker.py Bug 4 - use multiplier of 40, not 4."
    )
