"""
Example demonstrations of Positional Encoder.
"""

from .encoder import encode
from .decoder import decode
from .key_manager import KeyManager


def demo_detailed():
    """
    Demonstrate encoding "Lake" with key "223"
    Show step-by-step process
    """
    print("=" * 60)
    print("POSITIONAL ENCODING DEMONSTRATION")
    print("=" * 60)
    
    key = "223"
    text = "Lake"
    
    print(f"\nOriginal Text: '{text}'")
    print(f"Key: '{key}'")
    print(f"\nKey positions (0-based): {[int(d)-1 for d in key]}")
    print("\n" + "-" * 60)
    
    # Manual step-by-step
    print("\nENCODING PROCESS:\n")
    
    km = KeyManager(key)
    
    print("Character 'L' (index 0):")
    pos = km.get_position(0)
    print(f"  - Key digit: {km.get_key_digit(0)} → Position {pos} (0-based)")
    print(f"  - Need word where word[{pos}] = 'L'")
    print("  - LLM generates: 'Blue'")
    print(f"  - Validation: 'Blue'[{pos}] = 'l' ✓")
    print("  - Context updated: 'Blue'")
    
    print("\nCharacter 'a' (index 1):")
    pos = km.get_position(1)
    print(f"  - Key digit: {km.get_key_digit(1)} → Position {pos} (0-based)")
    print(f"  - Need word where word[{pos}] = 'a'")
    print("  - Context: 'Blue'")
    print("  - LLM generates: 'path'")
    print(f"  - Validation: 'path'[{pos}] = 'a' ✓")
    print("  - Context updated: 'Blue path'")
    
    print("\nCharacter 'k' (index 2):")
    pos = km.get_position(2)
    print(f"  - Key digit: {km.get_key_digit(2)} → Position {pos} (0-based)")
    print(f"  - Need word where word[{pos}] = 'k'")
    print("  - Context: 'Blue path'")
    print("  - LLM generates: 'makes'")
    print(f"  - Validation: 'makes'[{pos}] = 'k' ✓")
    print("  - Context updated: 'Blue path makes'")
    
    print("\nCharacter 'e' (index 3):")
    pos = km.get_position(3)
    print(f"  - Key digit: {km.get_key_digit(3)} (cycled) → Position {pos} (0-based)")
    print(f"  - Need word where word[{pos}] = 'e'")
    print("  - Context: 'Blue path makes'")
    print("  - LLM generates: 'sense'")
    print(f"  - Validation: 'sense'[{pos}] = 'e' ✓")
    print("  - Context updated: 'Blue path makes sense'")
    
    print("\n" + "-" * 60)
    
    # Actual encoding
    print("\nACTUAL ENCODING (using dictionary fallback):")
    encoded = encode(text, key, use_llm=False)
    print(f"ENCODED STORY: '{encoded}'")
    
    print("\n" + "-" * 60)
    print("\nDECODING PROCESS:\n")
    
    words = encoded.split()
    for i, word in enumerate(words):
        pos = km.get_position(i)
        char = word[pos]
        print(f"Word {i}: '{word}' → position {pos} → '{char}'")
    
    decoded = decode(encoded, key)
    print(f"\nDECODED TEXT: '{decoded}'")
    
    print("\n" + "=" * 60)
    print(f"SUCCESS: Original == Decoded? {text == decoded}")
    print("=" * 60)


def demo_multiple_examples():
    """Test various text examples"""
    examples = [
        ("Hello", "12345"),
        ("AI is amazing", "234"),
        ("Test123!", "999"),
        ("Short", "11111"),
    ]
    
    print("\n\nMULTIPLE EXAMPLES:\n")
    for text, key in examples:
        try:
            encoded = encode(text, key, use_llm=False)
            decoded = decode(encoded, key)
            match = "✓" if text == decoded else "✗"
            
            print(f"Text: '{text}'")
            print(f"Key: '{key}'")
            print(f"Encoded: '{encoded}'")
            print(f"Decoded: '{decoded}' {match}")
            print("-" * 40)
        except Exception as e:
            print(f"Error with text '{text}', key '{key}': {e}")
            print("-" * 40)


def demo_with_llm():
    """Demonstrate encoding with LLM (if API key available)"""
    print("\n\n" + "=" * 60)
    print("LLM MODE DEMONSTRATION")
    print("=" * 60)
    
    key = "223"
    text = "Lake"
    
    print(f"\nOriginal Text: '{text}'")
    print(f"Key: '{key}'")
    
    try:
        print("\nEncoding with LLM (this may take a moment)...")
        encoded = encode(text, key, use_llm=True)
        print(f"ENCODED STORY: '{encoded}'")
        
        decoded = decode(encoded, key)
        print(f"DECODED TEXT: '{decoded}'")
        
        match = "✓" if text == decoded else "✗"
        print(f"\nSUCCESS: Original == Decoded? {match}")
        
        if text == decoded:
            print("\nNote: The encoded story should read more naturally than dictionary mode.")
    except Exception as e:
        print(f"\nLLM mode not available: {e}")
        print("(This is expected if ANTHROPIC_API_KEY is not set)")


def demo_key_cycling():
    """Demonstrate key cycling for longer texts"""
    print("\n\n" + "=" * 60)
    print("KEY CYCLING DEMONSTRATION")
    print("=" * 60)
    
    key = "12"
    text = "Hello"  # 5 characters, key has 2 digits
    
    print(f"\nKey: '{key}' (2 digits)")
    print(f"Text: '{text}' (5 characters)")
    print("\nKey will cycle: 1, 2, 1, 2, 1")
    
    km = KeyManager(key)
    print("\nPositions for each character:")
    for i, char in enumerate(text):
        pos = km.get_position(i)
        key_digit = km.get_key_digit(i)
        print(f"  Character '{char}' (index {i}): key digit {key_digit} → position {pos}")
    
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    
    print(f"\nEncoded: '{encoded}'")
    print(f"Decoded: '{decoded}'")
    print(f"Match: {'✓' if text == decoded else '✗'}")


if __name__ == "__main__":
    demo_detailed()
    demo_multiple_examples()
    demo_key_cycling()
    demo_with_llm()

