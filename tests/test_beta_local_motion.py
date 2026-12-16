import unittest

import numpy as np

from scripts.beta_local_motion import local_pairs


class LocalPairsTest(unittest.TestCase):
    def test_equal_center_weight_excluding_changed_and_empty_shells(self):
        x, y = local_pairs(np.array([0, 0, 1, 3]), np.array([1., 9., 100., 2.]),
                           np.array([True, False, True, True]), np.array([11., 22., 33., 44.]))
        np.testing.assert_array_equal(x, [11., 44.])
        np.testing.assert_array_equal(y, [5., 2.])
