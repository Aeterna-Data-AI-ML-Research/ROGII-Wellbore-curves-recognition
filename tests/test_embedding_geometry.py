import unittest
from types import SimpleNamespace

import numpy as np

from research.embedding_graph import ParallelTraceGuard, limit_continuous_parts
from research.window_pruning import clip_to_depth


class EmbeddingGeometryTests(unittest.TestCase):
    def test_length_split_keeps_all_segments_and_the_original_gap(self):
        original = [[0, 0], [3, 4], [6, 8], [9, 12], None, [25, 0], [27, 0]]
        paths = limit_continuous_parts([original], SimpleNamespace(MAX_CURVE_LENGTH=12))
        self.assertEqual(paths, [[[0, 0], [3, 4], [6, 8], None, [6, 8], [9, 12], None, [25, 0], [27, 0]]])

    def test_depth_clip_keeps_two_parts_when_the_path_leaves_and_reenters(self):
        part = np.array([[0., 1.], [0., 10.], [10., 10.], [10., 1.]])
        pieces = clip_to_depth([part], 0, 5)
        self.assertEqual(len(pieces), 2)
        np.testing.assert_array_equal(pieces[0], [[0, 1], [0, 5]])
        np.testing.assert_array_equal(pieces[1], [[10, 5], [10, 1]])

    def test_guard_uses_consecutive_depths_and_survives_a_union(self):
        rows = np.array([0, 16, 32, 0, 16, 32, 48])
        labels = np.array([0, 0, 0, 1, 1, 1, 2])
        x = np.array([0, 0, 0, 12, 12, 12, 12])
        guard = ParallelTraceGuard(labels, rows, x, x, 3)
        self.assertTrue(guard.conflict(0, 1))
        self.assertFalse(guard.conflict(0, 2))
        guard.merge(1, 2)
        self.assertTrue(guard.conflict(0, 2))
        self.assertFalse(guard.conflict(0, 1))


if __name__ == "__main__":
    unittest.main()
