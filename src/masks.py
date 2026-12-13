"""Deterministic square mask generation for D3 mod 3 = 0 (10%, 25%, 40%)."""

import math
from typing import Tuple
import numpy as np


def generate_square_mask(
    height: int,
    width: int,
    area_ratio: float,
    rng: np.random.Generator,
    max_jitter_frac: float = 0.08,
) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """Create a binary uint8 mask (255 = missing, 0 = known) with a square hole.

    The square is centered with a small seeded jitter so masks consistently
    intersect primary scene structures/textures across 10%, 25%, and 40% ratios.
    Returns (mask_uint8, (y1, x1, y2, x2)).
    """
    if not (0.0 < area_ratio < 1.0):
        raise ValueError(f"area_ratio harus di antara 0 dan 1, didapat {area_ratio}")

    side = int(round(math.sqrt(area_ratio * height * width)))
    side = max(8, min(side, height - 2, width - 2))

    cy, cx = height // 2, width // 2
    jy = int(round(rng.uniform(-max_jitter_frac, max_jitter_frac) * height))
    jx = int(round(rng.uniform(-max_jitter_frac, max_jitter_frac) * width))

    y1 = max(0, min(height - side, cy + jy - side // 2))
    x1 = max(0, min(width - side, cx + jx - side // 2))
    y2, x2 = y1 + side, x1 + side

    mask = np.zeros((height, width), dtype=np.uint8)
    mask[y1:y2, x1:x2] = 255
    return mask, (y1, x1, y2, x2)
