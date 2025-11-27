from encoder_decoder import encode, decode

text = '''{
  "name": "Tyrion Lannister",
  "age": 24,
  "tldr": "Drinks and knows things"
}'''

print("Starting encoding...")
print(f"Text length: {len(text)} characters\n")

try:
    # Use mock mode for now (works without API key)
    # Set use_llm=True if you have GEMINI_API_KEY set and google-generativeai installed
    encoded = encode(text, use_llm=False)
    print("="*60)
    print("ENCODED STORY:")
    print("="*60)
    print(encoded)
    print("\n" + "="*60)
    
    decoded = decode(encoded)
    print("DECODED TEXT:")
    print("="*60)
    print(decoded)
    print("\n" + "="*60)
    print(f"Match: {text == decoded}")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()