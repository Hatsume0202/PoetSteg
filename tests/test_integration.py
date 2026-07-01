"""End-to-end integration tests for PoetSteg.

Exercises the full pipeline: theme listing, template retrieval, encoding,
decoding, and verification that generated code is valid, executable Python.
"""

import unittest
import sys
import io

from poetsteg import (
    encode,
    decode,
    list_themes,
    get_poem_template,
    generate_poem,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_python_syntax_valid(code: str) -> bool:
    """Check whether *code* can be compiled as Python without syntax errors."""
    try:
        compile(code, "<poem>", "exec")
        return True
    except SyntaxError:
        return False


def _exec_safely(code: str) -> bool:
    """Execute *code* in a sandboxed namespace and return success/failure.

    The standard library is available but __builtins__ is restricted to
    safe builtins (no open, __import__, etc.).
    """
    safe_builtins = {
        "True": True, "False": False, "None": None,
        "print": print, "len": len, "range": range,
        "int": int, "str": str, "float": float, "bool": bool,
        "list": list, "dict": dict, "tuple": tuple, "set": set,
        "abs": abs, "min": min, "max": max, "sum": sum,
        "isinstance": isinstance, "type": type,
        "Exception": Exception, "ValueError": ValueError,
        "TypeError": TypeError,
    }
    namespace = {"__builtins__": safe_builtins}
    try:
        exec(code, namespace)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Test suite
# ---------------------------------------------------------------------------


class TestIntegration(unittest.TestCase):
    """Full-pipeline integration tests."""

    # -- Theme listing & template retrieval ---------------------------------

    def test_list_themes(self):
        """list_themes() returns the 10 expected theme names."""
        themes = list_themes()
        expected = ["city", "code", "dream", "freedom", "memory",
                    "moonlight", "ocean", "silence", "starlight", "time"]
        self.assertEqual(len(themes), 10)
        self.assertEqual(themes, expected)

    def test_get_poem_template_valid(self):
        """Every theme returns a well-formed template dictionary."""
        required_keys = {"theme", "title", "code_type", "code_lines"}
        for theme in list_themes():
            with self.subTest(theme=theme):
                tmpl = get_poem_template(theme)
                self.assertIsInstance(tmpl, dict)
                self.assertTrue(required_keys.issubset(tmpl.keys()),
                                f"Theme '{theme}' missing keys: "
                                f"{required_keys - tmpl.keys()}")
                self.assertIsInstance(tmpl["code_lines"], list)
                self.assertGreater(len(tmpl["code_lines"]), 0)

    def test_get_poem_template_invalid_raises(self):
        """Requesting an unknown theme raises KeyError."""
        with self.assertRaises(KeyError):
            get_poem_template("nonexistent_theme_xyz")

    def test_generate_poem_convenience(self):
        """generate_poem() wrapper produces valid output."""
        result = generate_poem("moonlight", "conv")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        # The output should be decodable.
        self.assertEqual(decode(result), "conv")

    # -- Roundtrip across all themes ----------------------------------------

    def test_all_themes_roundtrip(self):
        """Encode and decode a message using every theme."""
        msg = "cat"
        for theme in list_themes():
            with self.subTest(theme=theme):
                encoded = generate_poem(theme, msg)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    # -- Various message lengths --------------------------------------------

    def test_various_message_lengths(self):
        """Roundtrip messages of different sizes."""
        template = get_poem_template("moonlight")
        messages = [
            "",                # empty
            "X",               # 1 char
            "Hi",              # 2 chars
            "hello",           # 5 chars (max for moonlight: 78 bits)
        ]
        for msg in messages:
            with self.subTest(length=len(msg)):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    def test_various_message_lengths_all_themes(self):
        """Roundtrip messages of multiple lengths across all themes."""
        messages = ["", "a", "hello"]
        for theme in list_themes():
            for msg in messages:
                with self.subTest(theme=theme, length=len(msg)):
                    encoded = generate_poem(theme, msg)
                    decoded = decode(encoded)
                    self.assertEqual(decoded, msg,
                                     f"Failed: theme={theme}, msg={msg!r}")

    # -- Message content types -----------------------------------------------

    def test_message_types(self):
        """Roundtrip English, Chinese, emoji, mixed, and special chars."""
        template = get_poem_template("moonlight")
        messages = {
            "English": "Hi",
            "Chinese": "好",
            "Emoji": "\U0001f600",
            "Mixed": "a好",
            "Special": "a\nb",
        }
        for label, msg in messages.items():
            with self.subTest(type=label):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg,
                                 f"Failed for message type {label}")

    # -- Code types ----------------------------------------------------------

    def test_code_types(self):
        """Both Python and JavaScript code types produce decodable output."""
        msg = "ct"
        for ct in ["python", "javascript"]:
            with self.subTest(code_type=ct):
                tmpl = get_poem_template("moonlight")
                encoded = encode(msg, tmpl, code_type=ct)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    # -- Python syntax & execution -------------------------------------------

    def test_generated_code_is_valid_python(self):
        """Generated Python code compiles without syntax errors."""
        msg = "syn"
        for theme in list_themes():
            with self.subTest(theme=theme):
                code = generate_poem(theme, msg, code_type="python")
                self.assertTrue(
                    _is_python_syntax_valid(code),
                    f"Theme '{theme}' did not produce valid Python syntax.\n"
                    f"Code:\n{code[:500]}"
                )

    def test_generated_code_executes(self):
        """Generated Python code runs without raising exceptions."""
        msg = "exe"
        for theme in list_themes():
            with self.subTest(theme=theme):
                code = generate_poem(theme, msg, code_type="python")
                self.assertTrue(
                    _exec_safely(code),
                    f"Theme '{theme}' code raised an exception at runtime.\n"
                    f"Code:\n{code[:500]}"
                )

    # -- Determinism ---------------------------------------------------------

    def test_deterministic_encoding(self):
        """Same input always produces the same output."""
        template = get_poem_template("moonlight")
        msg = "det"
        r1 = encode(msg, template)
        r2 = encode(msg, template)
        r3 = encode(msg, template)
        self.assertEqual(r1, r2)
        self.assertEqual(r2, r3)

    def test_different_messages_different_output(self):
        """Different messages produce different output (same theme)."""
        template = get_poem_template("moonlight")
        r1 = encode("alpha", template)
        r2 = encode("beta", template)
        self.assertNotEqual(r1, r2,
                            "Different messages must produce different output")

    # -- Capacity ------------------------------------------------------------

    def test_capacity_limits(self):
        """Messages within capacity encode; exceeding raises ValueError."""
        template = get_poem_template("moonlight")
        # Messages that fit within moonlight's 78-bit capacity (max 5 bytes).
        for length in [0, 1, 2, 3, 4, 5]:
            msg = "x" * length
            encoded = encode(msg, template)
            self.assertIsInstance(encoded, str)
            self.assertGreater(len(encoded), 0,
                               f"Encoding failed for length {length}")
        # Messages exceeding capacity should raise ValueError.
        with self.assertRaises(ValueError):
            encode("x" * 10, template)

    def test_capacity_limits_decodable(self):
        """Messages up to a certain size should roundtrip successfully."""
        template = get_poem_template("moonlight")
        # Short messages should always roundtrip.
        for length in [0, 1, 2, 3, 4, 5]:
            msg = "A" * length
            with self.subTest(length=length):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)

    # -- Edge cases ----------------------------------------------------------

    def test_single_character_messages(self):
        """Single-character messages roundtrip across all themes."""
        for theme in list_themes():
            for ch in ["A", "z", "0", " ", "\\n", "一"]:
                # Skip literal "\n" (the 2-char string) — use actual newline
                msg = ch if ch != "\\n" else "\n"
                with self.subTest(theme=theme, char=repr(msg)):
                    encoded = generate_poem(theme, msg)
                    decoded = decode(encoded)
                    self.assertEqual(decoded, msg)

    def test_messages_with_repeated_patterns(self):
        """Messages with repeated patterns still roundtrip."""
        template = get_poem_template("moonlight")
        for msg in ["aaa", "ab", "12", "你"]:
            with self.subTest(message=msg):
                encoded = encode(msg, template)
                decoded = decode(encoded)
                self.assertEqual(decoded, msg)
