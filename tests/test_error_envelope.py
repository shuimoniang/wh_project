import unittest
from scripts.error_envelope import bounds


class ErrorEnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(status="released_per_seed", seed=str(i), D_cm2_s=x)
                     for i, x in enumerate((1, 2, 4))]
        self.group = dict(seeds="0/1/2", reference_display_low_cm2_s=.5, reference_D_cm2_s=1,
                          reference_display_high_cm2_s=2, D_geomean_cm2_s=2,
                          D_min_cm2_s=1, D_max_cm2_s=4, relative_error=1,
                          reference_display_interval="example")

    def test_pairs_and_failed_seed(self):
        result = bounds(self.group, self.rows + [{"status": "inconsistent_blocks"}])
        self.assertEqual(result["pair_count"], 3)
        self.assertAlmostEqual(result["pair_low"], 2**.5/2)
        self.assertAlmostEqual(result["pair_high"], 8**.5/.5)
        self.assertEqual(result["single_low"], .5)
        self.assertEqual(result["single_high"], 8)

    def test_duplicate_missing_or_stale(self):
        for rows in [self.rows + self.rows[:1], self.rows[:2]]:
            with self.assertRaises(ValueError):
                bounds(self.group, rows)
        with self.assertRaises(ValueError):
            bounds(dict(self.group, relative_error=2), self.rows)

    def test_two_seeds_one_pair(self):
        group = dict(self.group, seeds="0/2")
        result = bounds(group, self.rows[::2])
        self.assertEqual(result["pair_count"], 1)
        self.assertEqual(result["pair_low"], 1)
