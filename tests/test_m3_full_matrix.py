import unittest
from scripts.m3_full_matrix import GRIDS, SEEDS, matrix


class FullGridTests(unittest.TestCase):
    def test_complete_unique_and_qualified(self):
        rows = [dict(reference_id=ref, temperature_K=t, seed=s, model="m3gnet", qc="record")
                for ref, temps in GRIDS.items() for t in temps for s in SEEDS]
        self.assertEqual(len(matrix(rows)), 30)
        for invalid in [rows[:-1], rows + rows[:1], rows[:-1] + [dict(rows[-1], qc="")]]:
            with self.assertRaises(ValueError):
                matrix(invalid)
