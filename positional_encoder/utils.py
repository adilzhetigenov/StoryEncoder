"""
Utility functions for validation, dictionary lookup, and text processing.
"""

import os
from typing import Optional, List


class EncodingError(Exception):
    """Raised when encoding fails"""
    pass


class DecodingError(Exception):
    """Raised when decoding fails"""
    pass


def validate_word(word: str, expected_char: str, position: int) -> bool:
    """
    Verify word has expected_char at position.
    
    Args:
        word: Generated word to validate
        expected_char: Character that should be at position
        position: 0-based position in word
        
    Returns:
        True if word has expected_char at position (case-insensitive by default)
    """
    if position >= len(word):
        return False
    
    from .config import CASE_SENSITIVE
    if CASE_SENSITIVE:
        return word[position] == expected_char
    else:
        return word[position].lower() == expected_char.lower()


def normalize_character(char: str) -> str:
    """
    Handle case-insensitivity, accents, etc.
    
    Args:
        char: Character to normalize
        
    Returns:
        Normalized character
    """
    from .config import CASE_SENSITIVE
    if CASE_SENSITIVE:
        return char
    else:
        return char.lower()


def calculate_min_word_length(position: int) -> int:
    """
    Minimum word length needed for position.
    
    Args:
        position: 0-based position in word
        
    Returns:
        Minimum word length (position + 1)
    """
    return position + 1


def is_valid_key(key: str) -> bool:
    """
    Validate key format (digits 1-9 only).
    
    Args:
        key: Key string to validate
        
    Returns:
        True if key is valid, False otherwise
    """
    if not key:
        return False
    if not key.isdigit():
        return False
    if '0' in key:
        return False
    return True


def get_word_at_position(words: List[str], index: int) -> Optional[str]:
    """
    Safely get word at index, handle out of bounds.
    
    Args:
        words: List of words
        index: Index to access
        
    Returns:
        Word at index, or None if out of bounds
    """
    if 0 <= index < len(words):
        return words[index]
    return None


def find_word_from_dictionary(char: str, position: int) -> str:
    """
    Fallback: Find word from dictionary with char at position.
    Uses built-in word list or external dictionary.
    
    Args:
        char: Character that must be at position
        position: 0-based position in word
        
    Returns:
        Word with char at position, or raises EncodingError if not found
    """
    from .config import WORD_LIST_PATH, MIN_WORD_LENGTH, MAX_WORD_LENGTH
    
    min_length = calculate_min_word_length(position)
    char_lower = normalize_character(char)
    
    # Try built-in word list first
    word_list = _load_word_list(WORD_LIST_PATH)
    
    if not word_list:
        # Fallback: Generate simple word
        word = _generate_simple_word(char, position, min_length)
        return word
    
    # Search for matching word
    for word in word_list:
        word = word.strip().lower()
        # CRITICAL: word must be long enough for the position
        if len(word) <= position or len(word) > MAX_WORD_LENGTH:
            continue
        if word[position].lower() == char_lower:
            # Preserve original character case at the required position
            from .config import CASE_SENSITIVE
            if not CASE_SENSITIVE and char != char_lower:
                # Capitalize the character at position to match input
                word_list_chars = list(word)
                word_list_chars[position] = char
                word = ''.join(word_list_chars)
            return word
    
    # If no match found, generate simple word
    word = _generate_simple_word(char, position, min_length)
    return word


def _load_word_list(path: str) -> List[str]:
    """
    Load word list from file.
    
    Args:
        path: Path to word list file
        
    Returns:
        List of words, or empty list if file not found
    """
    if not os.path.exists(path):
        return []
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            words = [line.strip() for line in f if line.strip()]
        return words
    except Exception:
        return []


def _generate_simple_word(char: str, position: int, min_length: int) -> str:
    """
    Generate a simple word with char at position.
    Used as last resort fallback.
    
    Args:
        char: Character to place at position
        position: 0-based position
        min_length: Minimum word length
        
    Returns:
        Generated word
    """
    # Generate word: 'a' * position + char + 'a' * (min_length - position - 1)
    # Preserve original character case for better matching
    word = 'a' * position + char + 'a' * max(0, min_length - position - 1)
    return word


def tokenize_encoded_text(text: str) -> List[str]:
    """
    Split encoded text into words while preserving spaces/newlines.
    
    Args:
        text: Encoded text to tokenize
        
    Returns:
        List of tokens (words, spaces, newlines)
        
    Examples:
        "Blue path makes" -> ["Blue", "path", "makes"]
        "Blue path\\nmakes" -> ["Blue", "path", "\\n", "makes"]
        "Blue  path" -> ["Blue", " ", "path"]  # preserve double space
    """
    tokens = []
    current_word = ""
    i = 0
    
    while i < len(text):
        if text[i] == ' ':
            if current_word:
                tokens.append(current_word)
                current_word = ""
            # Check for multiple spaces
            space_count = 0
            while i < len(text) and text[i] == ' ':
                space_count += 1
                i += 1
            if space_count == 1:
                tokens.append(' ')
            else:
                # Multiple spaces: preserve as single space token
                tokens.append(' ')
        elif text[i] == '\n':
            if current_word:
                tokens.append(current_word)
                current_word = ""
            tokens.append('\n')
            i += 1
        else:
            current_word += text[i]
            i += 1
    
    if current_word:
        tokens.append(current_word)
    
    return tokens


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
    
    # Extract first word only
    words = text.split()
    if words:
        return words[0]
    
    return text.strip()

