"""
Decoder module: Reverses the encoding process to recover original text.
"""

from typing import List
from .utils import split_by_emojis, calculate_ascii_sum
from .emoji_dict import get_emoji_value, get_emoji_range
from .config import ASCII_MULTIPLIER


def decode(encoded_text: str) -> str:
    """
    Decode encoded story text back to original plain text.
    
    Process:
    1. Split encoded text by emojis
    2. For each segment [words][emoji]:
       - Sum ASCII values of all characters in words
       - Add emoji's value from dictionary
       - NumToEncode = word_sum + emoji_value
       - InitialNum = NumToEncode / 10
       - Original character = chr(InitialNum)
    3. Concatenate all decoded characters
    
    Args:
        encoded_text: Encoded story text with emojis
        
    Returns:
        Original plain text
        
    Raises:
        ValueError: If decoding fails (invalid format, missing emoji, etc.)
    """
    if not encoded_text:
        return ""
    
    # Split text into segments (alternating words and emojis)
    segments = split_by_emojis(encoded_text)
    
    if len(segments) < 2:
        raise ValueError(
            f"Invalid encoded text format. Expected alternating words and emojis, "
            f"but got {len(segments)} segment(s)."
        )
    
    decoded_chars = []
    min_val, max_val = get_emoji_range()
    
    # Process pairs of (words, emoji)
    i = 0
    while i < len(segments):
        # Get words segment
        words = segments[i].strip()
        i += 1
        
        # Get emoji segment
        if i >= len(segments):
            raise ValueError(
                f"Invalid format: words segment '{words}' not followed by emoji. "
                f"Position: segment {i-1}"
            )
        
        emoji = segments[i].strip()
        i += 1
        
        # Validate emoji
        try:
            emoji_value = get_emoji_value(emoji)
        except ValueError as e:
            raise ValueError(
                f"Invalid emoji '{emoji}' at position {i-1}. {str(e)}"
            )
        
        # Calculate word ASCII sum
        word_sum = calculate_ascii_sum(words)
        
        # Calculate NumToEncode
        num_to_encode = word_sum + emoji_value
        
        # Validate that NumToEncode is divisible by ASCII_MULTIPLIER
        if num_to_encode % ASCII_MULTIPLIER != 0:
            raise ValueError(
                f"Invalid encoding: NumToEncode ({num_to_encode}) is not divisible by {ASCII_MULTIPLIER}. "
                f"Words: '{words}', Emoji: '{emoji}' (value: {emoji_value})"
            )
        
        # Calculate original ASCII value
        initial_num = num_to_encode // ASCII_MULTIPLIER
        
        # Convert to character
        try:
            original_char = chr(initial_num)
            decoded_chars.append(original_char)
        except ValueError as e:
            raise ValueError(
                f"Cannot convert ASCII value {initial_num} to character. "
                f"Words: '{words}', Emoji: '{emoji}', NumToEncode: {num_to_encode}. "
                f"Original error: {str(e)}"
            )
    
    return "".join(decoded_chars)

