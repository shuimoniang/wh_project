import unittest
from pathlib import Path

from scripts.hardware_runtime import records


@unittest.skipUnless(Path("results/gpu_timing/mace_700/run.json").is_file(), "requires migrated timing evidence")
class HardwareTimingTests(unittest.TestCase):
    def test_hardware_and_units(self):
        rows = list(records(Path("results")))
        self.assertEqual(len(rows), 10)
        for row in rows:
            self.assertAlmostEqual(row["ps_per_hour"] * row["seconds_per_ps"], 3600)
            self.assertAlmostEqual(row["seconds_per_ps"] * row["step_fs"], row["median_s_per_step"] * 1000)
            if row["scope"] == "GPU_scheduling":
                self.assertEqual(row["timed_steps"], 150)
                self.assertEqual(row["BO_AIMD_speed_ratio_per_ps"], "")
                self.assertEqual(row["BO_AIMD_speed_ratio_per_step"], "")
            elif row["model"] != "vasp":
                self.assertAlmostEqual(row["BO_AIMD_speed_ratio_per_step"],
                                       rows[0]["median_s_per_step"] / row["median_s_per_step"])
                self.assertAlmostEqual(row["BO_AIMD_speed_ratio_per_step"], row["BO_AIMD_speed_ratio_per_ps"])
