import unittest
from itertools import product

import numpy as np

from scripts.analyze_transport import arrhenius
from scripts.reference_windows import bounds, reference_sets


class ReferenceWindows(unittest.TestCase):
    def test_display_extrema_equal_exhaustive_corner_search(self):
        t = [498, 548, 573, 598, 648]
        low = np.array([0.8, 2, 3, 4, 8]) * 1e-6
        high = low * [1.2, 1.3, 1.7, 1.1, 1.5]
        energies = [arrhenius(t, corner)["Ea_eV"] for corner in product(*zip(low, high))]
        np.testing.assert_allclose(bounds(t, low, high), [min(energies), max(energies)], atol=1e-12)

    def test_exclude_non_campaign_and_unmatched_temperatures(self):
        campaign = {"production_cohorts": {"a": {"reference": "z", "temperature_K": [600,700,800]}}}
        rows = [dict(reference="z", reference_grade="B", temperature_K=t, D_cm2_s=t,
                     display_low=t-1, display_high=t+1, display_interval="test")
                for t in (600,650,700,800)]
        row, = list(reference_sets(campaign, rows))
        self.assertEqual(row[1], "600/700/800")
        rows[0]["reference_grade"] = "C"
        with self.assertRaises(ValueError):
            list(reference_sets(campaign, rows))
