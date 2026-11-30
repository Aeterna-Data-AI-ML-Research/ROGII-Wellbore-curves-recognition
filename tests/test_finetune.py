"""Regression checks for supervision at the edge of an annotated track."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
import torch

from research.finetune import well_crops, zone_loss


class ZoneTrainingTest(unittest.TestCase):
    def test_zone_and_padding_on_a_small_scan(self):
        with tempfile.TemporaryDirectory() as directory:
            rgb, mask = Path(directory) / 'scan.tif', Path(directory) / 'mask.png'
            Image.new('RGB', (120, 80), 'white').save(rgb)
            labels = np.zeros((80, 120), dtype=np.uint8)
            labels[:, 45:47], labels[:, 85:87] = 2, 4
            Image.fromarray(labels).save(mask)
            _, target = next(well_crops(rgb, mask, [[30.2, 11.1, 60, 75]], np.random.default_rng(1)))
        self.assertEqual(np.count_nonzero(target), 30 * 64)
        self.assertEqual(np.count_nonzero(target == 2), 2 * 64)

    def test_unannotated_pixels_receive_no_gradient(self):
        logits = torch.ones((1, 1, 1, 3), requires_grad=True)
        zone_loss(logits, torch.tensor([[[[0, 1, 2]]]])).backward()
        unknown, background, curve = logits.grad.flatten().tolist()
        self.assertEqual(unknown, 0)
        self.assertGreater(background, 0)
        self.assertLess(curve, 0)


if __name__ == '__main__':
    unittest.main()
