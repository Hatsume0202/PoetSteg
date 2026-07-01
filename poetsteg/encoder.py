"""Core encoding engine for PoetSteg.

Hides a secret message inside a code poem template using six
steganographic channels with sequential (capacity-aware) bit distribution.
"""

import re
from typing import Dict, List, Optional

from .utils import bytes_to_bits, crc16


# ---------------------------------------------------------------------------
# Channel helper routines
# ---------------------------------------------------------------------------

# Operators that support spacing modulation.
_SPACED_OPERATORS = ["==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "=", "<", ">"]


def _camel_to_snake(name: str) -> str:
    """Convert a camelCase identifier to snake_case.

    Args:
        name: A camelCase string, e.g. ``"shadowDepth"``.

    Returns:
        The snake_case equivalent, e.g. ``"shadow_depth"``.
    """
    # Insert underscore before uppercase letters and lowercase them.
    result = []
    for ch in name:
        if ch.isupper():
            result.append("_")
            result.append(ch.lower())
        else:
            result.append(ch)
    return "".join(result)


def _snake_to_camel(name: str) -> str:
    """Convert a snake_case identifier to camelCase.

    Args:
        name: A snake_case string, e.g. ``"shadow_depth"``.

    Returns:
        The camelCase equivalent, e.g. ``"shadowDepth"``.
    """
    parts = name.split("_")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


def _has_operators(text: str) -> bool:
    """Check whether *text* contains any operator that can carry spacing bits.

    Longer operators are checked first so that ``==`` is not
    mistaken for ``=``.
    """
    for op in _SPACED_OPERATORS:
        if op in text:
            return True
    return False


def _apply_operator_spacing(text: str, use_spaces: bool) -> str:
    """Adjust spacing around every recognised operator in *text*.

    Args:
        text: The source string potentially containing operators.
        use_spaces: If True, ensure spaces surround each operator;
            if False, remove them.

    Returns:
        The modified string.
    """
    for op in _SPACED_OPERATORS:
        if op not in text:
            continue
        if use_spaces:
            # Ensure there is a space on each side.
            pattern = re.escape(op)
            # Catch existing spaces already present.
            text = re.sub(r"\s*" + pattern + r"\s*", f" {op} ", text)
        else:
            pattern = re.escape(op)
            text = re.sub(r"\s*" + pattern + r"\s*", op, text)
    return text


# ---------------------------------------------------------------------------
# Code-line generation
# ---------------------------------------------------------------------------

def _generate_comment(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    ci_bits: List[int],
    ci_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate a comment line with optional steganographic encoding."""
    indent = line_def.get("indent", 0)
    text = line_def["text"]

    # --- comment indentation (channel 5) ---
    extra_indent = 0
    if ci_idx < len(ci_bits):
        if ci_bits[ci_idx]:
            extra_indent = 4
        ci_idx += 1

    # --- trailing whitespace (channel 0) ---
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    # Build the line.
    prefix = "#" if code_type == "python" else "//"
    raw = f"{' ' * (indent + extra_indent)}{prefix} {text}"

    # Apply variable-name remapping (for cross-line consistency).
    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx, ci_idx


def _generate_function_def(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate a function-definition line."""
    indent = line_def.get("indent", 0)
    name = line_def["name"]
    params = line_def.get("params", "")

    # trailing whitespace
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    if code_type == "python":
        raw = f"{' ' * indent}def {name}({params}):"
    else:
        raw = f"{' ' * indent}function {name}({params}) {{"

    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx


def _generate_assign(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    vc_bits: List[int],
    vc_idx: int,
    op_bits: List[int],
    op_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate an assignment line (``var = value``)."""
    indent = line_def.get("indent", 0)
    var_name = line_def["var"]
    value = line_def["value"]
    original_var = var_name

    # --- variable case (channel 1) ---
    if vc_idx < len(vc_bits) and _is_multi_word(var_name):
        if vc_bits[vc_idx]:
            var_name = _camel_to_snake(var_name)
            var_map[original_var] = var_name
        else:
            var_map[original_var] = var_name
        vc_idx += 1
    else:
        var_map[original_var] = var_name

    # --- operator spacing (channel 2) ---
    use_spaces = True  # default
    if op_idx < len(op_bits):
        use_spaces = not bool(op_bits[op_idx])  # 0 -> spaces, 1 -> no spaces
        op_idx += 1

    # --- trailing whitespace (channel 0) ---
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    op_str = " = " if use_spaces else "="
    if code_type == "python":
        raw = f"{' ' * indent}{var_name}{op_str}{value}"
    else:
        raw = f"{' ' * indent}let {var_name}{op_str}{value};"

    # Apply variable-name remapping everywhere.
    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx, vc_idx, op_idx


def _generate_string_assign(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    vc_bits: List[int],
    vc_idx: int,
    op_bits: List[int],
    op_idx: int,
    qs_bits: List[int],
    qs_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate a string-assignment line (``var = "...")``)."""
    indent = line_def.get("indent", 0)
    var_name = line_def["var"]
    value = line_def["value"]
    original_var = var_name

    # --- variable case (channel 1) ---
    if vc_idx < len(vc_bits) and _is_multi_word(var_name):
        if vc_bits[vc_idx]:
            var_name = _camel_to_snake(var_name)
            var_map[original_var] = var_name
        else:
            var_map[original_var] = var_name
        vc_idx += 1
    else:
        var_map[original_var] = var_name

    # --- operator spacing (channel 2) ---
    use_spaces = True
    if op_idx < len(op_bits):
        use_spaces = not bool(op_bits[op_idx])
        op_idx += 1

    # --- quote style (channel 4) ---
    quote = "'"  # default: single quotes
    if qs_idx < len(qs_bits):
        if qs_bits[qs_idx]:
            quote = '"'
        qs_idx += 1

    # --- trailing whitespace (channel 0) ---
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    op_str = " = " if use_spaces else "="
    if code_type == "python":
        raw = f"{' ' * indent}{var_name}{op_str}{quote}{value}{quote}"
    else:
        raw = f"{' ' * indent}let {var_name}{op_str}{quote}{value}{quote};"

    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx, vc_idx, op_idx, qs_idx


def _generate_control_flow(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    op_bits: List[int],
    op_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate a control-flow line (``while``, ``if``, ``elif``, ``for``).

    Returns ``(line, tw_idx, op_idx)``.
    """
    indent = line_def.get("indent", 0)
    ltype = line_def["type"]
    condition = line_def.get("condition", "")
    iter_target = line_def.get("iter_target", "")
    range_def = line_def.get("range", "")

    # --- operator spacing (channel 2) ---
    use_spaces = True
    has_op = _has_operators(condition)
    if has_op and op_idx < len(op_bits):
        use_spaces = not bool(op_bits[op_idx])
        op_idx += 1

    # --- trailing whitespace (channel 0) ---
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    # Build the line.
    if ltype == "while":
        cond = _apply_operator_spacing(condition, use_spaces) if has_op else condition
        raw = f"{' ' * indent}while {cond}:" if code_type == "python" else f"{' ' * indent}while ({cond}) {{"
    elif ltype == "if":
        cond = _apply_operator_spacing(condition, use_spaces) if has_op else condition
        raw = f"{' ' * indent}if {cond}:" if code_type == "python" else f"{' ' * indent}if ({cond}) {{"
    elif ltype == "elif":
        cond = _apply_operator_spacing(condition, use_spaces) if has_op else condition
        raw = f"{' ' * indent}elif {cond}:"  # Python-only
    elif ltype == "else":
        raw = f"{' ' * indent}else:" if code_type == "python" else f"{' ' * indent}}} else {{"
    elif ltype == "for":
        if code_type == "python":
            raw = f"{' ' * indent}for {iter_target} in {range_def}:"
        else:
            raw = f"{' ' * indent}for (let {iter_target} = 0; {iter_target} < {range_def}; {iter_target}++) {{"
    else:
        raw = ""  # Should never happen.

    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx, op_idx


def _generate_blank(
    line_def: dict,
    bl_bits: List[int],
    bl_idx: int,
) -> tuple:
    """Generate one or more blank lines (channel 3)."""
    count = 1  # default
    if bl_idx < len(bl_bits):
        count = 1 if bl_bits[bl_idx] == 0 else 2
        bl_idx += 1
    return "\n" * (count - 1), bl_idx  # caller will add the separating newline


def _generate_simple(
    line_def: dict,
    code_type: str,
    tw_bits: List[int],
    tw_idx: int,
    var_map: Dict[str, str],
) -> tuple:
    """Generate a simple line: ``return``, ``call``, ``import``, ``class_def``."""
    indent = line_def.get("indent", 0)
    ltype = line_def["type"]

    # trailing whitespace
    tw = 0
    tw_bits_consumed = 0
    if tw_idx + 1 < len(tw_bits):
        tw = (tw_bits[tw_idx] << 1) | tw_bits[tw_idx + 1]
        tw_bits_consumed = 2
    elif tw_idx < len(tw_bits):
        tw = tw_bits[tw_idx] << 1
        tw_bits_consumed = 1
    tw_idx += tw_bits_consumed

    if ltype == "return_stmt":
        val = line_def.get("value", "")
        raw = f"{' ' * indent}return {val}" if code_type == "python" else f"{' ' * indent}return {val};"
    elif ltype == "call":
        func = line_def["func"]
        args = line_def.get("args", "")
        raw = f"{' ' * indent}{func}({args})" if code_type == "python" else f"{' ' * indent}{func}({args});"
    elif ltype == "import":
        mod = line_def["module"]
        if code_type == "python":
            raw = f"{' ' * indent}import {mod}"
        else:
            raw = f"{' ' * indent}const {mod} = require('{mod}');"
    elif ltype == "class_def":
        name = line_def["name"]
        raw = f"{' ' * indent}class {name}:" if code_type == "python" else f"{' ' * indent}class {name} {{"
    else:
        raw = ""

    for orig, encoded in var_map.items():
        raw = re.sub(r"\b" + re.escape(orig) + r"\b", encoded, raw)

    line = raw + " " * tw
    return line, tw_idx


def _is_multi_word(name: str) -> bool:
    """Return True if *name* contains both upper- and lower-case letters.

    Single-word names like ``quiet`` are invariant under camel/snake
    conversion so we skip the channel for them.
    """
    return any(ch.isupper() for ch in name) and any(ch.islower() for ch in name)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

CHANNEL_COUNT = 6

# Encodeable line types per channel.
_CHANNEL_LINE_TYPES = {
    0: None,              # trailing_whitespace -- all non-blank lines
    1: {"assign", "string_assign"},   # variable_case
    2: {"assign", "string_assign", "if", "elif", "while"},  # operator_spacing
    3: {"blank"},         # blank_lines
    4: {"string_assign"}, # quote_style
    5: {"comment"},       # comment_indentation
}


def _count_channel_capacity(code_lines: List[dict]) -> List[int]:
    """Count how many bits each channel can accommodate.

    Returns a list of 6 integers.
    """
    caps = [0] * CHANNEL_COUNT

    for ld in code_lines:
        lt = ld["type"]

        # Channel 0: every non-blank line contributes 2 bits.
        if lt != "blank":
            caps[0] += 2

        # Channel 1: multi-word assign / string_assign lines.
        if lt in ("assign", "string_assign") and _is_multi_word(ld.get("var", "")):
            caps[1] += 1

        # Channel 2: lines that contain operators.
        if lt in ("assign", "string_assign"):
            caps[2] += 1
        elif lt in ("if", "elif", "while") and _has_operators(ld.get("condition", "")):
            caps[2] += 1

        # Channel 3: blank lines.
        if lt == "blank":
            caps[3] += 1

        # Channel 4: string_assign lines.
        if lt == "string_assign":
            caps[4] += 1

        # Channel 5: comment lines.
        if lt == "comment":
            caps[5] += 1

    return caps


def encode(message: str, poem_template: dict, code_type: str = "python") -> str:
    """Encode a secret message into a code poem.

    Builds a packet ``[length(2B BE)] + message(UTF-8) + CRC16(2B BE)``,
    converts it to a bit-stream, and distributes the bits across six
    steganographic channels sequentially, respecting per-channel capacity.

    Args:
        message: The secret message to hide.
        poem_template: Dict with at least a ``"code_lines"`` key containing
            a list of line-definition dicts.
        code_type: ``"python"`` or ``"javascript"``.

    Returns:
        The complete code poem as a string with the message hidden inside.
    """
    code_lines: List[dict] = poem_template["code_lines"]

    # Calculate channel capacities and check if message fits.
    capacities = _count_channel_capacity(code_lines)
    total_capacity = sum(capacities)

    # 1. Build the packet.
    msg_bytes = message.encode("utf-8")
    length_prefix = len(msg_bytes).to_bytes(2, "big")
    crc_val = crc16(msg_bytes)
    crc_bytes = crc_val.to_bytes(2, "big")
    packet = length_prefix + msg_bytes + crc_bytes

    # 2. Convert to bit-stream.
    all_bits = bytes_to_bits(packet)

    required_bits = len(packet) * 8
    if required_bits > total_capacity:
        raise ValueError(
            f"Message too large for template: requires {required_bits} bits "
            f"(message: {len(msg_bytes)} bytes, packet: {len(packet)} bytes), "
            f"but template only has {total_capacity} bits capacity "
            f"(capacities: {capacities})"
        )

    # 3. Distribute bits sequentially across channels, respecting capacity.
    channel_bits: List[List[int]] = [[] for _ in range(CHANNEL_COUNT)]
    bit_pos = 0
    for ch in range(CHANNEL_COUNT):
        ch_cap = capacities[ch]
        end_pos = min(bit_pos + ch_cap, len(all_bits))
        if bit_pos < len(all_bits):
            channel_bits[ch] = all_bits[bit_pos:end_pos]
            bit_pos = end_pos

    tw_bits = channel_bits[0]
    vc_bits = channel_bits[1]
    op_bits = channel_bits[2]
    bl_bits = channel_bits[3]
    qs_bits = channel_bits[4]
    ci_bits = channel_bits[5]

    # 4. Walk code_lines and generate output.
    tw_idx = vc_idx = op_idx = bl_idx = qs_idx = ci_idx = 0
    var_map: Dict[str, str] = {}
    output_lines: List[str] = []

    for ld in code_lines:
        lt = ld["type"]

        if lt == "comment":
            line, tw_idx, ci_idx = _generate_comment(
                ld, code_type, tw_bits, tw_idx, ci_bits, ci_idx, var_map
            )
            output_lines.append(line)

        elif lt == "function_def":
            line, tw_idx = _generate_function_def(
                ld, code_type, tw_bits, tw_idx, var_map
            )
            output_lines.append(line)

        elif lt == "assign":
            line, tw_idx, vc_idx, op_idx = _generate_assign(
                ld, code_type, tw_bits, tw_idx, vc_bits, vc_idx,
                op_bits, op_idx, var_map,
            )
            output_lines.append(line)

        elif lt == "string_assign":
            line, tw_idx, vc_idx, op_idx, qs_idx = _generate_string_assign(
                ld, code_type, tw_bits, tw_idx, vc_bits, vc_idx,
                op_bits, op_idx, qs_bits, qs_idx, var_map,
            )
            output_lines.append(line)

        elif lt in ("while", "if", "elif", "else", "for"):
            line, tw_idx, op_idx = _generate_control_flow(
                ld, code_type, tw_bits, tw_idx, op_bits, op_idx, var_map,
            )
            output_lines.append(line)

        elif lt == "blank":
            blank_lines, bl_idx = _generate_blank(ld, bl_bits, bl_idx)
            output_lines.append(blank_lines)

        elif lt in ("return_stmt", "call", "import", "class_def"):
            line, tw_idx = _generate_simple(
                ld, code_type, tw_bits, tw_idx, var_map,
            )
            output_lines.append(line)

        else:
            # Unknown line type -- emit as-is (should not happen).
            output_lines.append("")

    # 5. Join with newlines.
    return "\n".join(output_lines)
