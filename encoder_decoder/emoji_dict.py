"""
Emoji dictionary for bidirectional mapping between emoji characters and numeric values.
Dynamically supports range 0-N based on ASCII_MULTIPLIER configuration.

Range justification:
- With larger multipliers (20+), leftovers can exceed 40
- Range expands automatically: max_range = ASCII_MULTIPLIER * 2
- Provides sufficient coverage for encoding scenarios with larger multipliers
"""

# Base emoji set (0-40) - always available
_base_emojis = {
    "😀": 0, "😃": 1, "😄": 2, "😁": 3, "😅": 4,
    "😂": 5, "🤣": 6, "😊": 7, "😇": 8, "🙂": 9,
    "🙃": 10, "😉": 11, "😌": 12, "😍": 13, "🥰": 14,
    "😘": 15, "😗": 16, "😙": 17, "😚": 18, "😋": 19,
    "😛": 20, "😝": 21, "😜": 22, "🤪": 23, "🤨": 24,
    "🧐": 25, "🤓": 26, "😎": 27, "🤩": 28, "🥳": 29,
    "😏": 30, "😒": 31, "😞": 32, "😔": 33, "😟": 34,
    "😕": 35, "🙁": 36, "😣": 37, "😖": 38, "😫": 39,
    "😩": 40
}

# Extended emoji set (41-200) for larger multipliers
_extended_emojis = {
    "😤": 41, "😮": 42, "😯": 43, "😲": 44, "😳": 45,
    "🥺": 46, "😦": 47, "😧": 48, "😨": 49, "😰": 50,
    "😥": 51, "😢": 52, "😭": 53, "😱": 54, "😖": 55,
    "😵": 56, "😶": 57, "😮‍💨": 58, "😯": 59, "😴": 60,
    "🤤": 61, "😪": 62, "😫": 63, "🥱": 64, "😴": 65,
    "😷": 66, "🤒": 67, "🤕": 68, "🤢": 69, "🤮": 70,
    "🤧": 71, "🥵": 72, "🥶": 73, "😵‍💫": 74, "🤯": 75,
    "🤠": 76, "🥳": 77, "🥸": 78, "😎": 79, "🤓": 80,
    "🧐": 81, "😕": 82, "😟": 83, "🙁": 84, "☹️": 85,
    "😮": 86, "😯": 87, "😲": 88, "😳": 89, "🥺": 90,
    "😦": 91, "😧": 92, "😨": 93, "😰": 94, "😥": 95,
    "😢": 96, "😭": 97, "😱": 98, "😖": 99, "😵": 100,
    "👋": 101, "🤚": 102, "🖐": 103, "✋": 104, "🖖": 105,
    "👌": 106, "🤌": 107, "🤏": 108, "✌️": 109, "🤞": 110,
    "🤟": 111, "🤘": 112, "🤙": 113, "👈": 114, "👉": 115,
    "👆": 116, "🖕": 117, "👇": 118, "☝️": 119, "👍": 120,
    "👎": 121, "✊": 122, "👊": 123, "🤛": 124, "🤜": 125,
    "👏": 126, "🙌": 127, "👐": 128, "🤲": 129, "🤝": 130,
    "🙏": 131, "✍️": 132, "💪": 133, "🦾": 134, "🦿": 135,
    "🦵": 136, "🦶": 137, "👂": 138, "🦻": 139, "👃": 140,
    "🧠": 141, "🫀": 142, "🫁": 143, "🦷": 144, "🦴": 145,
    "👀": 146, "👁": 147, "👅": 148, "👄": 149, "💋": 150,
    "🩸": 151, "💧": 152, "💦": 153, "💨": 154, "🫧": 155,
    "⚡": 156, "🔥": 157, "🌊": 158, "☄️": 159, "💫": 160,
    "⭐": 161, "🌟": 162, "✨": 163, "💥": 164, "💢": 165,
    "💯": 166, "💬": 167, "👤": 168, "👥": 169, "🗣": 170,
    "👶": 171, "🧒": 172, "👦": 173, "👧": 174, "🧑": 175,
    "👱": 176, "👨": 177, "🧔": 178, "👩": 179, "🧓": 180,
    "👴": 181, "👵": 182, "🙍": 183, "🙎": 184, "🙅": 185,
    "🙆": 186, "💁": 187, "🙋": 188, "🧏": 189, "🙇": 190,
    "🤦": 191, "🤷": 192, "👮": 193, "🕵": 194, "💂": 195,
    "🥷": 196, "👷": 197, "🤴": 198, "👸": 199, "👳": 200,
}

def _build_emoji_dict():
    """Build emoji dictionary based on configured range."""
    from .config import EMOJI_RANGE
    min_val, max_val = EMOJI_RANGE
    
    # Build value -> emoji mapping first (easier to ensure all values are covered)
    value_to_emoji_map = {}
    
    # Add base emojis (0-40) - priority, these are the core set
    for emoji, val in _base_emojis.items():
        if min_val <= val <= max_val:
            value_to_emoji_map[val] = emoji
    
    # Add extended emojis (41-200) - only if value not already taken
    if max_val > 40:
        for emoji, val in _extended_emojis.items():
            if 41 <= val <= max_val and val not in value_to_emoji_map:
                value_to_emoji_map[val] = emoji
    
    # Fill any gaps in range 0-max_val using available emojis
    all_emojis = list(_base_emojis.items()) + list(_extended_emojis.items())
    for val in range(min_val, max_val + 1):
        if val not in value_to_emoji_map:
            # Use modulo to pick an emoji (ensures we always have something)
            emoji, _ = all_emojis[val % len(all_emojis)]
            value_to_emoji_map[val] = emoji
    
    # Convert to emoji -> value format (for backward compatibility)
    # Note: if same emoji maps to multiple values, we keep the first one
    emoji_to_val = {}
    for val, emoji in value_to_emoji_map.items():
        if emoji not in emoji_to_val:  # Keep first occurrence
            emoji_to_val[emoji] = val
    
    return emoji_to_val

# Build the dictionary dynamically
emoji_to_value = _build_emoji_dict()

# Value to emoji mapping (reverse lookup)
value_to_emoji = {value: emoji for emoji, value in emoji_to_value.items()}

# Validation functions
def get_emoji_value(emoji: str) -> int:
    """Get numeric value for an emoji character."""
    from .config import EMOJI_RANGE
    min_val, max_val = EMOJI_RANGE
    if emoji not in emoji_to_value:
        raise ValueError(f"Emoji '{emoji}' not found in dictionary. Supported range: {min_val}-{max_val}")
    return emoji_to_value[emoji]

def get_emoji_for_value(value: int) -> str:
    """Get emoji character for a numeric value."""
    from .config import EMOJI_RANGE
    min_val, max_val = EMOJI_RANGE
    
    # Rebuild dictionary if range changed
    current_max = EMOJI_RANGE[1]
    if not hasattr(get_emoji_for_value, '_last_max') or get_emoji_for_value._last_max != current_max:
        global emoji_to_value, value_to_emoji
        emoji_to_value = _build_emoji_dict()
        value_to_emoji = {value: emoji for emoji, value in emoji_to_value.items()}
        get_emoji_for_value._last_max = current_max
    
    if value not in value_to_emoji:
        raise ValueError(f"Value {value} not in emoji range. Supported range: {min_val}-{max_val}")
    return value_to_emoji[value]

def is_valid_emoji_value(value: int) -> bool:
    """Check if a value is within the supported emoji range."""
    from .config import EMOJI_RANGE
    min_val, max_val = EMOJI_RANGE
    return min_val <= value <= max_val

def get_emoji_range() -> tuple:
    """Get the supported emoji value range."""
    from .config import EMOJI_RANGE
    return EMOJI_RANGE

