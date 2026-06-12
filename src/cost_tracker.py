"""
Cost calculation and tracking for API requests.
"""

from typing import List, Dict
from config import MODEL_COSTS


class CostTracker:
    """Tracks API costs and provides cost estimation."""

    def __init__(self) -> None:
        self.total_cost = 0.0

    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """
        Calculate the cost of an API request.

        Args:
            model: The model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens

        Returns:
            Total cost in dollars
        """
        costs = MODEL_COSTS.get(model, MODEL_COSTS["gpt-4.1"])
        input_cost = (input_tokens / 1000) * costs["input"]
        output_cost = (output_tokens / 1000) * costs["output"]
        return input_cost + output_cost

    def add_cost(self, cost: float) -> None:
        """Add a cost to the total."""
        self.total_cost += cost

    def estimate_tokens(self, messages: List[Dict[str, str]]) -> int:
        """
        Estimate token count for messages.

        Args:
            messages: List of message dictionaries

        Returns:
            Estimated token count
        """
        return sum(len(m["content"]) / 4 for m in messages)

    def estimate_request_cost(self, history_size: int, model: str = "gpt-4.1") -> float:
        """
        Estimate the cost of a request based on history size.

        Args:
            history_size: Number of messages in conversation history
            model: Model to use for estimation

        Returns:
            Estimated cost
        """
        input_tokens = history_size * 40
        output_tokens = 200
        return self.calculate_cost(model, input_tokens, output_tokens)

    def get_total_cost(self) -> float:
        """Get the total cost rounded to 2 decimal places."""
        return round(self.total_cost, 2)
