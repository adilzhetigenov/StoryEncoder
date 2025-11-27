# Positional Encoder

A novel text encoding system that transforms any input text into **semantically coherent, meaningful stories** using a numeric key for positional encoding. Each character in the original text is hidden at a specific position within generated words, where the position is determined by the key. The encoded output reads like natural narrative, and the system is fully reversible with the correct key.

## Features

- **Key-Based Positional Encoding**: Each character is placed at a specific position in a word based on the numeric key
- **Semantic Coherence**: Uses LLM (Claude) to generate natural, story-like encoded text
- **Fully Reversible**: Perfect roundtrip encoding/decoding with the correct key
- **Handles All Characters**: Supports ASCII, Unicode, spaces, punctuation, and special characters
- **Dictionary Fallback**: Works without API key using dictionary lookup
- **Comprehensive Testing**: Full test suite with edge cases

## Algorithm Overview

### Encoding Principle

For original text character at index `i` (0-based), place it at position `n` in the `i`th word, where `n` is the `i`th digit from the key (cycling if needed).

**Key cycling**: If key is "223" and text has 5 characters, use key digits: 2, 2, 3, 2, 2 (repeat from start)

### Example: Key="223", Text="Lake"

1. **Character 'L' (index 0)**:
   - Key digit: `key[0] = 2` → Position 1 (0-based)
   - Generate word where `word[1] = 'L'`
   - LLM generates: "Blue" → B**L**ue

2. **Character 'a' (index 1)**:
   - Key digit: `key[1] = 2` → Position 1 (0-based)
   - Generate word where `word[1] = 'a'`
   - LLM generates: "path" → p**a**th

3. **Character 'k' (index 2)**:
   - Key digit: `key[2] = 3` → Position 2 (0-based)
   - Generate word where `word[2] = 'k'`
   - LLM generates: "makes" → ma**k**es

4. **Character 'e' (index 3)**:
   - Key digit: `key[0] = 2` (cycle back) → Position 1 (0-based)
   - Generate word where `word[1] = 'e'`
   - LLM generates: "seem" → s**e**em

**Encoded output**: "Blue path makes seem"

### Decoding Process

1. Split encoded text into words
2. For each word at index `i`:
   - Get key digit: `n = key[i % len(key)]`
   - Extract character: `original_char = word[n - 1]` (convert to 0-based)
   - Append to decoded text
3. Return concatenated characters

## Installation

1. **Clone or navigate to the project directory**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API key** (optional, for LLM mode):
   ```bash
   echo "ANTHROPIC_API_KEY=your_api_key_here" > .env
   ```
   
   Or set the environment variable:
   ```bash
   export ANTHROPIC_API_KEY=your_api_key_here
   ```

## Usage

### Basic Usage

```python
from positional_encoder import encode, decode

# Encode text
key = "223"
text = "Lake"
encoded = encode(text, key, use_llm=True)
print(f"Encoded: {encoded}")  # "Blue path makes seem"

# Decode text
decoded = decode(encoded, key)
print(f"Decoded: {decoded}")  # "Lake"
```

### Dictionary Mode (No API Key Required)

```python
# Works without API key using dictionary lookup
encoded = encode(text, key, use_llm=False)
decoded = decode(encoded, key)
assert decoded == text
```

### Running Examples

```bash
# Run detailed walkthrough
python -m positional_encoder.example

# Run tests
pytest positional_encoder/tests.py -v
```

## Key Format

- Keys must contain **only digits 1-9** (no 0)
- Keys can be any length (e.g., "223", "12345", "999")
- Keys cycle automatically for texts longer than the key length

**Invalid keys**:
- `"0123"` - contains 0
- `"abc"` - non-numeric
- `""` - empty

## File Structure

```
positional_encoder/
├── __init__.py           # Package exports
├── config.py             # Configuration settings
├── key_manager.py         # Key validation and cycling logic
├── llm_integration.py     # LLM API calls for word generation
├── encoder.py             # Encoding logic
├── decoder.py             # Decoding logic
├── utils.py               # Helper functions
├── tests.py               # Comprehensive test suite
├── example.py             # Demo with examples
└── requirements.txt       # Dependencies
```

## Configuration

Edit `config.py` to customize:

- `ANTHROPIC_API_KEY`: Claude API key (from environment)
- `LLM_MODEL`: Claude model to use (default: "claude-sonnet-4-20250514")
- `MOCK_MODE`: Use dictionary instead of LLM (default: False)
- `CASE_SENSITIVE`: Whether 'A' and 'a' are treated differently (default: False)
- `MAX_WORD_LENGTH`: Maximum word length (default: 20)
- `CONTEXT_WINDOW_SIZE`: Full context window size (default: 500 words)

## Special Character Handling

- **Spaces**: Preserved as word boundaries
- **Newlines**: Preserved as paragraph breaks
- **Punctuation**: Encoded within words
- **Numbers**: Encoded as digits within words
- **Unicode**: Fully supported

## Testing

Run the comprehensive test suite:

```bash
pytest positional_encoder/tests.py -v
```

Tests cover:
- Basic encoding/decoding
- Key cycling
- Special characters
- Spaces and newlines
- Edge cases (empty string, single char, etc.)
- Unicode support
- High position numbers
- Invalid key handling

## Examples

### Example 1: Simple Text

```python
key = "223"
text = "Lake"
encoded = encode(text, key, use_llm=False)
# Result: "Blue path makes seem" (or similar)
decoded = decode(encoded, key)
# Result: "Lake" ✓
```

### Example 2: Multi-word Text

```python
key = "234"
text = "Hello World"
encoded = encode(text, key, use_llm=False)
decoded = decode(encoded, key)
assert decoded == text  # ✓
```

### Example 3: Text with Newlines

```python
key = "123"
text = "Line 1\nLine 2"
encoded = encode(text, key, use_llm=False)
decoded = decode(encoded, key)
assert decoded == text  # ✓
```

### Example 4: Key Cycling

```python
key = "12"  # 2 digits
text = "Hello"  # 5 characters
# Key cycles: 1, 2, 1, 2, 1
encoded = encode(text, key, use_llm=False)
decoded = decode(encoded, key)
assert decoded == text  # ✓
```

## Error Handling

The system raises specific exceptions:

- `InvalidKeyError`: Invalid key format
- `EncodingError`: Encoding failed (e.g., can't generate word)
- `DecodingError`: Decoding failed (e.g., word too short)
- `LLMError`: LLM API call failed

## Performance

- **Dictionary mode**: Very fast, suitable for testing
- **LLM mode**: Slower (API calls), but generates more coherent stories
- Progress bars shown for long texts (configurable)

## Limitations

1. **Case Sensitivity**: By default, case-insensitive (configurable)
2. **Word Length**: Very high position numbers (8-9) require long words
3. **API Dependency**: LLM mode requires valid API key and internet connection
4. **Coherence**: Dictionary mode produces less coherent stories than LLM mode

## Contributing

This is a complete implementation following the specification. Key features:

- ✅ Key validation and cycling
- ✅ Positional encoding algorithm
- ✅ LLM integration with Claude API
- ✅ Dictionary fallback mode
- ✅ Comprehensive test suite
- ✅ Detailed examples and documentation

## License

Same as parent project.

## Acknowledgments

Built following the positional encoding specification for key-based text transformation.

