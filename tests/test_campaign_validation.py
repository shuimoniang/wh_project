import json
import tempfile
import unittest
from pathlib import Path
from scripts.validate_campaign import unique, validate


class CampaignValidation(unittest.TestCase):
    def test_duplicate_physical_seed_across_devices(self):
        condition = ({"reference": "qi_zig2"}, 700, "mace", 3141)
        with self.assertRaises(ValueError):
            unique([("a", *condition, Path("cpu")), ("b", *condition, Path("gpu"))])

    def test_device_backend_and_seed(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            for device, backend, seed in [("cpu","default",1), ("cuda","fastatomstruct",1),
                                          ("cuda","default",2)]:
                (run/"run.json").write_text(json.dumps(dict(device=device, backend=backend, seed=seed)))
                with self.assertRaises(ValueError):
                    validate(run, {"seed": 1}, True)

    def test_seed_spread_includes_failed_seed_and_equality(self):
        from scripts.seed_sensitivity import ratios
        rows = [dict(id=f"case_{i}", risk=i == 2, candidate_90_cm2_s=v,
                     candidate_100_cm2_s=w) for i, (v,w) in enumerate([(1,1),(1.1,1.2),(1.6,1.5)])]
        self.assertEqual(list(ratios(rows)), [["case", 3, True, 1.6, 1.5, True]])
        rows[2]["candidate_100_cm2_s"] = None
        self.assertIsNone(list(ratios(rows))[0][-1])

    def test_prefix_fork_is_rejected_even_when_manifest_matches(self):
        from scripts.validate_campaign import verified_prefix
        from scripts.run_pilot import sha256
        with tempfile.TemporaryDirectory() as folder:
            parent, run = [Path(folder)/name for name in ("old","new")]
            for directory in (parent,run):
                chunk = directory/"chunk-000000500"
                chunk.mkdir(parents=True)
                (chunk/"chunk.json").write_text('{"start_step": 0, "end_step": 500}')
                (chunk/"thermostat.npz").write_bytes(b"state")
                (chunk/"trajectory.traj").write_bytes(b"frames")
            (parent/"run.json").write_text("{}")
            lineage = dict(cpu_directory=str(parent), cpu_manifest_sha256=sha256(parent/"run.json"),
                           cpu_end_step=500, cuda_first_step=501, target_step=110000)
            (run/"run.json").write_text(json.dumps(dict(lineage=lineage)))
            verified_prefix(run,parent,500)
            (run/"chunk-000000500"/"thermostat.npz").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError,"Forked prefix"):
                verified_prefix(run,parent,500)
