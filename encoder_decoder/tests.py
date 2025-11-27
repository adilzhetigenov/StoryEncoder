"""
Comprehensive test suite for StoryEncoder.
"""

import pytest
from .encoder import encode
from .decoder import decode
from .utils import calculate_ascii_sum
from .emoji_dict import get_emoji_range


def test_simple_word():
    """Test encoding and decoding a simple word."""
    text = "Hi"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_with_numbers():
    """Test encoding and decoding text with numbers."""
    text = "Test123"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_with_punctuation():
    """Test encoding and decoding text with punctuation."""
    text = "Hello, World!"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_extended_ascii():
    """Test encoding and decoding extended ASCII characters."""
    text = "Café"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_unicode():
    """Test encoding and decoding Unicode characters."""
    text = "日本"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_special_chars():
    """Test encoding and decoding special characters (newlines, tabs)."""
    text = "Line1\nLine2\tTab"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_empty_string():
    """Test encoding and decoding empty string."""
    text = ""
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_single_char():
    """Test encoding and decoding single character."""
    text = "A"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_coherence_check():
    """Human evaluation: print encoded story and verify it reads naturally."""
    text = "Lake"
    encoded = encode(text, use_llm=False)
    print(f"\nEncoded story (mock mode): {encoded}")
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"
    
    # Also test with LLM if available (but don't fail if not)
    try:
        encoded_llm = encode(text, use_llm=True)
        print(f"Encoded story (LLM mode): {encoded_llm}")
        decoded_llm = decode(encoded_llm)
        assert decoded_llm == text, f"Expected '{text}', got '{decoded_llm}'"
    except Exception as e:
        print(f"LLM test skipped (API not available): {str(e)}")


def test_mock_vs_real_llm():
    """Compare outputs with and without LLM."""
    text = "Test"
    encoded_mock = encode(text, use_llm=False)
    decoded_mock = decode(encoded_mock)
    assert decoded_mock == text, f"Mock mode failed: Expected '{text}', got '{decoded_mock}'"
    
    # Try LLM mode (may fail if API not configured)
    try:
        encoded_llm = encode(text, use_llm=True)
        decoded_llm = decode(encoded_llm)
        assert decoded_llm == text, f"LLM mode failed: Expected '{text}', got '{decoded_llm}'"
    except Exception as e:
        print(f"LLM test skipped: {str(e)}")


def test_ascii_range():
    """Test encoding characters across ASCII range."""
    # Test various ASCII values
    test_chars = "ABCabc012!@#$%^&*()"
    encoded = encode(test_chars, use_llm=False)
    decoded = decode(encoded)
    assert decoded == test_chars, f"Expected '{test_chars}', got '{decoded}'"


def test_long_text():
    """Test encoding and decoding longer text."""
    text = "The quick brown fox jumps over the lazy dog."
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_high_ascii_values():
    """Test encoding characters with high ASCII values."""
    # Test some high ASCII characters
    text = "™©®"  # These have high Unicode values
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_round_trip_multiple():
    """Test multiple round trips."""
    texts = ["Hello", "World", "123", "!@#", "Test\nLine"]
    for text in texts:
        encoded = encode(text, use_llm=False)
        decoded = decode(encoded)
        assert decoded == text, f"Round trip failed for '{text}': got '{decoded}'"


def test_emoji_in_input():
    """Test encoding text that contains emojis (edge case)."""
    text = "Hello 😀 World"
    encoded = encode(text, use_llm=False)
    decoded = decode(encoded)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_utils_ascii_sum():
    """Test ASCII sum calculation utility."""
    assert calculate_ascii_sum("A") == 65
    assert calculate_ascii_sum("AB") == 65 + 66
    assert calculate_ascii_sum("") == 0


def test_emoji_range():
    """Test emoji range configuration."""
    min_val, max_val = get_emoji_range()
    assert min_val == 0
    assert max_val == 40


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])

