"""
Configuration and constants for the AI wrapper.
"""

import os
from dotenv import load_dotenv

load_dotenv()

MODEL_COSTS = {
    "gpt-4.1": {"input": 0.03, "output": 0.06},
    "gpt-4.1-mini": {"input": 0.001, "output": 0.002},
}

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_API_BASE = os.environ.get("OPENAI_API_BASE", "")

DEFAULT_MODEL = "gpt-4.1"

FALLBACK_MODEL = "gpt-4.1-mini"

DEFAULT_TEMPERATURE = 0.7
MAX_TOKENS = 200

MAX_CONTEXT_MESSAGES = 10
