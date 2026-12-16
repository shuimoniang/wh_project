import unittest
from itertools import product

from scripts.zig650_compare import checked, compare


class SupplementTests(unittest.TestCase):
    def test_missing_and_foreign(self):
        with self.assertRaises(ValueError):
            list(checked([{"reference_id": "crysf"}], [650]))

    def test_minimum_common_points(self):
        temps = [650, 700, 800]
        rows = [dict(reference_id="qi_zig2", model=m, temperature_K=t, seed=s, D_cm2_s=t*1e-8)
                for t, m, s in product(temps, ("mace", "chgnet"), (1729, 2718))]
        ref = {("qi_zig2", t): t*1e-8 for t in temps}
        fits = [r for r in compare(rows, ref, "with") if "Ea_eV" in r]
        self.assertEqual({r["model"] for r in fits}, {"mace", "chgnet"})
        self.assertTrue(all(r["temperature_K"] == "650/700/800" for r in fits))
        rows[0]["D_cm2_s"] = None
        self.assertFalse(any("Ea_eV" in r for r in compare(rows, ref, "with")))
