"""
Configuration settings for Positional Encoder.
"""

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not installed, skip .env loading
    pass

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LLM_MODEL = "claude-sonnet-4-20250514"
MAX_LLM_RETRIES = 5

# Encoding Configuration
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"
CASE_SENSITIVE = False  # Whether 'A' and 'a' are treated differently

# Validation
MIN_WORD_LENGTH = 1
MAX_WORD_LENGTH = 20  # Prevent extremely long words

# Fallback word list path (for non-LLM mode)
WORD_LIST_PATH = "/usr/share/dict/words"  # Unix/Mac
# WORD_LIST_PATH = "words.txt"  # Custom word list

# LLM Configuration
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 50

# Context Management
CONTEXT_WINDOW_SIZE = 500  # Full context up to this many words
SLIDING_WINDOW_SIZE = 200  # Use last N words if context exceeds window

# Progress Bar
ENABLE_PROGRESS_BAR = True  # Show progress bar for long texts

