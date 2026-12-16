import unittest

import numpy as np

from scripts.direct_window_audit import direct


class DirectTests(unittest.TestCase):
    def test_all_origins_and_particle_mean(self):
        points = np.zeros((4, 2, 3))
        points[:, 0, 0] = [0, 1, 3, 6]
        points[:, 1, 1:] = np.arange(4)[:, None]
        expected = [(1+4+9+6)/6, (9+25+16)/4, (36+18)/2]
        np.testing.assert_allclose(list(direct(points, [1, 2, 3])), expected)
        np.testing.assert_allclose(list(direct(points + 100, [1, 2, 3])), expected)
