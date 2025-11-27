
"""
StoryEncoder: A novel text encoding system that transforms text into
semantically coherent stories using ASCII arithmetic, LLM-generated contextual
words, and emoji balancers.
"""

from .encoder import encode
from .decoder import decode

__version__ = "1.0.0"
__all__ = ["encode", "decode"]

