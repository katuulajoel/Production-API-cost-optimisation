"""
OpenAI API client wrapper.
"""

import asyncio
from typing import List, Dict
from openai import AsyncOpenAI
from config import (
    OPENAI_API_KEY,
    OPENAI_API_BASE,
    DEFAULT_MODEL,
    FALLBACK_MODEL,
    DEFAULT_TEMPERATURE,
    MAX_TOKENS,
)


class OpenAIClient:
    """Wrapper around OpenAI async client with fallback logic."""

    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_API_BASE,
        )
        self.request_count = 0

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = DEFAULT_TEMPERATURE
    ) -> tuple[str, int, int]:
        """
        Make a chat completion request with fallback.

        Args:
            messages: List of message dictionaries
            temperature: Sampling temperature

        Returns:
            Tuple of (response_content, input_tokens, output_tokens)
        """
        try:
            return self._make_request(DEFAULT_MODEL, messages, temperature)
        except Exception:
            return self._make_request(FALLBACK_MODEL, messages, temperature)

    def _make_request(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float
    ) -> tuple[str, int, int]:
        """
        Make a request to OpenAI API.

        Args:
            model: Model name to use
            messages: List of message dictionaries
            temperature: Sampling temperature

        Returns:
            Tuple of (response_content, input_tokens, output_tokens)
        """
        response = asyncio.run(
            self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=MAX_TOKENS,
            )
        )
        content = response.choices[0].message.content or ""

        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

        self.request_count += 1

        return content, input_tokens, output_tokens

    def get_request_count(self) -> int:
        """Get the total number of requests made."""
        return self.request_count
