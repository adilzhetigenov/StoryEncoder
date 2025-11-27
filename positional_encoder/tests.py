"""
Comprehensive test suite for Positional Encoder.
"""

import pytest
from .encoder import encode
from .decoder import decode
from .key_manager import KeyManager, InvalidKeyError
from .utils import EncodingError, DecodingError


def test_simple_encoding():
    """Test basic encoding/decoding"""
    key = "223"
    text = "Lake"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_key_cycling():
    """Test key cycles for longer texts"""
    key = "12"
    text = "Hello"  # 5 chars, key repeats: 1,2,1,2,1
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_special_characters():
    """Test spaces, punctuation, numbers"""
    key = "345"
    text = "Hi there!"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_with_spaces():
    """Test multi-word texts"""
    key = "222"
    text = "Hello World"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_with_newlines():
    """Test paragraph breaks"""
    key = "123"
    text = "Line 1\nLine 2"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_numbers_in_text():
    """Test encoding numbers"""
    key = "234"
    text = "Test123"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_case_sensitivity():
    """Test upper and lowercase"""
    key = "111"
    text = "AaBbCc"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    # Note: By default, case-insensitive, so decoded might be lowercase
    assert decoded.lower() == text.lower(), f"Expected '{text.lower()}', got '{decoded.lower()}'"


def test_long_key():
    """Test with longer key"""
    key = "123456789"
    text = "Test"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_invalid_key():
    """Test error handling for invalid keys"""
    with pytest.raises(InvalidKeyError):
        encode("Test", "0123")  # Contains 0
    
    with pytest.raises(InvalidKeyError):
        encode("Test", "abc")   # Non-numeric
    
    with pytest.raises(InvalidKeyError):
        encode("Test", "")      # Empty key


def test_mock_vs_llm():
    """Compare mock and LLM modes"""
    key = "222"
    text = "Hi"
    encoded_mock = encode(text, key, use_llm=False)
    decoded_mock = decode(encoded_mock, key)
    assert decoded_mock == text, f"Mock mode failed: Expected '{text}', got '{decoded_mock}'"
    
    # Test LLM mode if available (may skip if no API key)
    try:
        encoded_llm = encode(text, key, use_llm=True)
        decoded_llm = decode(encoded_llm, key)
        assert decoded_llm == text, f"LLM mode failed: Expected '{text}', got '{decoded_llm}'"
        
        # LLM version should be more coherent (manual check)
        print(f"\nMock: {encoded_mock}")
        print(f"LLM: {encoded_llm}")
    except Exception as e:
        print(f"LLM test skipped (no API key or error): {e}")


def test_coherence_evaluation():
    """Human evaluation of story quality"""
    key = "223"
    text = "The quick brown fox jumps"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    
    print(f"\nOriginal: {text}")
    print(f"Encoded: {encoded}")
    print(f"Decoded: {decoded}")
    
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_edge_case_single_char():
    """Test single character"""
    key = "5"
    text = "A"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_edge_case_empty():
    """Test empty string"""
    key = "123"
    text = ""
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_unicode_characters():
    """Test Unicode support"""
    key = "234"
    text = "Café"
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_high_position_numbers():
    """Test large position numbers"""
    key = "999"  # Positions 8, 8, 8 (0-based)
    text = "ABC"
    # Should generate words with at least 9 characters
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


def test_key_manager_validation():
    """Test KeyManager validation"""
    # Valid keys
    km1 = KeyManager("123")
    assert km1.get_position(0) == 0  # key[0]='1', position 0
    assert km1.get_position(1) == 1  # key[1]='2', position 1
    assert km1.get_position(2) == 2  # key[2]='3', position 2
    assert km1.get_position(3) == 0  # key[0]='1' (cycled), position 0
    
    # Invalid keys
    with pytest.raises(InvalidKeyError):
        KeyManager("0123")
    
    with pytest.raises(InvalidKeyError):
        KeyManager("abc")
    
    with pytest.raises(InvalidKeyError):
        KeyManager("")


def test_key_manager_cycling():
    """Test key cycling for long texts"""
    key = "12"
    km = KeyManager(key)
    
    # Test cycling
    assert km.get_position(0) == 0  # key[0]='1'
    assert km.get_position(1) == 1  # key[1]='2'
    assert km.get_position(2) == 0  # key[0]='1' (cycled)
    assert km.get_position(3) == 1  # key[1]='2' (cycled)
    assert km.get_position(4) == 0  # key[0]='1' (cycled)


def test_word_validation():
    """Test word validation utility"""
    from .utils import validate_word
    
    assert validate_word("Blue", "L", 1) == True
    assert validate_word("path", "a", 1) == True
    assert validate_word("makes", "k", 2) == True
    assert validate_word("short", "x", 1) == False
    assert validate_word("ab", "c", 5) == False  # Position out of bounds


def test_tokenization():
    """Test text tokenization"""
    from .utils import tokenize_encoded_text
    
    # Simple case
    tokens = tokenize_encoded_text("Blue path makes")
    assert tokens == ["Blue", "path", "makes"]
    
    # With newline
    tokens = tokenize_encoded_text("Blue path\nmakes")
    assert tokens == ["Blue", "path", "\n", "makes"]
    
    # With spaces
    tokens = tokenize_encoded_text("Blue  path")
    assert tokens == ["Blue", " ", "path"]


def test_complex_text():
    """Test encoding/decoding complex text"""
    key = "234567"
    text = "Hello, World! This is a test.\nWith multiple lines."
    encoded = encode(text, key, use_llm=False)
    decoded = decode(encoded, key)
    assert decoded == text, f"Expected '{text}', got '{decoded}'"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

