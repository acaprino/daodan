"""MIT excerpts adapted from FlowState, Copyright (c) 2026 Anujan Kopu. See LICENSE.flowstate.
https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/identity.py

Only the identity primitives. The session owns input limits, context and matching.
"""
from __future__ import annotations

import hashlib
import io
import re

from PIL import Image

SIMHASH_MAX_HAMMING = 6
DHASH_MAX_HAMMING = 8

# Path segments that are entity identifiers rather than distinct pages.
_NUMERIC_SEGMENT = re.compile(r"^\d+$")
_UUID_SEGMENT = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)
_HEX_SEGMENT = re.compile(r"^[0-9a-f]{16,}$", re.IGNORECASE)


def normalize_segment(segment: str) -> str:
    if (
        _NUMERIC_SEGMENT.match(segment)
        or _UUID_SEGMENT.match(segment)
        or _HEX_SEGMENT.match(segment)
    ):
        return ":id"
    return segment


def text_simhash(visible_text: str, bits: int = 64) -> int:
    """Charikar SimHash. Keep Unicode UI words and ignore standalone counters."""
    tokens = [t for t in re.findall(r"[^\W_]+", visible_text.lower()) if not t.isdigit()]
    if not tokens:
        return 0
    shingles = (
        [" ".join(tokens[i : i + 3]) for i in range(len(tokens) - 2)]
        if len(tokens) >= 3
        else [" ".join(tokens)]
    )
    weights = [0] * bits
    for shingle in shingles:
        h = int.from_bytes(hashlib.blake2b(shingle.encode(), digest_size=8).digest(), "big")
        for i in range(bits):
            weights[i] += 1 if (h >> i) & 1 else -1
    return sum(1 << i for i in range(bits) if weights[i] > 0)


def hamming_distance(a: int, b: int) -> int:
    return ((a ^ b) & 0xFFFFFFFFFFFFFFFF).bit_count()


def screenshot_dhash(png_bytes: bytes) -> int:
    """Krawetz dHash for a validated crop. Keep cell means and Daodan's bit order."""
    with Image.open(io.BytesIO(png_bytes), formats=["PNG"]) as image:
        img = image.convert("L").resize((9, 8), Image.Resampling.BOX)
    pixels = img.tobytes()  # 8 rows x 9 cols of grayscale bytes
    bits = 0
    for row in range(8):
        for col in range(8):
            left, right = pixels[row * 9 + col], pixels[row * 9 + col + 1]
            bits |= (left < right) << (row * 8 + col)
    return bits
