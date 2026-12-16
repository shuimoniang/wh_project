import unittest
import numpy as np
from scripts.interval_sensitivity import retained_msd


class IntervalTests(unittest.TestCase):
    def test_excludes_crossing_pairs_and_weights_by_origins(self):
        xyz = np.zeros((9, 1, 3))
        xyz[:, 0, 0] = [0, 1, 2, 100, 10, 12, 14, 16, 18]
        valid = np.arange(9) != 3
        msd, counts = retained_msd(xyz, valid, 3)
        np.testing.assert_equal(counts, [8, 6, 4, 2])
        np.testing.assert_allclose(msd[1:], [3, 13, 36])
        with self.assertRaises(ValueError):
            retained_msd(xyz, valid, 5)
