import unittest

from scripts.lgps500_replicates import summarize


class MatchedSeriesTests(unittest.TestCase):
    def test_boundary_frames(self):
        rows = [["mace", i/2, .2 if i <= 120 else .6, i, 1, float(i > 20)]
                for i in range(221)]
        self.assertEqual(summarize(rows), [.6, 170.5, 1., 1., 100])
        with self.assertRaises(AssertionError):
            summarize(rows[:-1])
        rows[33][3] = float("nan")
        with self.assertRaises(ValueError):
            summarize(rows)
