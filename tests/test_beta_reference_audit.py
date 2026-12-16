import unittest

from scripts.beta_reference_audit import reference


class ReferenceTests(unittest.TestCase):
    def test_convert_and_envelope(self):
        rows = [dict(D_tr_A2_per_ps=d, D_tr_relative_error=e, trajectory_ps=t)
                for d, e, t in [(0.0342, .11, 600), (.0258, .09, 780), (.0263, .05, 626)]]
        mean, low, high, shortest, longest = reference(rows)
        self.assertAlmostEqual(mean, 2.876666666666667e-6, places=14)
        self.assertAlmostEqual(low, 2.3478e-6, places=14)
        self.assertAlmostEqual(high, 3.7962e-6, places=14)
        self.assertEqual((shortest, longest), (600, 780))
