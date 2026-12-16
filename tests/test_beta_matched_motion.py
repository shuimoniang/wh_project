import unittest

import numpy as np
from ase import Atoms

from scripts.beta_matched_motion import displacement


class CorrectedMotion(unittest.TestCase):
    def test_uniform_motion_and_relative_lithium_shift(self):
        atoms = Atoms("LiPS")
        pos = np.zeros((12, 3, 3))
        pos[10:] += [3, -1, 2]
        pos[10:, 0] += [1, 0, 0]
        got = displacement(pos, atoms)
        np.testing.assert_allclose(got[:, 1:], 0, atol=1e-12)
        np.testing.assert_allclose(got[:, 0], [[1, 0, 0]]*2, atol=1e-12)
