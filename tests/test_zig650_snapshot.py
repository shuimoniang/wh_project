import unittest

from scripts.zig650_snapshot import STRUCTURE, validate_matrix


class SupplementMatrixTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(run_id=f"qi_zig2_650K_{m}_{s}", model=m, seed=s, structure=STRUCTURE,
                          stage="production_candidate", reference_id="qi_zig2", temperature_K="650",
                          step_fs="1", equilibration_steps="10000", target_total_steps="110000")
                     for m in ("mace", "chgnet", "m3gnet") for s in ("1729", "2718", "3141")]

    def test_complete_matrix(self):
        validate_matrix(self.rows)

    def test_wrong_structure_or_temperature_or_seed(self):
        for field, value in (("structure", "crysf"), ("temperature_K", "700"), ("seed", "2718")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_matrix([dict(self.rows[0], **{field:value}), *self.rows[1:]])

    def test_duplicate_and_missing(self):
        for rows in (self.rows[:-1], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                validate_matrix(rows)
