"""
Decoder: Extracts original text from encoded stories using the key.
"""

from .key_manager import KeyManager
from .utils import tokenize_encoded_text, DecodingError


def decode(encoded_text: str, key: str) -> str:
    """
    Decode encoded text using the key.
    
    Args:
        encoded_text: Story with hidden characters at key positions
        key: Same numeric key used for encoding
        
    Returns:
        Original plain text
        
    Raises:
        DecodingError: If decoding fails (e.g., word too short)
        
    Example:
        >>> decode("Blue path makes seem", "223")
        'Lake'
    """
    key_manager = KeyManager(key)
    tokens = tokenize_encoded_text(encoded_text)
    
    # Extract only word tokens (skip spaces/newlines for now)
    word_tokens = [t for t in tokens if t not in [' ', '\n']]
    
    # Simplified approach: process tokens sequentially
    # Each token (word or space/newline) corresponds to a character index in order
    # Formatting spaces between words are added by encoder but don't correspond to characters
    # We need to distinguish: which spaces are original vs formatting?
    # Heuristic: spaces that appear as tokens and are not between two consecutive words
    # are original. But encoder always adds spaces between words, so this is tricky.
    
    # Better approach: process in order, map each word to sequential position
    # Skip formatting spaces (single spaces between words) for character mapping
    space_positions = {}
    char_index_map = {}
    
    word_index = 0
    char_index = 0
    last_was_word = False
    
    for i, token in enumerate(tokens):
        if token == ' ':
            # Check if this is formatting (single space between two words)
            if last_was_word and i + 1 < len(tokens) and tokens[i+1] not in [' ', '\n']:
                # Formatting space - skip for char_index mapping
                last_was_word = False
                continue
            else:
                # Original space
                space_positions[word_index] = ' '
                char_index += 1
                last_was_word = False
        elif token == '\n':
            space_positions[word_index] = '\n'
            char_index += 1
            last_was_word = False
        elif token not in [' ', '\n']:
            # Word token
            char_index_map[word_index] = char_index
            char_index += 1
            word_index += 1
            last_was_word = True
    
    # Decode: extract characters from words using character index mapping
    decoded_chars = []
    
    for i, word in enumerate(word_tokens):
        # Insert space/newline if there was one at this position
        if i in space_positions:
            decoded_chars.append(space_positions[i])
        
        # Get original character index for this word
        orig_char_index = char_index_map.get(i, i)  # Fallback to word index if not mapped
        
        # Extract character at key position using original character index
        position = key_manager.get_position(orig_char_index)
        
        if position >= len(word):
            raise DecodingError(
                f"Word '{word}' at word index {i} (char index {orig_char_index}) too short for position {position}. "
                f"Word length: {len(word)}, required position: {position}"
            )
        
        decoded_chars.append(word[position])
    
    return ''.join(decoded_chars)

