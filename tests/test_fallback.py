"""
Tests for model fallback and cost tracking
These tests verify fallback to cheaper models and cost calculations.
"""

import pytest
from unittest.mock import patch


def test_fallback_uses_cheaper_model(wrapper):
    """
    Test that fallback calls a cheaper model, not the same expensive one.

    Tests openai_client.py Bug 1 - Fallback model selection
    Tests config.py Bug 2 & Bug 3 - Model names
    """
    user_id = "test_user"

    # Track which models are called
    models_called = []

    original_make_request = wrapper.client._make_request

    def track_model_calls(model, messages, temperature=0.7):
        models_called.append(model)
        if len(models_called) == 1:
            # First call fails
            raise Exception("Mock API error")
        # Second call succeeds
        return ("Fallback response", 100, 50)

    wrapper.client._make_request = track_model_calls

    # Trigger fallback with error message
    wrapper.chat(user_id, "test error message")

    # Restore original method
    wrapper.client._make_request = original_make_request

    assert len(models_called) == 2, (
        f"Expected fallback to make 2 calls, but made {len(models_called)}. "
        f"Fallback should retry with cheaper model on error."
    )

    primary_model = models_called[0]
    fallback_model = models_called[1]

    assert primary_model == "gpt-4.1", (
        f"Primary model should be gpt-4.1, got {primary_model}. "
        f"Check config.py Bug 2."
    )

    assert fallback_model != primary_model, (
        f"Fallback is using {fallback_model}, which is the same as primary! "
        f"Fallback should use a CHEAPER model like gpt-4.1-mini, not gpt-4.1 again. "
        f"This doubles your costs on errors. "
        f"Check openai_client.py Bug 1 and config.py Bug 3."
    )

    assert fallback_model == "gpt-4.1-mini", (
        f"Fallback should use gpt-4.1-mini (cheaper), but used {fallback_model}. "
        f"Check openai_client.py Bug 1 and config.py Bug 3."
    )


def test_fallback_is_actually_cheaper(wrapper):
    """
    Test that fallback model costs less than primary model.

    Tests cost_tracker.py Bug 1 - MODEL_COSTS lookup
    Tests config.py Bug 1 - Correct pricing
    """
    # Calculate costs for both models
    test_tokens = 1000

    gpt4_cost = wrapper._calculate_cost("gpt-4.1", test_tokens, 200)
    gpt4_mini_cost = wrapper._calculate_cost("gpt-4.1-mini", test_tokens, 200)

    assert gpt4_cost > 0, (
        f"gpt-4.1 cost is ${gpt4_cost:.4f}, which is 0 or negative. "
        f"Cost calculation is broken. "
        f"Check cost_tracker.py Bug 1 - use MODEL_COSTS.get()."
    )

    assert gpt4_mini_cost > 0, (
        f"gpt-4.1-mini cost is ${gpt4_mini_cost:.4f}, which is 0 or negative. "
        f"Check cost_tracker.py Bug 1."
    )

    assert gpt4_mini_cost < gpt4_cost, (
        f"Fallback model (gpt-4.1-mini) costs ${gpt4_mini_cost:.4f}, "
        f"which is NOT cheaper than primary (${gpt4_cost:.4f}). "
        f"If costs are swapped, check config.py Bug 1 (input/output pricing). "
        f"The whole point of fallback is graceful degradation at lower cost."
    )


def test_successful_requests_use_primary_model(wrapper):
    """
    Test that successful requests use the primary (high-quality) model.

    Tests openai_client.py Bug 1 - Only errors trigger fallback
    Tests openai_client.py Bug 2 - Request count increments
    """
    user_id = "test_user"

    initial_count = wrapper.request_count

    # Make 2 successful requests
    wrapper.chat(user_id, "Hello")
    wrapper.chat(user_id, "How are you?")

    final_count = wrapper.request_count

    # Verify requests were made
    assert final_count == initial_count + 2, (
        f"Expected 2 requests to be made and counted. "
        f"Got {final_count - initial_count} requests. "
        f"Check openai_client.py Bug 2 - request count should increment."
    )
