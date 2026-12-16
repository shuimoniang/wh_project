import unittest

from scripts.stage_tables import activation


class StageTables(unittest.TestCase):
    def test_insufficient_pair_does_not_use_single_model_fit(self):
        data = [dict(reference_id="qi_zig2", model=m, temperature_K=t, reference_grade="B",
                     D_geomean_cm2_s=t*1e-8, reference_D_cm2_s=t*1e-8)
                for t in (500, 700, 800) for m in ("chgnet", "mace") if m == "chgnet" or t != 500]
        results = list(activation(data))
        self.assertEqual(len(results), 18)
        fitted, = [r for r in results if "Ea_eV" in r]
        self.assertEqual(fitted["scope"], "single_model")
        self.assertEqual(fitted["absolute_error_eV"], 0)
        for row in results:
            if row["scope"] == "paired":
                self.assertNotIn("Ea_eV", row)

    def test_common_three_pending_review(self):
        data = [dict(reference_id="qi_zig2", model=m, temperature_K=t, reference_grade="B",
                     D_geomean_cm2_s=t*1e-8, reference_D_cm2_s=t*1e-8)
                for t in (500, 700, 800) for m in ("chgnet", "mace")]
        pairs = [r for r in activation(data) if r["scope"] == "paired" and "Ea_eV" in r]
        self.assertEqual(len(pairs), 2)
        self.assertTrue(all(r["status"] == "requires_mechanism_review" for r in pairs))
