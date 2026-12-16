import unittest

from scripts.duration_blocks import metrics


class DurationTests(unittest.TestCase):
    def test_joint_and_separate_failures(self):
        def check(high, low):
            return metrics([{"D_candidate_cm2_s": d, "log_slope": a}
                            for d, a in [(1, 1), (1, low), (high, 1.2)]])[-1]

        self.assertEqual(check(1.29, .8), "pass")
        self.assertEqual(check(1.31, .8), "spread")
        self.assertEqual(check(1.29, .79), "alpha")
        self.assertEqual(check(1.31, .79), "spread+alpha")
        self.assertEqual(check(None, .8), "missing")
