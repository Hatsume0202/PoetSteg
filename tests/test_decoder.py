"""Tests for the PoetSteg decoder module.

Covers roundtrip encode-decode for basic, empty, Unicode, and emoji
messages; error handling for corrupted, truncated, and CRC-mismatched
data; and per-channel bit-extraction correctness.
"""

import unittest

from poetsteg.encoder import encode
from poetsteg.decoder import decode
from poetsteg.decoder import (
    _extract_trailing_ws,
    _extract_variable_case,
    _extract_operator_spacing,
    _extract_quote_style,
    _extract_comment_indent,
    _extract_blank_lines,
    _find_comment_base_indent,
    _concat_channels,
)
from poetsteg.poem_generator import get_poem_template, list_themes


# ---------------------------------------------------------------------------
# Helpers for tampering / corruption
# ---------------------------------------------------------------------------

def _tamper_trailing_whitespace(code: str, line_index: int,
                                new_spaces: int) -> str:
    """Change the trailing whitespace on a specific non-blank line."""
    lines = code.split("\n")
    non_blank_indices = [i for i, ln in enumerate(lines) if ln.strip() != ""]
    if line_index >= len(non_blank_indices):
        raise IndexError("Not enough non-blank lines to tamper")
    idx = non_blank_indices[line_index]
    stripped = lines[idx].rstrip(" ")
    lines[idx] = stripped + " " * new_spaces
    return "\n".join(lines)


def _corrupt_comment_text(code: str) -> str:
    """Replace the first comment character with 'Z' to shift bits."""
    lines = code.split("\n")
    for i, ln in enumerate(lines):
        stripped = ln.lstrip()
        if stripped.startswith("#"):
            # Keep indentation, change comment prefix
            indent = ln[: len(ln) - len(stripped)]
            lines[i] = indent + "# Z" + stripped[2:]  # change first char
            break
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Test suite
# ---------------------------------------------------------------------------


class TestDecoder(unittest.TestCase):
    """Tests for poetsteg.decoder module."""

    # -- Roundtrip tests ----------------------------------------------------

    def test_decode_roundtrip_basic(self):
        """Encode then decode a basic ASCII message."""
        template = get_poem_template("moonlight")
        messages = ["Hello", "test", "A"]
        for msg in messages:
            with self.subTest(message=msg):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    def test_decode_empty_message(self):
        """Roundtrip an empty string."""
        template = get_poem_template("moonlight")
        encoded = encode("", template)
        decoded = decode(encoded)
        self.assertEqual(decoded, "")

    def test_decode_chinese(self):
        """Roundtrip Chinese (multi-byte UTF-8) text."""
        template = get_poem_template("moonlight")
        msg = "好"  # single Chinese character, 3 bytes
        encoded = encode(msg, template)
        decoded = decode(encoded)
        self.assertEqual(decoded, msg)

    def test_decode_emoji(self):
        """Roundtrip emoji characters."""
        template = get_poem_template("moonlight")
        msg = "\U0001f600"  # 😀 single emoji, 4 bytes
        encoded = encode(msg, template)
        decoded = decode(encoded)
        self.assertEqual(decoded, msg)

    def test_decode_special_characters(self):
        """Roundtrip special characters (newlines, tabs, escapes)."""
        template = get_poem_template("moonlight")
        for msg in ["b\\s", "q\"t", "t\tc", "a\nb"]:
            with self.subTest(message=msg):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    # -- Error handling ------------------------------------------------------

    def test_decode_corrupted_data_raises(self):
        """Corrupted trailing whitespace should raise ValueError."""
        template = get_poem_template("moonlight")
        encoded = encode("bad", template)
        # Tamper with trailing whitespace on the first non-blank line.
        corrupted = _tamper_trailing_whitespace(encoded, 0, 3)
        with self.assertRaises(ValueError):
            decode(corrupted)

    def test_decode_truncated_data_raises(self):
        """Truncated code (too few lines) should raise ValueError."""
        template = get_poem_template("moonlight")
        # Encode a message large enough that truncation breaks the packet.
        encoded = encode("key", template)
        lines = encoded.split("\n")
        # Keep only the first few lines -- far less than needed for the packet.
        truncated = "\n".join(lines[:5])
        with self.assertRaises(ValueError):
            decode(truncated)

    def test_decode_crc_mismatch(self):
        """Tampering with encoded bits should cause a CRC mismatch."""
        template = get_poem_template("moonlight")
        encoded = encode("sec", template)
        # Change trailing whitespace on line 2 (different from line 0 to
        # avoid collisions with the corruption test).
        tampered = _tamper_trailing_whitespace(encoded, 2, 3)
        # Not guaranteed to always fail (1/4 chance the new 2-bit value
        # happens to match) but overwhelmingly likely for a multi-byte msg.
        with self.assertRaises(ValueError):
            decode(tampered)

    def test_decode_comment_text_change_still_decodes(self):
        """Changing comment text (not indent/whitespace) does not affect bits.

        The payload bits are stored in trailing whitespace, variable case,
        operator spacing, blank lines, quote style, and comment indent --
        not in the actual comment text.  So changing comment text should
        still decode successfully.
        """
        template = get_poem_template("moonlight")
        msg = "safe"
        encoded = encode(msg, template)
        modified = _corrupt_comment_text(encoded)
        decoded = decode(modified)
        self.assertEqual(decoded, msg)

    # -- Channel extraction --------------------------------------------------

    def test_decode_channel_0_trailing_ws_extraction(self):
        """_extract_trailing_ws maps 0-3 spaces to 2-bit values."""
        self.assertEqual(_extract_trailing_ws("hello"), (0, 0))
        self.assertEqual(_extract_trailing_ws("hello "), (0, 1))
        self.assertEqual(_extract_trailing_ws("hello  "), (1, 0))
        self.assertEqual(_extract_trailing_ws("hello   "), (1, 1))
        # Clamped: > 3 spaces → treated as 3.
        self.assertEqual(_extract_trailing_ws("hello    "), (1, 1))

    def test_decode_channel_1_variable_case_extraction(self):
        """_extract_variable_case returns 0 for camelCase, 1 for snake_case."""
        self.assertEqual(_extract_variable_case("result = 1"), 0)
        self.assertEqual(_extract_variable_case("shadowDepth = 0"), 0)
        self.assertEqual(_extract_variable_case("shadow_depth = 0"), 1)
        # Single-word (all lowercase) → treated as camelCase (0).
        self.assertEqual(_extract_variable_case("quiet = True"), 0)
        # Non-assignment lines return None.
        self.assertIsNone(_extract_variable_case("while True:"))
        self.assertIsNone(_extract_variable_case("# comment"))

    def test_decode_channel_2_operator_spacing_extraction(self):
        """_extract_operator_spacing returns 0 (spaces) or 1 (no spaces)."""
        self.assertEqual(_extract_operator_spacing("x = 5"), 0)
        self.assertEqual(_extract_operator_spacing("x=5"), 1)
        self.assertEqual(_extract_operator_spacing("if x > 3:"), 0)
        self.assertEqual(_extract_operator_spacing("if x>3:"), 1)
        # No operator line returns None.
        self.assertIsNone(_extract_operator_spacing("print(42)"))

    def test_decode_channel_4_quote_style_extraction(self):
        """_extract_quote_style returns 0 (single) or 1 (double)."""
        self.assertEqual(_extract_quote_style("x = 'hello'"), 0)
        self.assertEqual(_extract_quote_style('x = "hello"'), 1)
        # No string assignment.
        self.assertIsNone(_extract_quote_style("x = 5"))

    def test_decode_channel_5_comment_indent_extraction(self):
        """_extract_comment_indent returns 0 (base) or 1 (base+4)."""
        self.assertEqual(_extract_comment_indent("# comment", 0), 0)
        self.assertEqual(_extract_comment_indent("    # comment", 0), 1)
        self.assertEqual(_extract_comment_indent("        # comment", 4), 1)
        # Not a comment.
        self.assertIsNone(_extract_comment_indent("x = 1", 0))
        # Mismatched indent.
        self.assertIsNone(_extract_comment_indent("  # comment", 0))

    def test_decode_comment_base_indent(self):
        """_find_comment_base_indent finds minimum comment indentation."""
        lines = ["# top", "    # inner", "        # deep", "# also top"]
        self.assertEqual(_find_comment_base_indent(lines), 0)

        lines2 = ["    # a", "        # b", "    # c"]
        self.assertEqual(_find_comment_base_indent(lines2), 4)

        # No comments -> 0.
        self.assertEqual(_find_comment_base_indent(["x = 1", "y = 2"]), 0)

    def test_decode_blank_line_extraction(self):
        """_extract_blank_lines: 1 blank = 0, 2 blanks = 1."""
        # Single blank line -> [0].
        self.assertEqual(_extract_blank_lines(["code", "", "more"]), [0])
        # Two blank lines -> [1].
        self.assertEqual(_extract_blank_lines(["code", "", "", "more"]), [1])
        # Three blanks -> [1, 0].
        self.assertEqual(_extract_blank_lines(["code", "", "", "", "more"]),
                         [1, 0])
        # Four blanks -> [1, 1].
        self.assertEqual(
            _extract_blank_lines(["code", "", "", "", "", "more"]), [1, 1])
        # No blanks -> [].
        self.assertEqual(_extract_blank_lines(["a", "b", "c"]), [])

    def test_decode_concat_channels(self):
        """Concatenation reassembles bits from 6 channels in order."""
        ch = [[1, 0], [1], [0, 1], [], [1], [0, 0]]
        result = _concat_channels(ch)
        self.assertEqual(result, [1, 0, 1, 0, 1, 1, 0, 0])

    # -- Roundtrip with all themes -------------------------------------------

    def test_decode_all_themes_roundtrip(self):
        """Roundtrip a message through every available theme."""
        msg = "cat"
        for theme in list_themes():
            with self.subTest(theme=theme):
                template = get_poem_template(theme)
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg,
                                 f"Roundtrip failed for theme '{theme}'")
