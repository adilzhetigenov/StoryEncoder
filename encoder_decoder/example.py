"""
Example demo: Detailed walkthrough of encoding "Lake".
"""

from .encoder import encode
from .decoder import decode
from .utils import calculate_ascii_sum, split_by_emojis
from .emoji_dict import get_emoji_value
from .config import ASCII_MULTIPLIER


def demo_encoding():
    """Show complete walkthrough of encoding 'Lake'."""
    text = "Lake"
    print(f"Original text: {text}\n")
    
    # Encode with mock mode for demonstration
    print("Encoding with mock mode (use_llm=False)...")
    encoded = encode(text, use_llm=False)
    print(f"Encoded story: {encoded}\n")
    
    # Decode
    decoded = decode(encoded)
    print(f"Decoded text: {decoded}\n")
    print(f"Match: {text == decoded}\n")
    
    # Show step-by-step breakdown
    print("=" * 60)
    print("DETAILED BREAKDOWN FOR EACH CHARACTER")
    print("=" * 60)
    
    context = ""
    segments = split_by_emojis(encoded)
    
    char_index = 0
    for i in range(0, len(segments), 2):
        if i + 1 >= len(segments):
            break
        
        words = segments[i]
        emoji = segments[i + 1]
        
        # Calculate values
        word_sum = calculate_ascii_sum(words)
        emoji_value = get_emoji_value(emoji)
        num_to_encode = word_sum + emoji_value
        initial_num = num_to_encode // 10
        original_char = chr(initial_num)
        
        print(f"\n--- Character {char_index + 1}: '{original_char}' ---")
        print(f"  ASCII value: {initial_num}")
        print(f"  NumToEncode: {initial_num} × {ASCII_MULTIPLIER} = {num_to_encode}")
        print(f"  Context: '{context}'")
        print(f"  Generated words: '{words}'")
        print(f"  Words ASCII sum: {word_sum}")
        print(f"  Leftover: {num_to_encode} - {word_sum} = {emoji_value}")
        print(f"  Emoji: {emoji} (value: {emoji_value})")
        print(f"  Segment: '{words}{emoji}'")
        
        context = f"{context} {words}".strip()
        char_index += 1
    
    print("\n" + "=" * 60)
    print("FULL ENCODED STORY:")
    print("=" * 60)
    print(encoded)
    print()
    
    # Try with LLM if available
    print("=" * 60)
    print("ATTEMPTING LLM MODE (if API configured)...")
    print("=" * 60)
    try:
        encoded_llm = encode(text, use_llm=True)
        print(f"Encoded story (LLM): {encoded_llm}\n")
        decoded_llm = decode(encoded_llm)
        print(f"Decoded text: {decoded_llm}\n")
        print(f"Match: {text == decoded_llm}\n")
    except Exception as e:
        print(f"LLM mode not available: {str(e)}")
        print("(This is expected if ANTHROPIC_API_KEY is not set)\n")


def demo_custom_text():
    """Demo with custom text input."""
    print("=" * 60)
    print("CUSTOM TEXT DEMO")
    print("=" * 60)
    
    custom_text = input("Enter text to encode (or press Enter for default 'Hello'): ").strip()
    if not custom_text:
        custom_text = "Hello"
    
    print(f"\nOriginal text: {custom_text}\n")
    
    # Encode
    encoded = encode(custom_text, use_llm=False)
    print(f"Encoded story: {encoded}\n")
    
    # Decode
    decoded = decode(encoded)
    print(f"Decoded text: {decoded}\n")
    print(f"Match: {custom_text == decoded}\n")


if __name__ == "__main__":
    demo_encoding()
    print("\n")
    # Uncomment to try custom text
    # demo_custom_text()

