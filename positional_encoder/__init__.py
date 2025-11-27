"""
Positional Encoder: A text encoding system that transforms text into
semantically coherent stories using key-based positional encoding.
Each character is hidden at a specific position within generated words.
"""

from .encoder import encode
from .decoder import decode

__version__ = "1.0.0"
__all__ = ["encode", "decode"]

