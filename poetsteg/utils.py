"""Utility functions for PoetSteg.

Provides CRC16 checksumming, bit/byte conversions, and Base64 encoding.
All functions are pure and have no side effects.
"""

import base64
from typing import List


def crc16(data: bytes) -> int:
    """Compute CRC-16-CCITT checksum.

    Uses polynomial 0x1021 with initial value 0xFFFF. This is the standard
    CRC-16-CCITT (XMODEM) variant.

    Args:
        data: The input byte sequence.

    Returns:
        16-bit CRC value as an integer.
    """
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def int_to_bits(value: int, num_bits: int) -> List[int]:
    """Convert an integer to a list of bits, MSB first.

    Args:
        value: The integer to convert.
        num_bits: The number of bits to produce. The value is masked to
            this width (only the lowest ``num_bits`` bits are used).

    Returns:
        List of ``num_bits`` integers, each 0 or 1, most-significant-bit first.

    Example:
        >>> int_to_bits(5, 4)
        [0, 1, 0, 1]
    """
    mask = (1 << num_bits) - 1
    value &= mask
    return [(value >> (num_bits - 1 - i)) & 1 for i in range(num_bits)]


def bits_to_int(bits: List[int]) -> int:
    """Convert a list of bits (MSB first) to an integer.

    Args:
        bits: List of integers, each 0 or 1.

    Returns:
        The integer value represented by the bit sequence.

    Example:
        >>> bits_to_int([0, 1, 0, 1])
        5
    """
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return value


def bits_to_bytes(bits: List[int]) -> bytes:
    """Convert a list of bits to bytes.

    Groups bits into chunks of 8 (MSB first within each byte). If the total
    number of bits is not a multiple of 8, the last byte is zero-padded on
    the right (LSB side).

    Args:
        bits: List of 0/1 integers.

    Returns:
        Byte string built from the bit sequence.
    """
    result = bytearray()
    for i in range(0, len(bits), 8):
        chunk = bits[i:i + 8]
        # Zero-pad the last chunk if necessary
        if len(chunk) < 8:
            chunk = chunk + [0] * (8 - len(chunk))
        byte_val = bits_to_int(chunk)
        result.append(byte_val)
    return bytes(result)


def bytes_to_bits(data: bytes) -> List[int]:
    """Convert a byte sequence to a flat list of bits (MSB first per byte).

    Args:
        data: The input bytes.

    Returns:
        List of 0/1 integers with length ``8 * len(data)``.

    Example:
        >>> bytes_to_bits(b'\\x0f')
        [0, 0, 0, 0, 1, 1, 1, 1]
    """
    bits = []
    for byte in data:
        bits.extend(int_to_bits(byte, 8))
    return bits


def base64_encode(data: bytes) -> str:
    """Standard Base64 encode.

    Args:
        data: Raw bytes to encode.

    Returns:
        Base64-encoded string (RFC 4648).
    """
    return base64.b64encode(data).decode("ascii")


def base64_decode(s: str) -> bytes:
    """Standard Base64 decode.

    Args:
        s: Base64-encoded string.

    Returns:
        Decoded bytes.
    """
    return base64.b64decode(s)
