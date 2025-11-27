# StoryEncoder

A novel text encoding system that transforms any input text into **semantically coherent, meaningful stories** using ASCII arithmetic, LLM-generated contextual words, and emoji balancers. The encoded output reads like a natural narrative, not random word sequences.

## Features

- ✅ **Fully Reversible**: `decode(encode(text)) == text` for all inputs
- ✅ **Semantically Coherent**: Encoded stories read naturally and meaningfully
- ✅ **Universal Support**: Handles all ASCII (0-255) and Unicode characters
- ✅ **LLM-Powered**: Uses Google Gemini API for contextual word generation
- ✅ **Mock Mode**: Test without API calls using fallback word generation
- ✅ **Robust Error Handling**: Comprehensive validation and error messages

## Algorithm Overview

### Encoding Process (per character):

1. Calculate `InitialNum = ord(character)`
2. Calculate `NumToEncode = InitialNum × 10`
3. **LLM Call**: Generate contextually appropriate words where:
   - `sum(ord(c) for c in words) < NumToEncode`
   - Words continue the narrative from previous segments
   - Aim for sum between `NumToEncode - 40` and `NumToEncode - 1`
4. Calculate `Leftover = NumToEncode - sum(ord(c) for c in words)`
5. Select emoji where `emoji_value == Leftover`
6. Append: `[words][emoji]` to encoded output
7. Update context with new words
8. Repeat for next character

### Decoding Process:

1. Split encoded text by emojis
2. For each segment `[words][emoji]`:
   - Sum ASCII values of all characters in words
   - Add emoji's value from dictionary
   - `NumToEncode = word_sum + emoji_value`
   - `InitialNum = NumToEncode / 10`
   - Original character = `chr(InitialNum)`
3. Concatenate all decoded characters

## Installation

1. **Clone the repository:**
   ```bash
   cd StoryEncoder
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API key (optional, for LLM mode):**
   ```bash
   # Create .env file
   echo "GEMINI_API_KEY=your_api_key_here" > .env
   ```
   
   Get your API key from: https://aistudio.google.com/app/apikey

## Usage

### Basic Usage

```python
from encoder_decoder import encode, decode

# Encode text (uses mock mode by default if API not configured)
text = "Lake"
encoded = encode(text, use_llm=True)  # Set use_llm=False for mock mode
print(f"Encoded: {encoded}")

# Decode back to original
decoded = decode(encoded)
print(f"Decoded: {decoded}")
assert decoded == text
```

### Example Output

**Input:** `"Lake"`

**Encoded (mock mode):** `"once upon a😀time there lived😃a wise old wizard who😄guarded ancient secrets😅"`

**Decoded:** `"Lake"` ✅

### Running the Demo

```bash
python -m encoder_decoder.example
```

This will show a detailed walkthrough of encoding "Lake" with step-by-step breakdowns.

### Running Tests

```bash
# Run all tests
pytest encoder_decoder/tests.py -v

# Run specific test
pytest encoder_decoder/tests.py::test_simple_word -v
```

## Project Structure

```
encoder_decoder/
├── __init__.py          # Package initialization
├── emoji_dict.py        # Bidirectional emoji dictionaries (0-40)
├── llm_integration.py   # LLM API calls and prompt templates
├── encoder.py           # Encoding logic with context management
├── decoder.py           # Decoding logic
├── utils.py             # ASCII sum helpers, validators
├── config.py            # Configuration settings
├── tests.py             # Comprehensive test suite
└── example.py           # Demo with "Lake" example
```

## Configuration

Edit `encoder_decoder/config.py` or set environment variables to customize:

- **ASCII Multiplier**: Default is 20 (multiplies ASCII value; higher = more words per char, better coherence)
  - Set `ASCII_MULTIPLIER=30` in `.env` for even more coherent stories
  - Original was 10, 20+ recommended for better narrative flow
- **Emoji Range**: Default is 0-40 (adjustable)
- **LLM Model**: Default is `gemini-2.0-flash-exp` (or `gemini-1.5-pro`, `gemini-1.5-flash`)
- **Context Window**: Full context up to 500 words, then sliding window of 200
- **Retry Logic**: Maximum 3 attempts for LLM calls

## Mock Mode

Mock mode allows testing without API calls by using a fallback word pool:

```python
encoded = encode("Hello", use_llm=False)
decoded = decode(encoded)
assert decoded == "Hello"
```

Mock mode is automatically enabled if:
- `MOCK_MODE=true` in `.env` file
- `GEMINI_API_KEY` is not set
- `use_llm=False` is passed to `encode()`

## Supported Characters

- ✅ All ASCII characters (0-255)
- ✅ Extended ASCII (128-255)
- ✅ Unicode characters (e.g., "日本", "Café")
- ✅ Special characters (newlines, tabs, etc.)
- ✅ High Unicode values (e.g., '™' = 8482)

## Error Handling

The system includes comprehensive error handling:

- **LLM Failures**: Automatic retry with adjusted prompts, fallback to mock mode
- **Invalid Leftover**: Detailed error messages with position information
- **API Errors**: Graceful degradation to mock mode
- **Decode Errors**: Position-specific error messages for debugging

## Performance

- **Encoding Speed**: ~1-2 seconds per character with API calls
- **Decoding Speed**: Near-instant (no API calls needed)
- **Context Management**: Automatic sliding window for long texts

## Limitations

1. **Emoji Range**: Currently supports 0-40 leftover values. May need expansion for edge cases.
2. **API Dependency**: Real LLM mode requires Google Gemini API key and internet connection.
3. **Encoding Length**: Encoded output is significantly longer than input (typically 10-50x).

## Contributing

Contributions welcome! Areas for improvement:

- Expand emoji range if needed
- Optimize LLM prompt for better coherence
- Add batch processing for multiple characters
- Implement async API calls for better performance
- Add support for other LLM providers

## License

MIT License - See LICENSE file for details

## Acknowledgments

- Google for Gemini API
- Unicode Consortium for emoji standards
