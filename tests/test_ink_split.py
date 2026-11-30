"""Protect a true single curve and the submission curve budget when splitting."""

import unittest

import numpy as np

from research.ink_split import split_merged_ink


class InkSplitTest(unittest.TestCase):
    def test_requires_two_separated_colors_at_the_same_depth(self):
        image = np.full((500, 100, 3), 255, dtype=np.uint8)
        blue = [[20, y] for y in range(200)]
        red = [[60, y] for y in range(200)]
        image[:200, 20] = [30, 50, 200]
        image[:200, 60] = [180, 20, 20]
        merged = blue + [None] + red
        self.assertEqual(split_merged_ink([merged], image), [blue, red])
        # An ink change lower down the page is still compatible with a single line.
        after = [[60, y + 220] for _, y in red]
        image[220:420, 60] = [180, 20, 20]
        disjoint = blue + [None] + after
        self.assertEqual(split_merged_ink([disjoint], image), [disjoint])
        self.assertEqual(len(split_merged_ink([merged] * 300, image)), 300)


if __name__ == '__main__':
    unittest.main()
