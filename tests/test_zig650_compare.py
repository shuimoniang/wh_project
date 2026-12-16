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

    def test_reference_display_bounds(self):
        from scripts.zig650_compare import add_reference_bounds
        row = dict(temperature_K="650/700/800", Ea_eV=.17, reference_Ea_eV=.15,
                   seed_combination_Ea_min_eV=.14, seed_combination_Ea_max_eV=.21)
        ref = dict(reference="qi_zig2", temps_K="650/700/800", Ea_eV=.15,
                   envelope_min_eV=.12, envelope_max_eV=.18, envelope_type="display")
        add_reference_bounds([row], [ref])
        self.assertEqual(row["residual_dof"], 1)
        self.assertAlmostEqual(row["signed_error_envelope_min_eV"], -.04)
        self.assertAlmostEqual(row["signed_error_envelope_max_eV"], .09)
        with self.assertRaises(ValueError):
            add_reference_bounds([row], [dict(ref, Ea_eV=.16)])
