"""Decoding engine for PoetSteg.

Extracts hidden messages from code poems by reversing the six-channel
steganographic encoding process (sequential, capacity-aware distribution).
"""

import re
from typing import List, Optional, Tuple

from .utils import bits_to_bytes, bits_to_int, crc16


# ---------------------------------------------------------------------------
# Channel-specific extractors
# ---------------------------------------------------------------------------

# Operators checked for spacing steganography.
_OPERATOR_PATTERN = re.compile(
    r"(==|!=|<=|>=|\+=|-=|\*=|/=|(?<![=!<>+\-*/])[=+\-*/]?(?:[<>])(?!=))"
)

# Simpler approach: just look for any known operator directly.
_OPERATORS = ["==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "<", ">", "="]


def _extract_trailing_ws(line: str) -> Tuple[int, int]:
    """Extract 2 bits from trailing whitespace of a line.

    Returns ``(bit0, bit1)`` where each is 0 or 1.
    """
    count = len(line) - len(line.rstrip(" "))
    count = min(count, 3)  # clamp to 0-3
    return (count >> 1) & 1, count & 1


def _is_camel_case(name: str) -> bool:
    """Return True if *name* is camelCase.

    A name is considered camelCase if it contains at least one uppercase
    letter and does NOT contain underscores (which would make it
    snake_case).  Single-word all-lowercase names are treated as camelCase
    (the default encoding).
    """
    if "_" in name:
        return False
    # If the name has no uppercase letters it is single-word, still "camelCase"
    # for encoding purposes (default form).
    return True


def _extract_variable_case(line: str) -> Optional[int]:
    """Extract 1 bit from variable name case in an assignment line.

    Returns 0 for camelCase, 1 for snake_case, or None if the line is not
    a recognisable assignment.
    """
    m = re.match(r"^\s*([a-zA-Z_]\w*)\s*=", line)
    if not m:
        return None
    var_name = m.group(1)
    return 0 if _is_camel_case(var_name) else 1


def _extract_operator_spacing(line: str) -> Optional[int]:
    """Extract 1 bit from operator spacing.

    Finds the first recognised operator and checks whether it is surrounded
    by spaces.  Returns 0 (spaces) or 1 (no spaces), or None if no
    operator is found.
    """
    for op in _OPERATORS:
        if op not in line:
            continue
        # Flexible pattern: match operator with any surrounding whitespace.
        m = re.search(r"(\s*)" + re.escape(op) + r"(\s*)", line)
        if m:
            before = m.group(1)
            after = m.group(2)
            # Spaces on both sides -> 0, otherwise -> 1
            if before and after:
                return 0
            else:
                return 1
    return None


def _extract_quote_style(line: str) -> Optional[int]:
    """Extract 1 bit from quote style in string assignments.

    Returns 0 (single quotes) or 1 (double quotes), or None if the line
    does not contain a string literal assignment.
    """
    # Match  var = '...'  or  var = "..."  (possibly with or without spaces).
    m = re.search(r"=\s*(['\"])(?:[^'\\]|\\.)*\1", line)
    if not m:
        return None
    quote = m.group(1)
    return 0 if quote == "'" else 1


def _extract_comment_indent(line: str, base_level: int) -> Optional[int]:
    """Extract 1 bit from comment indentation.

    Returns 0 if the comment is at *base_level*, 1 if at *base_level + 4*,
    or None if the line is not a comment.
    """
    m = re.match(r"^(\s*)(?:#|//)", line)
    if not m:
        return None
    indent = len(m.group(1))
    if indent == base_level:
        return 0
    elif indent == base_level + 4:
        return 1
    return None


def _find_comment_base_indent(lines: List[str]) -> int:
    """Determine the base indentation level for comments.

    The lower of the two comment indentation levels across all comments
    is taken as the base level (encodes bit 0).
    """
    levels = set()
    for line in lines:
        m = re.match(r"^(\s*)(?:#|//)", line)
        if m:
            levels.add(len(m.group(1)))
    if not levels:
        return 0
    return min(levels)


# ---------------------------------------------------------------------------
# Blank-line detection
# ---------------------------------------------------------------------------

def _extract_blank_lines(lines: List[str]) -> List[int]:
    """Extract bits from blank-line runs between code blocks.

    A run of 1 blank line encodes 0; a run of 2 blank lines encodes 1.
    Runs longer than 2 are treated as multiple encoding slots
    (2 per slot where possible).
    """
    bits = []
    i = 0
    while i < len(lines):
        if lines[i].strip() == "":
            # Count consecutive blank lines.
            run_start = i
            while i < len(lines) and lines[i].strip() == "":
                i += 1
            run_len = i - run_start
            # Each "encoding slot" uses 1 or 2 blank lines.
            while run_len >= 2:
                bits.append(1)
                run_len -= 2
            if run_len == 1:
                bits.append(0)
        else:
            i += 1
    return bits


# ---------------------------------------------------------------------------
# Interleaving
# ---------------------------------------------------------------------------

def _concat_channels(channel_bits: List[List[int]]) -> List[int]:
    """Concatenate bits from six channels in sequential order (0-5).

    This is the inverse of the encoder's sequential-fill strategy.
    """
    result: List[int] = []
    for ch_bits in channel_bits:
        result.extend(ch_bits)
    return result


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def decode(code: str) -> str:
    """Extract a hidden message from a code poem.

    Parses the code, extracts bits from all six steganographic channels,
    reconstructs the original bit-stream via channel concatenation, and
    verifies the CRC-16 checksum.

    Args:
        code: The complete code-poem string.

    Returns:
        The original hidden message.

    Raises:
        ValueError: If no valid message is found or the CRC-16 check fails.
    """
    lines = code.split("\n")

    # ---- Determine comment base-indent level ----
    comment_base = _find_comment_base_indent(lines)

    # ---- Extract bits from each channel ----
    tw_bits: List[int] = []   # channel 0: trailing whitespace
    vc_bits: List[int] = []   # channel 1: variable naming case
    op_bits: List[int] = []   # channel 2: operator spacing
    qs_bits: List[int] = []   # channel 4: quote style
    ci_bits: List[int] = []   # channel 5: comment indentation

    # Track which lines are blank for later processing (channel 3).
    for line in lines:
        stripped = line.rstrip("\n\r")

        if stripped == "":
            # Blank line -- handled separately below.
            continue

        # Channel 0: trailing whitespace (every non-blank line).
        b0, b1 = _extract_trailing_ws(line)
        tw_bits.append(b0)
        tw_bits.append(b1)

        # Channel 1: variable case.
        vc_bit = _extract_variable_case(line)
        if vc_bit is not None:
            vc_bits.append(vc_bit)

        # Channel 2: operator spacing.
        op_bit = _extract_operator_spacing(line)
        if op_bit is not None:
            op_bits.append(op_bit)

        # Channel 4: quote style.
        qs_bit = _extract_quote_style(line)
        if qs_bit is not None:
            qs_bits.append(qs_bit)

        # Channel 5: comment indentation.
        ci_bit = _extract_comment_indent(line, comment_base)
        if ci_bit is not None:
            ci_bits.append(ci_bit)

    # Channel 3: blank lines.
    bl_bits = _extract_blank_lines(lines)

    channel_bits = [tw_bits, vc_bits, op_bits, bl_bits, qs_bits, ci_bits]

    # ---- Concatenate channels back into original stream ----
    all_bits = _concat_channels(channel_bits)

    if len(all_bits) < 32:
        raise ValueError(
            f"Insufficient data: found only {len(all_bits)} bits, "
            f"need at least 32 (16-bit length + 16-bit CRC)."
        )

    # ---- Parse packet ----
    # First 16 bits → message length
    length_bits = all_bits[:16]
    msg_len = bits_to_int(length_bits)

    # Next msg_len*8 bits → message
    msg_start = 16
    msg_end = msg_start + msg_len * 8
    if msg_end > len(all_bits):
        raise ValueError(
            f"Truncated packet: expected {msg_len} message bytes + CRC, "
            f"but only {len(all_bits) - 16} bits remain."
        )
    msg_bits = all_bits[msg_start:msg_end]

    # Next 16 bits → CRC
    crc_start = msg_end
    crc_end = crc_start + 16
    if crc_end > len(all_bits):
        raise ValueError("Truncated packet: missing CRC-16 checksum.")
    crc_bits = all_bits[crc_start:crc_end]
    expected_crc = bits_to_int(crc_bits)

    # ---- Convert & verify ----
    msg_bytes = bits_to_bytes(msg_bits)

    computed_crc = crc16(msg_bytes)
    if computed_crc != expected_crc:
        raise ValueError(
            f"CRC-16 mismatch: expected 0x{expected_crc:04X}, "
            f"computed 0x{computed_crc:04X}. Data may be corrupted."
        )

    # Decode UTF-8
    try:
        message = msg_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid UTF-8 in decoded message: {exc}") from exc

    return message
