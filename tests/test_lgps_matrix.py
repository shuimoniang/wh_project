import unittest
from itertools import product

from scripts.lgps_matrix import MODELS, TEMPS, SEEDS, classify, index


class MatrixTests(unittest.TestCase):
    def test_exact_coverage(self):
        rows = [dict(reference_id="qi_zig2", model=m, temperature_K=t, seed=s,
                     run_id=f"qi_zig2_{t}K_{m}_{s}") for m, t, s in product(MODELS, TEMPS, SEEDS)]
        self.assertEqual(len(index(rows)), 45)
        for invalid in (rows[1:], rows + rows[:1], rows[:-1] + rows[:1]):
            with self.assertRaises(ValueError):
                index(invalid)

    def test_double_flag_survives_primary_status(self):
        row = dict(numerical_status="inconsistent_blocks", status="inconsistent_blocks",
                   structural_risk="True", D_cm2_s="")
        self.assertEqual(classify(row), "both")
        with self.assertRaises(ValueError):
            classify(dict(row, status="released_per_seed", D_cm2_s="1e-5"))
