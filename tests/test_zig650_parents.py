import unittest

from scripts.zig650_parents import IDS, freeze, inspect_parent


class ExtensionParents(unittest.TestCase):
    def test_reject_incomplete_or_duplicate(self):
        rows = [dict(run_id=k) for k in sorted(IDS)]
        for reviews in [rows[:1], rows[:2] + rows[:1]]:
            with self.assertRaises(ValueError):
                freeze(rows, reviews)

    def test_reject_wrong_cohort(self):
        with self.assertRaises(ValueError):
            inspect_parent("crysf_650K_chgnet_1729", {})
