import unittest

import numpy as np

from scripts.migration_boundary import within_segments


class TestMigrationBoundary(unittest.TestCase):
    def test_short_middle_and_unequal_sides(self):
        xyz = np.random.default_rng(2718).normal(size=(61, 4, 3)).cumsum(axis=0)
        for cuts in ([23], [23, 27]):
            msd, counts = within_segments(xyz, cuts, 30)
            for lag in range(1, 31):
                pairs = [xyz[i+lag]-xyz[i] for i in range(len(xyz)-lag)
                         if not any(i < cut < i+lag for cut in cuts)]
                self.assertEqual(len(pairs), counts[lag])
                self.assertAlmostEqual(msd[lag], np.mean(np.sum(np.square(pairs), axis=-1)), places=9)

    def test_invalid_cuts(self):
        for cuts in ([], [0], [3, 3], [6, 3], [9]):
            with self.assertRaises(ValueError):
                within_segments(np.zeros((10, 1, 3)), cuts, 2)
