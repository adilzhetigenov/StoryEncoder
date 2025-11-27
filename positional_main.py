from positional_encoder import encode, decode
from dotenv import load_dotenv
import os

load_dotenv()

key = os.getenv("KEY")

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
    encoded = encode(text, key=key, use_llm=True)
    print(encoded)
    decoded = decode(encoded, key=key)
    print(decoded)
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()