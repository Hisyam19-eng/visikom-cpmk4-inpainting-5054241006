"""Unit tests for mask ratios, inpainting methods, and metric evaluation."""

import unittest
import numpy as np

from src.masks import generate_square_mask
from src.inpainting import inpaint_ns, inpaint_telea


class TestMaskAndClassicalInpainting(unittest.TestCase):
    def test_square_mask_ratios(self) -> None:
        rng = np.random.default_rng(42)
        h, w = 384, 512
        for ratio in [0.10, 0.25, 0.40]:
            mask, (y1, x1, y2, x2) = generate_square_mask(h, w, ratio, rng)
            self.assertEqual(mask.shape, (h, w))
            self.assertEqual(mask.dtype, np.uint8)
            self.assertEqual(y2 - y1, x2 - x1)
            actual_ratio = np.mean(mask > 127)
            self.assertAlmostEqual(actual_ratio, ratio, delta=0.01)

    def test_telea_and_ns_preserve_outside_mask(self) -> None:
        rng = np.random.default_rng(0)
        img = rng.integers(0, 256, size=(128, 128, 3), dtype=np.uint8)
        mask = np.zeros((128, 128), dtype=np.uint8)
        mask[40:72, 40:72] = 255

        for fn in (inpaint_telea, inpaint_ns):
            out = fn(img, mask, radius=5)
            self.assertEqual(out.shape, img.shape)
            self.assertEqual(out.dtype, np.uint8)
            np.testing.assert_array_equal(out[mask == 0], img[mask == 0])


if __name__ == "__main__":
    unittest.main()
