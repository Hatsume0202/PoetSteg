"""PoetSteg - Code poetry steganography tool.

Hide secret messages in "code poems" -- runnable Python/JavaScript code
structured as modern poetry using six steganographic channels.
"""

from .encoder import encode
from .decoder import decode
from .poem_generator import generate_poem, get_poem_template, list_themes

__version__ = "1.0.0"
__all__ = ["encode", "decode", "list_themes", "get_poem_template", "generate_poem"]
