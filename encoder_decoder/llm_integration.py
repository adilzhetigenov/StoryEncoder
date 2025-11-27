"""
LLM Integration module: Handles API calls to Gemini for generating contextual words.
Includes mock mode for testing without API calls.
"""

import random
import time
from typing import Optional
from .config import (
    GEMINI_API_KEY,
    LLM_MODEL,
    MAX_LLM_RETRIES,
    LLM_MAX_TOKENS,
    LLM_TEMPERATURE,
    MOCK_MODE,
    ASCII_MULTIPLIER
)
from .utils import calculate_ascii_sum, validate_ascii_constraint, clean_llm_output


# Fallback word pool for mock mode and fallback scenarios
FALLBACK_WORDS = [
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
    "been", "being", "have", "has", "had", "do", "does", "did", "will",
    "would", "could", "should", "may", "might", "must", "can", "this",
    "that", "these", "those", "i", "you", "he", "she", "it", "we", "they",
    "one", "two", "three", "first", "second", "last", "next", "then",
    "now", "here", "there", "where", "when", "what", "who", "how", "why",
    "once", "upon", "time", "long", "ago", "lived", "king", "queen",
    "prince", "princess", "wizard", "witch", "dragon", "castle", "forest",
    "mountain", "river", "lake", "sea", "ocean", "sky", "star", "moon",
    "sun", "light", "dark", "day", "night", "morning", "evening", "old",
    "young", "wise", "brave", "kind", "good", "evil", "magic", "power",
    "secret", "treasure", "journey", "adventure", "quest", "battle",
    "victory", "defeat", "friend", "enemy", "love", "hate", "hope", "fear"
]


def generate_mock_words(context: str, target_sum: int, min_sum: int = None) -> str:
    """
    Generate words using fallback word pool (for testing without LLM).
    Ensures leftover (target_sum - word_sum) is in valid emoji range [0, 40].
    
    Strategy: Pick a target leftover (0-40), then build words to reach target_sum - leftover.
    
    Args:
        context: Previous story context
        target_sum: Target ASCII sum (words must sum to less than this)
        min_sum: Minimum desired sum (defaults to target_sum - 40)
        
    Returns:
        Generated words string
    """
    # Pick a target leftover value (0-40)
    target_leftover = random.randint(0, 40)
    target_word_sum = target_sum - target_leftover
    
    words = []
    current_sum = 0
    SPACE_ASCII = 32  # Space character ASCII value
    
    # Build words until we're close to target_word_sum
    # We want to get within 10 of target_word_sum so we can fine-tune
    # CRITICAL: Never exceed target_sum
    # NOTE: When joining words with spaces, each space adds 32 to the sum
    max_iterations = 500
    for iteration in range(max_iterations):
        # Calculate what the sum would be with spaces: current_sum + (len(words)-1)*32 for existing spaces
        # When we add a new word, we'll add one more space if words is not empty
        current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
        
        # Check if we're close enough to target_word_sum (accounting for spaces)
        if current_sum_with_spaces >= target_word_sum - 10:
            break
        
        # Try to add a word
        word = random.choice(FALLBACK_WORDS)
        word_sum = calculate_ascii_sum(word)
        
        # Calculate sum if we add this word (with space if not first word)
        space_cost = SPACE_ASCII if words else 0  # Add space before new word if words exist
        new_sum_with_spaces = current_sum_with_spaces + space_cost + word_sum
        
        # CRITICAL: Must stay under target_sum
        if new_sum_with_spaces >= target_sum:
            # Word too large, try single character
            found = False
            for char in "abcdefghijklmnopqrstuvwxyz":
                char_sum = ord(char)
                char_space_cost = SPACE_ASCII if words else 0
                if current_sum_with_spaces + char_space_cost + char_sum < target_sum:
                    words.append(char)
                    current_sum += char_sum  # Don't add space to current_sum, we'll account for it in final
                    found = True
                    break
            if not found:
                # Can't add more without exceeding target_sum
                break
        else:
            # Word fits, add it
            words.append(word)
            current_sum += word_sum  # Don't add space here, we account for it separately
    
    # Fine-tune: try to get exactly to target_word_sum using single chars
    # Account for spaces in calculation
    current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
    remaining = target_word_sum - current_sum_with_spaces
    if remaining > 0 and remaining < 256:
        # Try to add characters to get closer (accounting for space)
        space_cost = SPACE_ASCII if words else 0
        for char in "abcdefghijklmnopqrstuvwxyz":
            char_sum = ord(char)
            total_with_char = current_sum_with_spaces + space_cost + char_sum
            if total_with_char < target_sum:
                test_leftover = target_sum - total_with_char
                if 0 <= test_leftover <= 40:
                    words.append(char)
                    current_sum += char_sum
                    break
    
    # Final validation - calculate sum with spaces
    final_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
    final_leftover = target_sum - final_sum_with_spaces
    
    # If still not valid, try different approach: use single character
    if final_leftover < 0 or final_leftover > 40:
        # Try each character to find one that works
        for char in "abcdefghijklmnopqrstuvwxyz":
            char_sum = ord(char)
            leftover = target_sum - char_sum
            if 0 <= leftover <= 40:
                return char
        
        # If no single char works, try building words more aggressively
        # For large targets, we need a more systematic approach
        # Try multiple target leftovers to find one that works
        for attempt in range(20):  # Try many attempts
            target_leftover = random.randint(0, 40)
            target_word_sum = target_sum - target_leftover
            
            words = []
            current_sum = 0
            
            # Build words systematically, accounting for spaces
            max_iterations = min(1000, target_word_sum // 50)  # Scale iterations with target
            for iteration in range(max_iterations):
                current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
                
                # Check if we're in valid range
                current_leftover = target_sum - current_sum_with_spaces
                if 0 <= current_leftover <= 40:
                    # We're done!
                    if words:
                        return " ".join(words)
                    break
                
                # Calculate how much more we need
                remaining_needed = target_word_sum - current_sum_with_spaces
                
                # If we're very close, try to fine-tune
                if -10 <= remaining_needed <= 10:
                    # Try to add exactly what we need
                    # Try single chars first (most precise)
                    for char in "abcdefghijklmnopqrstuvwxyz":
                        char_sum = ord(char)
                        space_cost = SPACE_ASCII if words else 0
                        new_sum = current_sum_with_spaces + space_cost + char_sum
                        if new_sum < target_sum:
                            new_leftover = target_sum - new_sum
                            if 0 <= new_leftover <= 40:
                                words.append(char)
                                return " ".join(words)
                    
                    # Try short words
                    for word in FALLBACK_WORDS[:30]:
                        word_sum = calculate_ascii_sum(word)
                        space_cost = SPACE_ASCII if words else 0
                        new_sum = current_sum_with_spaces + space_cost + word_sum
                        if new_sum < target_sum:
                            new_leftover = target_sum - new_sum
                            if 0 <= new_leftover <= 40:
                                words.append(word)
                                return " ".join(words)
                    break
                
                # Continue building - prefer longer words for large targets
                if remaining_needed > 200:
                    # Use longer words
                    word = random.choice(FALLBACK_WORDS)
                else:
                    # Use shorter words when close
                    word = random.choice(FALLBACK_WORDS[:30])
                
                word_sum = calculate_ascii_sum(word)
                space_cost = SPACE_ASCII if words else 0
                new_sum_with_spaces = current_sum_with_spaces + space_cost + word_sum
                
                if new_sum_with_spaces < target_sum:
                    words.append(word)
                    current_sum += word_sum
                else:
                    # Word too large, try single char
                    for char in "abcdefghijklmnopqrstuvwxyz":
                        char_sum = ord(char)
                        if current_sum_with_spaces + space_cost + char_sum < target_sum:
                            test_leftover = target_sum - (current_sum_with_spaces + space_cost + char_sum)
                            if 0 <= test_leftover <= 40:
                                words.append(char)
                                return " ".join(words)
                    break
            
            # Final check with spaces
            final_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
            final_leftover = target_sum - final_sum_with_spaces
            if 0 <= final_leftover <= 40 and words:
                return " ".join(words)
        
        # Last resort: single char
        for char in "abcdefghijklmnopqrstuvwxyz":
            char_sum = ord(char)
            leftover = target_sum - char_sum
            if 0 <= leftover <= 40:
                return char
        
        # If we reach here, target_sum is too small for any single char to work
        # This shouldn't happen for normal ASCII (0-255), but if it does,
        # we need to expand emoji range or use a different strategy
        # For now, return empty string and let encoder handle the error
        # Or try to build at least one word
        if target_sum > 40:
            # Try building with just one word
            for word in FALLBACK_WORDS:
                word_sum = calculate_ascii_sum(word)
                leftover = target_sum - word_sum
                if 0 <= leftover <= 40:
                    return word
        
        # Absolute last resort: try brute force with all words
        # Build up words until we're close, then fine-tune
        words = []
        current_sum = 0
        target_leftover = 20  # Middle of range
        target_word_sum = target_sum - target_leftover
        
        # Keep adding words until we're close
        for word in FALLBACK_WORDS * 10:  # Repeat word list
            word_sum = calculate_ascii_sum(word)
            space_cost = SPACE_ASCII if words else 0
            current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
            new_sum = current_sum_with_spaces + space_cost + word_sum
            
            if new_sum < target_sum:
                words.append(word)
                current_sum += word_sum
                current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII
                leftover = target_sum - current_sum_with_spaces
                if 0 <= leftover <= 40:
                    return " ".join(words)
                if current_sum_with_spaces >= target_word_sum - 50:
                    # Close enough, try to fine-tune
                    break
        
        # Fine-tune with single chars
        current_sum_with_spaces = current_sum + (len(words) - 1) * SPACE_ASCII if words else 0
        for char in "abcdefghijklmnopqrstuvwxyz" * 5:
            char_sum = ord(char)
            space_cost = SPACE_ASCII if words else 0
            new_sum = current_sum_with_spaces + space_cost + char_sum
            if new_sum < target_sum:
                leftover = target_sum - new_sum
                if 0 <= leftover <= 40:
                    words.append(char)
                    return " ".join(words)
        
        # If we still can't find a valid combination, return what we have
        # The encoder will handle the error
        result = " ".join(words) if words else "a"
        return result
    
    result = " ".join(words) if words else "a"
    
    # Final validation: ensure result actually produces valid leftover
    result_sum = calculate_ascii_sum(result)
    result_leftover = target_sum - result_sum
    
    if result_leftover < 0 or result_leftover > 40:
        # Last resort: try to find any valid combination
        # This should rarely happen, but handle it
        for word in FALLBACK_WORDS:
            word_sum = calculate_ascii_sum(word)
            leftover = target_sum - word_sum
            if 0 <= leftover <= 40:
                return word
        
        # If still nothing works, there's a fundamental issue
        # For very large targets, we might need to expand emoji range
        # But for now, return the best we have and let encoder handle error
        return result
    
    return result


def call_gemini_api(prompt: str) -> str:
    """
    Call Gemini API with given prompt.
    
    Args:
        prompt: Prompt text for Gemini
        
    Returns:
        Response text from Gemini
        
    Raises:
        Exception: If API call fails
    """
    try:
        import google.generativeai as genai
    except ImportError:
        raise ImportError(
            "google-generativeai package not installed. Install with: pip install google-generativeai"
        )
    
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY not set. Set it in .env file or environment variables."
        )
    
    # Configure Gemini API
    genai.configure(api_key=GEMINI_API_KEY)
    
    try:
        # Create the model
        model = genai.GenerativeModel(LLM_MODEL)
        
        # Generate content with configuration
        generation_config = {
            "temperature": LLM_TEMPERATURE,
            "max_output_tokens": LLM_MAX_TOKENS,
        }
        
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )
        
        return response.text.strip()
    except Exception as e:
        raise Exception(f"Gemini API call failed: {str(e)}")


def build_llm_prompt(context: str, target_sum: int) -> str:
    """
    Build prompt for LLM to generate contextual words.
    
    Args:
        context: Previous story context
        target_sum: Target ASCII sum
        
    Returns:
        Formatted prompt string
    """
    min_sum = max(0, target_sum - 40)
    # With larger multiplier, we can ask for more words for better coherence
    word_count_hint = min(10, max(3, target_sum // 200))  # Scale word count with target
    
    prompt = f"""You are continuing a story. Here's the story so far:

{context}

Generate the next {word_count_hint}-15 words that:

1. Continue this narrative naturally and meaningfully
2. Have a total ASCII sum strictly less than {target_sum}
3. Aim for an ASCII sum between {min_sum} and {target_sum - 1}

CRITICAL: Calculate the ASCII value of each character (including spaces) and ensure the total is under {target_sum}.

Return ONLY the words with no explanation, quotes, or punctuation at the end."""
    
    return prompt


def call_llm_for_words(
    context: str,
    target_sum: int,
    use_llm: bool = True,
    max_attempts: int = None
) -> str:
    """
    Generate contextually appropriate words using LLM or mock mode.
    
    Args:
        context: Previous story context (for narrative continuity)
        target_sum: Target ASCII sum (words must sum to less than this)
        use_llm: If True, use real LLM API; if False, use mock mode
        max_attempts: Maximum retry attempts (defaults to config value)
        
    Returns:
        Generated words string that meets ASCII constraints
        
    Raises:
        Exception: If all attempts fail
    """
    if max_attempts is None:
        max_attempts = MAX_LLM_RETRIES
    
    min_sum = max(0, target_sum - 40)
    
    # Use mock mode if configured or requested
    if MOCK_MODE or not use_llm:
        return generate_mock_words(context, target_sum, min_sum)
    
    # Try LLM with retries
    last_error = None
    for attempt in range(max_attempts):
        try:
            # Build prompt
            prompt = build_llm_prompt(context, target_sum)
            
            # Call API
            response = call_gemini_api(prompt)
            
            # Clean response
            words = clean_llm_output(response)
            
            # Validate constraint
            if not words:
                raise ValueError("LLM returned empty response")
            
            actual_sum = calculate_ascii_sum(words)
            
            if actual_sum >= target_sum:
                # Retry with adjusted prompt
                if attempt < max_attempts - 1:
                    # Adjust target for next attempt
                    adjusted_target = actual_sum - 1
                    prompt = build_llm_prompt(context, adjusted_target)
                    continue
                else:
                    # Last attempt: use fallback
                    return generate_mock_words(context, target_sum, min_sum)
            
            if actual_sum < min_sum and attempt < max_attempts - 1:
                # Too low, try again with encouragement to use more words
                prompt = build_llm_prompt(context, target_sum)
                prompt += f"\n\nNote: Your previous attempt had ASCII sum {actual_sum}, which is below the desired minimum of {min_sum}. Please generate more words."
                continue
            
            # Success!
            return words
            
        except Exception as e:
            last_error = e
            if attempt < max_attempts - 1:
                # Wait before retry
                time.sleep(0.5)
                continue
            else:
                # All attempts failed, use fallback
                print(f"Warning: Gemini API failed after {max_attempts} attempts: {str(e)}")
                print("Falling back to mock word generation.")
                return generate_mock_words(context, target_sum, min_sum)
    
    # Should not reach here, but just in case
    return generate_mock_words(context, target_sum, min_sum)

