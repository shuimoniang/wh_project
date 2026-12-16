import unittest

from scripts.matched_direction import matched


class TestMatchedDirection(unittest.TestCase):
    def setUp(self):
        self.groups = [dict(reference_id="qi_zig2", model=m, temperature_K=t, seeds="1729/2718")
                       for t, m in [("700", "mace"), ("700", "chgnet"), ("900", "chgnet")]]
        self.rows = [dict(g, seed=s, status="released_per_seed")
                     for g in self.groups for s in g["seeds"].split("/")]

    def test_only_shared_temperatures(self):
        self.assertEqual(list(matched(self.rows, self.groups)), self.rows[:4])

    def test_repeated_seed(self):
        with self.assertRaises(ValueError):
            list(matched(self.rows + [self.rows[0]], self.groups))

    def test_missing_or_held_seed(self):
        self.rows[0]["status"] = "inconsistent_blocks"
        with self.assertRaises(ValueError):
            list(matched(self.rows, self.groups))
