import unittest

from scripts.chg_temperature_bounds import bounds


class TemperatureBoundsTests(unittest.TestCase):
    def test_constant_rescaling_preserves_activation_bounds(self):
        ts = [500, 600, 700]
        intervals = [(1, 2), (3, 4), (4, 6)]
        a = bounds(ts, intervals)
        b = bounds(ts, [(lo*1e-5, hi*1e-5) for lo, hi in intervals])
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y)

    def test_invalid_interval_rejected(self):
        with self.assertRaises(ValueError):
            bounds([500, 600, 700], [(1, 2), (0, 1), (3, 4)])
