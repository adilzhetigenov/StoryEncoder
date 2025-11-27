"""
LLM Integration: Claude API calls for word generation with positional constraints.
"""

import os
from typing import Optional
from .config import ANTHROPIC_API_KEY, LLM_MODEL, MAX_LLM_RETRIES, MOCK_MODE, LLM_TEMPERATURE, LLM_MAX_TOKENS
from .utils import validate_word, find_word_from_dictionary, clean_llm_output, EncodingError


class LLMError(Exception):
    """Raised when LLM fails to generate valid word"""
    pass


def generate_word_with_char_at_position(
    char: str,
    position: int,
    context: str = "",
    max_attempts: int = MAX_LLM_RETRIES
) -> str:
    """
    Generate a word with specific character at specific position using LLM.
    
    Args:
        char: Character that must be at position
        position: 0-based position in word
        context: Story context so far (for coherence)
        max_attempts: Maximum retry attempts
        
    Returns:
        Generated word with char at position
        
    Raises:
        LLMError: If LLM fails to generate valid word after max_attempts
    """
    if MOCK_MODE:
        return find_word_from_dictionary(char, position)
    
    # Check if API key is available
    if not ANTHROPIC_API_KEY:
        # Fallback to dictionary if no API key
        return find_word_from_dictionary(char, position)
    
    # Build prompt
    prompt = _build_word_generation_prompt(char, position, context)
    
    # Try multiple attempts
    for attempt in range(max_attempts):
        try:
            word = _call_claude_for_word(prompt)
            word = clean_llm_output(word)
            
            # Validate word
            if validate_word(word, char, position):
                return word
            
            # If validation fails, try again with adjusted prompt
            if attempt < max_attempts - 1:
                prompt = _build_word_generation_prompt(
                    char, position, context, strict=True, previous_attempt=word
                )
        
        except Exception as e:
            if attempt == max_attempts - 1:
                # Last attempt failed, use dictionary fallback
                return find_word_from_dictionary(char, position)
            continue
    
    # All attempts failed, use dictionary fallback
    return find_word_from_dictionary(char, position)


def _build_word_generation_prompt(
    char: str,
    position: int,
    context: str = "",
    strict: bool = False,
    previous_attempt: Optional[str] = None
) -> str:
    """
    Build LLM prompt for word generation.
    
    Args:
        char: Character that must be at position
        position: 0-based position in word
        context: Story context
        strict: Whether to use strict mode
        previous_attempt: Previous failed attempt (for retry)
        
    Returns:
        Formatted prompt string
    """
    position_1_indexed = position + 1
    min_length = position + 1
    
    prompt_parts = [
        "You are writing a coherent story. Here's the story so far:",
        "",
        context if context else "(This is the beginning of the story.)",
        "",
        f"Generate the next single word that:",
        f"1. Continues this narrative naturally",
        f"2. Has the character '{char}' at position {position_1_indexed} (1-indexed)",
        f"3. Is a valid English word (minimum {min_length} characters long)",
        f"4. Flows naturally from the context",
        "",
        f"CRITICAL: The character at position {position_1_indexed} must be EXACTLY '{char}'.",
    ]
    
    # Add examples
    examples = _get_examples_for_char_position(char, position)
    if examples:
        prompt_parts.append("")
        prompt_parts.append("Examples for reference:")
        for example in examples:
            prompt_parts.append(f"- {example}")
    
    # Add strict warning if retrying
    if strict and previous_attempt:
        prompt_parts.append("")
        prompt_parts.append(
            f"Previous attempt '{previous_attempt}' did not have '{char}' at position {position_1_indexed}. "
            "Please ensure the character is at the exact position specified."
        )
    
    prompt_parts.append("")
    prompt_parts.append("Return ONLY the single word, no explanation or punctuation.")
    
    return "\n".join(prompt_parts)


def _get_examples_for_char_position(char: str, position: int) -> list:
    """
    Get example words for character at position.
    
    Args:
        char: Character
        position: 0-based position
        
    Returns:
        List of example words
    """
    char_lower = char.lower()
    position_1_indexed = position + 1
    
    # Common examples based on position
    examples = []
    
    if position == 0:
        # First character
        if char_lower == 'l':
            examples = ["Lake", "Light", "Long"]
        elif char_lower == 'a':
            examples = ["Apple", "About", "After"]
        elif char_lower == 'k':
            examples = ["Keep", "Kind", "Know"]
        elif char_lower == 'e':
            examples = ["Each", "Even", "Ever"]
    elif position == 1:
        # Second character
        if char_lower == 'l':
            examples = ["Blue", "Also", "Ally"]
        elif char_lower == 'a':
            examples = ["Path", "Last", "Water"]
        elif char_lower == 'k':
            examples = ["Makes", "Takes", "Bakes"]
        elif char_lower == 'e':
            examples = ["Seem", "Keep", "Deep"]
    elif position == 2:
        # Third character
        if char_lower == 'l':
            examples = ["Tall", "Call", "Fall"]
        elif char_lower == 'a':
            examples = ["Bake", "Make", "Take"]
        elif char_lower == 'k':
            examples = ["Makes", "Bakes", "Takes"]
        elif char_lower == 'e':
            examples = ["Three", "Where", "There"]
    
    # Format examples
    formatted = []
    for example in examples:
        if len(example) > position and example[position].lower() == char_lower:
            formatted.append(
                f"If char='{char}' and position={position_1_indexed} (1-indexed), "
                f"word could be: \"{example}\""
            )
    
    return formatted[:3]  # Return up to 3 examples


def _call_claude_for_word(prompt: str) -> str:
    """
    Call Claude API to generate word.
    
    Args:
        prompt: Prompt for word generation
        
    Returns:
        Generated word
        
    Raises:
        LLMError: If API call fails
    """
    try:
        import anthropic
        
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        message = client.messages.create(
            model=LLM_MODEL,
            max_tokens=LLM_MAX_TOKENS,
            temperature=LLM_TEMPERATURE,
            messages=[{"role": "user", "content": prompt}]
        )
        
        if not message.content or len(message.content) == 0:
            raise LLMError("Empty response from Claude API")
        
        return message.content[0].text.strip()
    
    except ImportError:
        raise LLMError(
            "anthropic package not installed. "
            "Install with: pip install anthropic"
        )
    except Exception as e:
        raise LLMError(f"Claude API call failed: {str(e)}")


def handle_special_characters(char: str) -> str:
    """
    Handle encoding of special characters.
    
    Args:
        char: Character to handle
        
    Returns:
        Character representation (may be modified for special cases)
        
    Note:
        - Space: encode as space, word boundary
        - Newline: encode as newline, paragraph boundary
        - Punctuation: encode within word or as separator
        - Numbers: encode as digit within word
    """
    # For now, treat all characters the same
    # Spaces and newlines are handled separately in encoder
    return char

