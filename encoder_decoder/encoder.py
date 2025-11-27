"""
Encoder module: Transforms plain text into semantically coherent stories.
"""

from typing import Optional
from .utils import (
    calculate_ascii_sum,
    find_emoji_for_value,
    is_valid_leftover,
    get_emoji_range
)
from .llm_integration import call_llm_for_words
from .config import CONTEXT_WINDOW_SIZE, SLIDING_WINDOW_SIZE, ASCII_MULTIPLIER


def _manage_context(context: str, new_words: str) -> str:
    """
    Manage story context, using sliding window if it gets too long.
    
    Args:
        context: Current story context
        new_words: New words to add
        
    Returns:
        Updated context (possibly truncated)
    """
    updated = f"{context} {new_words}".strip()
    
    # Count words
    word_count = len(updated.split())
    
    # If context exceeds window, use sliding window
    if word_count > CONTEXT_WINDOW_SIZE:
        words = updated.split()
        # Keep last N words
        words = words[-SLIDING_WINDOW_SIZE:]
        updated = " ".join(words)
    
    return updated


def encode(plain_text: str, use_llm: bool = True) -> str:
    """
    Encode plain text into semantically coherent story.
    
    Process (per character):
    1. Calculate InitialNum = ord(character)
    2. Calculate NumToEncode = InitialNum × 10
    3. Call LLM to generate contextually appropriate words where:
       - sum(ord(c) for c in words) < NumToEncode
       - Words continue narrative from previous segments
       - Aim for sum between NumToEncode - 40 and NumToEncode - 1
    4. Calculate Leftover = NumToEncode - sum(ord(c) for c in words)
    5. Select emoji where emoji_value == Leftover
    6. Append [words][emoji] to encoded output
    7. Update context with new words
    8. Repeat for next character
    
    Args:
        plain_text: Input text to encode
        use_llm: If True, use real LLM API; if False, use mock mode
        
    Returns:
        Encoded story text with emojis
        
    Raises:
        ValueError: If encoding fails (e.g., leftover out of emoji range)
    """
    if not plain_text:
        return ""
    
    encoded_parts = []
    context = ""  # Story context that grows with each character
    min_val, max_val = get_emoji_range()
    
    # Process each character
    for i, char in enumerate(plain_text):
        try:
            # Step 1: Calculate InitialNum
            initial_num = ord(char)
            
            # Step 2: Calculate NumToEncode (multiplier for better coherence)
            num_to_encode = initial_num * ASCII_MULTIPLIER
            
            # Step 3: Call LLM to generate words
            # Target: words with ASCII sum < NumToEncode
            # Desired range: [NumToEncode - 40, NumToEncode - 1]
            words = call_llm_for_words(
                context=context,
                target_sum=num_to_encode,
                use_llm=use_llm
            )
            
            # Validate words
            if not words:
                raise ValueError(
                    f"LLM returned empty words for character '{char}' (ASCII {initial_num})"
                )
            
            # Step 4: Calculate word ASCII sum
            word_sum = calculate_ascii_sum(words)
            
            if word_sum >= num_to_encode:
                # This should not happen if LLM works correctly, but handle it
                raise ValueError(
                    f"Generated words '{words}' have ASCII sum {word_sum} >= target {num_to_encode} "
                    f"for character '{char}' (ASCII {initial_num})"
                )
            
            # Step 5: Calculate leftover
            leftover = num_to_encode - word_sum
            
            # CRITICAL: Ensure word_sum + leftover = num_to_encode is divisible by ASCII_MULTIPLIER
            # Since num_to_encode = InitialNum * ASCII_MULTIPLIER, it's always divisible by ASCII_MULTIPLIER
            # So word_sum + leftover should equal num_to_encode and be divisible by ASCII_MULTIPLIER
            total_check = word_sum + leftover
            if total_check != num_to_encode:
                # Math error - this should never happen
                raise ValueError(
                    f"Math error: word_sum ({word_sum}) + leftover ({leftover}) = {total_check} != NumToEncode ({num_to_encode})"
                )
            # Note: total_check should always equal num_to_encode, which is divisible by ASCII_MULTIPLIER
            # But we verify anyway for safety
            if num_to_encode % ASCII_MULTIPLIER != 0:
                raise ValueError(
                    f"Invalid NumToEncode: {num_to_encode} is not divisible by {ASCII_MULTIPLIER}. "
                    f"This should never happen since NumToEncode = InitialNum ({initial_num}) * {ASCII_MULTIPLIER}."
                )
            
            # Validate leftover is in emoji range
            if not is_valid_leftover(leftover):
                # Try to adjust: regenerate with different target
                # This is an edge case that should be rare
                raise ValueError(
                    f"Leftover {leftover} is outside emoji range [{min_val}, {max_val}] "
                    f"for character '{char}' (ASCII {initial_num}). "
                    f"Word sum: {word_sum}, NumToEncode: {num_to_encode}. "
                    f"Consider expanding emoji range or adjusting word generation."
                )
            
            # Step 6: Find matching emoji
            emoji = find_emoji_for_value(leftover)
            
            # Step 7: Append to result
            segment = f"{words}{emoji}"
            encoded_parts.append(segment)
            
            # Step 8: Update context
            context = _manage_context(context, words)
            
        except Exception as e:
            # Provide detailed error information
            raise ValueError(
                f"Encoding failed at character {i} ('{char}', ASCII {ord(char)}): {str(e)}"
            )
    
    return "".join(encoded_parts)

