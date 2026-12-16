import unittest

from scripts.pending_evidence import pending
from scripts.queue_budget import register


class QueueTests(unittest.TestCase):
    def test_duplicate_prevented(self):
        with self.assertRaises(ValueError):
            register({"run": "one"}, "run", "two")

    def test_skip_extension_of_same_seed(self):
        rows = [dict(id="run", target="110000", queue="beta_lower"),
                dict(id="run", target="210000", queue="mace700")]
        self.assertEqual(str(pending(rows)["run"]), "results/beta_lower_qc/run/production_qc.json")
        with self.assertRaises(ValueError):
            pending(rows + rows)

    def test_supplement_separate_from_main(self):
        import json
        from pathlib import Path
        from scripts.queue_budget import supplement

        config = json.loads(Path("configs/zig650.json").read_text())
        self.assertEqual(len(supplement(config, set())), 9)
        with self.assertRaises(ValueError):
            supplement(config, {"qi_zig2_650K_mace_1729"})

    def test_separate_evidence_roots(self):
        key = "qi_zig2_650K_mace_1729"
        rows = [dict(id=key, target="110000", queue="zig650"),
                dict(id="run", target="110000", queue="beta_lower")]
        self.assertEqual(set(pending(rows)), {"run"})
        self.assertEqual(set(pending(rows, True)), {key})
        self.assertEqual(str(pending(rows, True)[key]), f"results/zig650_qc/{key}/production_qc.json")
        with self.assertRaises(ValueError):
            pending(rows + rows, True)
