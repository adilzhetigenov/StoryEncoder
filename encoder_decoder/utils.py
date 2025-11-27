"""
Utility functions for ASCII calculations, validation, and text processing.
"""

import re
from typing import List, Tuple
from .emoji_dict import get_emoji_range, is_valid_emoji_value


def calculate_ascii_sum(text: str) -> int:
    """
    Calculate sum of ASCII values for all characters in text.
    Handles Unicode characters by using ord() which works for all code points.
    """
    return sum(ord(c) for c in text)


def validate_ascii_constraint(words: str, max_sum: int) -> bool:
    """
    Verify that words meet ASCII constraint (sum < max_sum).
    
    Args:
        words: Text to validate
        max_sum: Maximum allowed ASCII sum
        
    Returns:
        True if sum < max_sum, False otherwise
    """
    actual_sum = calculate_ascii_sum(words)
    return actual_sum < max_sum


def find_emoji_for_value(value: int) -> str:
    """
    Get emoji for given value, raise error if not found.
    
    Args:
        value: Numeric value to find emoji for
        
    Returns:
        Emoji character string
        
    Raises:
        ValueError: If value is outside supported range
    """
    from .emoji_dict import get_emoji_for_value
    if not is_valid_emoji_value(value):
        min_val, max_val = get_emoji_range()
        raise ValueError(
            f"Value {value} is outside emoji range [{min_val}, {max_val}]. "
            f"Cannot find matching emoji."
        )
    return get_emoji_for_value(value)


def extract_emojis(text: str) -> List[str]:
    """
    Extract all emojis from text for splitting.
    Uses regex to find emoji characters (Unicode emoji ranges).
    
    Returns:
        List of emoji characters found in text
    """
    # Comprehensive pattern matching all emoji ranges in Unicode
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # Emoticons
        "\U0001F300-\U0001F5FF"  # Misc Symbols and Pictographs
        "\U0001F680-\U0001F6FF"  # Transport and Map
        "\U0001F1E0-\U0001F1FF"  # Flags
        "\U00002702-\U000027B0"  # Dingbats
        "\U000024C2-\U0001F251"  # Enclosed characters
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs (includes 🧐)
        "\U00002600-\U000026FF"  # Miscellaneous Symbols
        "\U00002700-\U000027BF"  # Dingbats
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.findall(text)


def is_valid_leftover(leftover: int, emoji_range: Tuple[int, int] = None) -> bool:
    """
    Check if leftover value fits in emoji value range.
    
    Args:
        leftover: Value to check
        emoji_range: Optional tuple (min, max), defaults to emoji_dict range
        
    Returns:
        True if leftover is within range, False otherwise
    """
    if emoji_range is None:
        emoji_range = get_emoji_range()
    min_val, max_val = emoji_range
    return min_val <= leftover <= max_val


def split_by_emojis(text: str) -> List[str]:
    """
    Split text by emoji characters, preserving both words and emojis.
    Returns list of segments where each segment is either text or emoji.
    
    Args:
        text: Text containing emojis
        
    Returns:
        List of text segments (alternating between words and emojis)
    """
    # Comprehensive pattern matching all emoji ranges in Unicode
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # Emoticons
        "\U0001F300-\U0001F5FF"  # Misc Symbols and Pictographs
        "\U0001F680-\U0001F6FF"  # Transport and Map
        "\U0001F1E0-\U0001F1FF"  # Flags
        "\U00002702-\U000027B0"  # Dingbats
        "\U000024C2-\U0001F251"  # Enclosed characters
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs (includes 🧐)
        "\U00002600-\U000026FF"  # Miscellaneous Symbols
        "\U00002700-\U000027BF"  # Dingbats
        "]+",
        flags=re.UNICODE
    )
    
    # Split by emojis, keeping the emojis as separate elements
    parts = []
    last_end = 0
    
    for match in emoji_pattern.finditer(text):
        # Add text before emoji
        if match.start() > last_end:
            parts.append(text[last_end:match.start()])
        # Add emoji
        parts.append(match.group())
        last_end = match.end()
    
    # Add remaining text
    if last_end < len(text):
        parts.append(text[last_end:])
    
    return parts


def clean_llm_output(text: str) -> str:
    """
    Clean LLM output by removing quotes, extra whitespace, and punctuation at end.
    
    Args:
        text: Raw LLM output
        
    Returns:
        Cleaned text ready for encoding
    """
    # Remove surrounding quotes if present
    text = text.strip()
    if text.startswith('"') and text.endswith('"'):
        text = text[1:-1]
    elif text.startswith("'") and text.endswith("'"):
        text = text[1:-1]
    
    # Remove trailing punctuation (but keep internal punctuation)
    text = text.rstrip('.,!?;:')
    
    # Normalize whitespace
    text = ' '.join(text.split())
    
    return text.strip()

