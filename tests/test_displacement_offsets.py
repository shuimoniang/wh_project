import unittest

import numpy as np
from ase import Atoms

from scripts.displacement_offsets import counts


class OffsetTests(unittest.TestCase):
    def test_grid_size_and_framework_drift(self):
        frame = Atoms("Li4PS")
        pos = np.zeros((10001, 6, 3))
        pos[:, :, 0] = np.arange(10001)[:, None]
        raw, hits = counts(frame, pos)
        np.testing.assert_array_equal(raw, np.zeros(10))
        np.testing.assert_array_equal(hits, np.zeros(1000))
        pos[:, 0, 1] = np.arange(10001) * .006
        raw, hits = counts(frame, pos)
        np.testing.assert_array_equal(raw, np.full(10, .25))
        np.testing.assert_array_equal(hits, np.full(1000, 9))

    def test_extended_offsets_match_explicit_windows(self):
        frame = Atoms("Li4PS")
        positions = np.zeros((20001, 6, 3))
        positions[:, 0, 0] = np.floor(np.arange(20001)/1371)*6
        original, hits = counts(frame, positions, windows=20)
        self.assertEqual(len(original), 20)
        for offset in (0, 1, 500, 999):
            steps = positions[offset:offset+19001:1000, 0, 0]
            self.assertEqual(hits[offset], (np.diff(steps) >= 5).sum())
        with self.assertRaises(ValueError):
            counts(frame, positions[:-1], windows=20)
