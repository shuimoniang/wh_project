import unittest
from math import exp

from scripts.chg_duration_fit import fit


class DurationFit(unittest.TestCase):
    def test_recovers_known_slope_with_uneven_seed_counts(self):
        values = {t: [exp(-.17/(8.617333262e-5*t))] * (2 if t == 500 else 3)
                  for t in range(500, 901, 100)}
        self.assertAlmostEqual(fit(values)[0], .17, places=12)
        values[500].pop()
        with self.assertRaises(ValueError):
            fit(values)
