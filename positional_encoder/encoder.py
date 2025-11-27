"""
Encoder: Transforms plain text into semantically coherent stories
using key-based positional encoding.
"""

from typing import List
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    # Fallback: create a no-op tqdm
    def tqdm(iterable, **kwargs):
        return iterable

from .key_manager import KeyManager
from .llm_integration import generate_word_with_char_at_position
from .utils import (
    validate_word,
    EncodingError,
    calculate_min_word_length,
    normalize_character
)
from .config import ENABLE_PROGRESS_BAR, CONTEXT_WINDOW_SIZE, SLIDING_WINDOW_SIZE


def encode(
    plain_text: str,
    key: str,
    use_llm: bool = True
) -> str:
    """
    Encode plain text using positional key-based encoding.
    
    Args:
        plain_text: Text to encode
        key: Numeric key (digits 1-9)
        use_llm: Use LLM for word generation (False = use dictionary)
        
    Returns:
        Encoded story with hidden characters at key positions
        
    Raises:
        EncodingError: If encoding fails
        
    Example:
        >>> encode("Lake", "223", use_llm=True)
        'Blue path makes seem'
    """
    key_manager = KeyManager(key)
    encoded_words: List[str] = []
    context = ""
    
    # Process characters with progress bar
    chars_list = list(plain_text)
    if ENABLE_PROGRESS_BAR and HAS_TQDM and len(chars_list) > 5:
        chars_to_process = tqdm(chars_list, desc="Encoding", unit="char")
    else:
        chars_to_process = chars_list
    
    for i, char in enumerate(chars_to_process):
        # Special handling for spaces/newlines
        if char == ' ':
            encoded_words.append(' ')
            # Update context (spaces are part of context)
            context = _update_context(encoded_words, context)
            continue
        elif char == '\n':
            encoded_words.append('\n')
            context += '\n'
            continue
        
        # Get position for this character
        position = key_manager.get_position(i)
        
        # Generate word with char at position
        if use_llm:
            word = generate_word_with_char_at_position(
                char, position, context
            )
        else:
            from .utils import find_word_from_dictionary
            word = find_word_from_dictionary(char, position)
        
        # Validate word
        if not validate_word(word, char, position):
            # Try to fix case sensitivity
            normalized_char = normalize_character(char)
            if not validate_word(word, normalized_char, position):
                raise EncodingError(
                    f"Failed to encode '{char}' at position {position}. "
                    f"Generated word '{word}' does not have '{char}' at position {position}."
                )
        
        encoded_words.append(word)
        context = _update_context(encoded_words, context)
    
    # Join words, preserving spaces and newlines
    return _join_encoded_words(encoded_words)


def _update_context(encoded_words: List[str], current_context: str) -> str:
    """
    Update context for LLM, using sliding window if needed.
    
    Args:
        encoded_words: List of encoded words/tokens
        current_context: Current context string
        
    Returns:
        Updated context string
    """
    # Build full context from words
    full_context = _join_encoded_words(encoded_words)
    
    # Apply sliding window if context is too long
    words = full_context.split()
    if len(words) > CONTEXT_WINDOW_SIZE:
        # Use last N words
        words = words[-SLIDING_WINDOW_SIZE:]
        return ' '.join(words)
    
    return full_context


def _join_encoded_words(words: List[str]) -> str:
    """
    Join encoded words, preserving spaces and newlines.
    
    Args:
        words: List of words, spaces, and newlines
        
    Returns:
        Joined string with proper spacing
    """
    result = []
    i = 0
    
    while i < len(words):
        if words[i] == '\n':
            # Newline: add as-is, skip following space if present
            result.append('\n')
            i += 1
        elif words[i] == ' ':
            # Space: add as-is
            result.append(' ')
            i += 1
        else:
            # Word: add word
            result.append(words[i])
            i += 1
            
            # Add space after word if next token is not space/newline
            if i < len(words) and words[i] not in [' ', '\n']:
                result.append(' ')
    
    return ''.join(result).rstrip()


def _handle_special_char(char: str, position: int, context: str, use_llm: bool) -> str:
    """
    Handle special character encoding.
    
    Args:
        char: Special character to encode
        position: Position in word
        context: Story context
        use_llm: Whether to use LLM
        
    Returns:
        Encoded word for special character
    """
    # For now, treat all characters the same
    # Special handling can be added here for punctuation, numbers, etc.
    if use_llm:
        return generate_word_with_char_at_position(char, position, context)
    else:
        from .utils import find_word_from_dictionary
        return find_word_from_dictionary(char, position)

