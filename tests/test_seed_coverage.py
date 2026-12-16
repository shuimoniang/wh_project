import unittest
from itertools import product

from scripts.seed_coverage import MATERIALS, MODELS, SEEDS, coverage


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(reference_id=ref, model=m, temperature_K=t, seed=s,
                          qc="qc", D_cm2_s="", status="inconsistent_blocks")
                     for ref, (_, temps) in MATERIALS.items()
                     for m, t, s in product(MODELS, temps, SEEDS)]

    def test_unmatched_group(self):
        for row in self.rows[:2]:
            row.update(D_cm2_s="1e-5", status="released_per_seed")
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            coverage(self.rows, [])
        group = dict(self.rows[0], seeds="2718/1729")
        self.assertEqual(coverage(self.rows, [group])[0][4], 2)
        group["seeds"] = "1729/3141"
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            coverage(self.rows, [group])

    def test_duplicate_or_missing(self):
        for rows in (self.rows[:-1], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                coverage(rows, [])
