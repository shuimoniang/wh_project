import unittest
from scripts.summarize_diffusion import apply_seed_gate

class SeedGateTest(unittest.TestCase):
    def test_failed_block_still_counts(self):
        rows = [dict(reference_id="a", model="m", temperature_K=700, run_id=i,
                     D_cm2_s=d, status="inconsistent_blocks" if d is None else "released_per_seed")
                for i,d in enumerate([6.53, None, 8.00])]
        apply_seed_gate(rows, {0:6.53, 1:5.01, 2:8.00})
        self.assertEqual(rows[1]["status"], "inconsistent_blocks")
        self.assertTrue(all(row["D_cm2_s"] is None for row in rows))

    def test_risk_is_not_physical_failure(self):
        from scripts.summarize_diffusion import qualified_value
        qc = dict(status="numeric_checks_pass", candidate_D_cm2_s=1.e-5,
                  structure_diagnostic={"structural_risk_flag": True})
        self.assertEqual(qualified_value(qc, {}), (None, "structural_review_required"))
        self.assertEqual(qualified_value(qc, {"structure_review": "structure_risk"}),
                         (None, "structural_review_required"))
        qc["status"] = "inconsistent_blocks"
        self.assertEqual(qualified_value(qc, {}), (None, "inconsistent_blocks"))
