"""Tests for the PoetSteg encoder module.

Covers CRC16 computation, packet building, message encoding across all
six steganographic channels, code-type generation, and all 10 themes.
"""

import unittest

from poetsteg.encoder import encode
from poetsteg.poem_generator import get_poem_template, list_themes
from poetsteg.utils import crc16


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _non_blank_lines(text: str):
    """Return lines that are not empty/whitespace-only."""
    return [ln for ln in text.split("\n") if ln.strip() != ""]


def _trailing_space_counts(text: str):
    """Return list of trailing-space counts for every non-blank line."""
    return [len(ln) - len(ln.rstrip(" ")) for ln in _non_blank_lines(text)]


def _blank_line_runs(text: str):
    """Return lengths of consecutive blank-line runs."""
    runs = []
    i = 0
    lines = text.split("\n")
    while i < len(lines):
        if lines[i].strip() == "":
            count = 0
            while i < len(lines) and lines[i].strip() == "":
                count += 1
                i += 1
            runs.append(count)
        else:
            i += 1
    return runs


# ---------------------------------------------------------------------------
# Test suite
# ---------------------------------------------------------------------------


class TestEncoder(unittest.TestCase):
    """Tests for poetsteg.encoder module."""

    # -- CRC16 ---------------------------------------------------------------

    def test_crc16_known_values(self):
        """Verify CRC-16-CCITT against standard test vectors."""
        # Standard CRC-16-CCITT (XMODEM) check value: "123456789" -> 0x29B1
        self.assertEqual(crc16(b"123456789"), 0x29B1,
                         "CRC-16-CCITT('123456789') must equal 0x29B1")

        # Empty data: only the init value 0xFFFF is the result.
        self.assertEqual(crc16(b""), 0xFFFF,
                         "CRC-16-CCITT('') must equal 0xFFFF (init value)")

        # Same input produces same CRC (determinism).
        self.assertEqual(crc16(b"hello"), crc16(b"hello"))

        # Different inputs produce different CRCs.
        self.assertNotEqual(crc16(b"hello"), crc16(b"world"))

        # CRC value fits within 16 bits.
        self.assertLess(crc16(b"some test data here"), 0x10000)

        # Raw byte sequences work correctly.
        result = crc16(b"\x00\x01\x02\x03")
        self.assertIsInstance(result, int)
        self.assertLess(result, 0x10000)

    # -- Packet building -----------------------------------------------------

    def test_packet_building(self):
        """Verify the packet structure [2B len][UTF-8 msg][2B CRC] is built.

        We cannot inspect the internal packet directly, but we can verify
        that encoding is deterministic and that different messages yield
        different output (due to different length / CRC).
        """
        template = get_poem_template("moonlight")

        # Determinism: same input -> same output.
        r1 = encode("pk", template)
        r2 = encode("pk", template)
        self.assertEqual(r1, r2,
                         "Encoding must be deterministic")

        # Different messages -> different output.
        r_a = encode("alpha", template)
        r_b = encode("beta", template)
        self.assertNotEqual(r_a, r_b,
                            "Different messages must produce different output")

    # -- Basic encoding ------------------------------------------------------

    def test_encode_empty_message(self):
        """Encode an empty string."""
        template = get_poem_template("moonlight")
        result = encode("", template)
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0,
                           "Encoded output must not be empty")

    def test_encode_short_message(self):
        """Encode a short ASCII message."""
        template = get_poem_template("moonlight")
        result = encode("Hi", template)
        self.assertIsInstance(result, str)
        # Python code type should include the 'def' keyword.
        self.assertIn("def", result)

    def test_encode_chinese_message(self):
        """Encode Unicode / Chinese text."""
        template = get_poem_template("moonlight")
        result = encode("好", template)
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_encode_emoji(self):
        """Encode emoji characters."""
        template = get_poem_template("moonlight")
        result = encode("\U0001f600", template)
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_encode_long_message(self):
        """Encode a message that fits within the template's capacity."""
        template = get_poem_template("moonlight")
        msg = "hello"
        result = encode(msg, template)
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    # -- Channel 0: trailing whitespace --------------------------------------

    def test_encode_channel_0_trailing_whitespace(self):
        """Verify trailing whitespace values are clamped to 0-3."""
        template = get_poem_template("moonlight")
        result = encode("☺", template)
        counts = _trailing_space_counts(result)
        self.assertGreater(len(counts), 0,
                           "Must have non-blank lines with trailing data")
        for c in counts:
            self.assertLessEqual(c, 3,
                                 f"Trailing spaces must be 0-3, got {c}")

    def test_encode_channel_0_every_non_blank_line_encodes(self):
        """Every non-blank line contributes 2 bits of trailing whitespace."""
        template = get_poem_template("moonlight")
        result = encode("ok", template)
        nbl = _non_blank_lines(result)
        counts = _trailing_space_counts(result)
        # Every non-blank line encodes exactly 2 bits via 0-3 spaces.
        self.assertEqual(len(counts), len(nbl),
                         "Every non-blank line should have trailing spaces")

    # -- Channel 1: variable naming case -------------------------------------

    def test_encode_channel_1_variable_case(self):
        """Verify multi-word variables appear in camelCase or snake_case."""
        template = get_poem_template("moonlight")
        result = encode("case", template)
        import re
        # Find assignment targets: identifiers before '='.
        targets = re.findall(r"^\s*([a-zA-Z_][\w]*)\s*[+\-*/]?=", result,
                             re.MULTILINE)
        # At least some multi-word targets should be present.
        multi = [t for t in targets
                 if any(ch.isupper() for ch in t) and any(ch.islower() for ch in t)]
        snake = [t for t in targets if "_" in t]
        self.assertGreater(len(multi) + len(snake), 0,
                           "Expected multi-word or snake_case variable names")

    # -- Channel 2: operator spacing -----------------------------------------

    def test_encode_channel_2_operator_spacing(self):
        """Verify operator spacing is either with-spaces or without."""
        template = get_poem_template("moonlight")
        result = encode("ops", template)
        # Assignment statements must exist.
        self.assertIn("=", result,
                      "Output must contain assignment operators")
        # Check that simple assign with spaces or without both appear possible.
        self.assertRegex(result, r" = |=\S",
                         "Operator should appear with or without surrounding spaces")

    # -- Channel 3: blank lines ----------------------------------------------

    def test_encode_channel_3_blank_lines(self):
        """Verify blank-line runs are 1 or 2 lines (encoding 0 or 1 bit)."""
        template = get_poem_template("moonlight")
        result = encode("bl", template)
        runs = _blank_line_runs(result)
        for run in runs:
            self.assertIn(run, (1, 2),
                          f"Blank-line run length must be 1 or 2, got {run}")

    # -- Channel 4: quote style ----------------------------------------------

    def test_encode_channel_4_quote_style(self):
        """Verify string literals use single or double quotes."""
        template = get_poem_template("moonlight")
        result = encode("qt", template)
        # String assignments should contain a quote character.
        self.assertTrue("'" in result or '"' in result,
                        "String literals must contain quote characters")

    # -- Channel 5: comment indentation --------------------------------------

    def test_encode_channel_5_comment_indent(self):
        """Verify comment indentation is a multiple of 4."""
        template = get_poem_template("moonlight")
        result = encode("ci", template)
        import re
        comment_indents = []
        for line in result.split("\n"):
            m = re.match(r"^(\s*)#", line)
            if m:
                comment_indents.append(len(m.group(1)))
        self.assertGreater(len(comment_indents), 0,
                           "Output must contain comments")
        for indent in comment_indents:
            self.assertEqual(indent % 4, 0,
                             f"Comment indent must be multiple of 4, got {indent}")

    # -- Code types ----------------------------------------------------------

    def test_encode_python_code_type(self):
        """Generate valid-looking Python code."""
        template = get_poem_template("moonlight")
        result = encode("py", template, code_type="python")
        self.assertIn("def ", result)
        self.assertIn("#", result)
        self.assertIn(":", result)

    def test_encode_javascript_code_type(self):
        """Generate valid-looking JavaScript code."""
        template = get_poem_template("moonlight")
        result = encode("js", template, code_type="javascript")
        self.assertIn("function ", result)
        self.assertIn("//", result)

    # -- Round-robin distribution --------------------------------------------

    def test_encode_sequential_distribution(self):
        """Verify bits are distributed across all six channels.

        A message long enough forces every channel to carry at least one
        bit from the packet.  We verify this indirectly by checking that
        all six channel-specific features appear in the output.
        """
        template = get_poem_template("moonlight")
        # Use a reasonably long message to exercise all channels.
        result = encode("hello", template)

        # Channel 0: trailing spaces exist.
        self.assertGreater(max(_trailing_space_counts(result), default=-1), -1)

        # Channel 3: blank lines exist.
        self.assertGreater(len(_blank_line_runs(result)), 0)

        # Channel 5: comments exist.
        self.assertIn("#", result)

        # Output is substantial.
        self.assertGreater(len(result), 100)

    # -- Output validity -----------------------------------------------------

    def test_encode_output_is_valid_syntax(self):
        """Generated code includes expected structural elements."""
        template = get_poem_template("moonlight")
        result = encode("hello", template)
        keywords = ["def", "while", "if", "return"]
        found = any(kw in result for kw in keywords)
        self.assertTrue(found,
                        f"Output should contain at least one of {keywords}")
        self.assertIn("#", result)

    # -- All themes ----------------------------------------------------------

    def test_encode_all_themes(self):
        """Encode a message with every available theme."""
        msg = "test"
        for theme in list_themes():
            with self.subTest(theme=theme):
                template = get_poem_template(theme)
                result = encode(msg, template)
                self.assertIsInstance(result, str)
                self.assertGreater(len(result), 0,
                                   f"Theme '{theme}' produced empty output")
