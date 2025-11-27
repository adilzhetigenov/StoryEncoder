"""
Configuration settings for StoryEncoder.
"""

import os

# Load environment variables from .env file (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not installed, skip .env loading
    pass

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL = "gemini-2.0-flash-exp"  # or "gemini-1.5-pro", "gemini-1.5-flash"

# Encoding Configuration
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"
CONTEXT_WINDOW_SIZE = 500  # Use full context up to this many words
SLIDING_WINDOW_SIZE = 200  # Use last N words if context exceeds window
ASCII_MULTIPLIER = int(os.getenv("ASCII_MULTIPLIER", "20"))  # Multiply ASCII by this (higher = more words per char, better coherence)

# Emoji Configuration
# Range expands automatically based on ASCII_MULTIPLIER to handle larger leftovers
# Formula: max_range = ASCII_MULTIPLIER * 10 (with minimum of 40)
# This ensures we can handle leftovers up to 10x the multiplier
EMOJI_RANGE = (0, max(40, ASCII_MULTIPLIER * 10))  # Auto-expands with multiplier

# LLM Configuration
MAX_LLM_RETRIES = 3
LLM_MAX_TOKENS = 100
LLM_TEMPERATURE = 0.7

# Performance Configuration
ENABLE_PROGRESS_BAR = True
BATCH_PROCESSING = False  # Future: encode multiple chars in one LLM call

