import unittest

import numpy as np

from scripts.beta_seed_evidence import ion_statistics


class BetaEvidenceTests(unittest.TestCase):
    def test_mass_weighted_drift_and_five_angstrom_boundary(self):
        pos = np.zeros((3, 4, 3))
        pos[:, :, 0] = np.arange(3)[:, None] * np.array([8, 3, 0, 4])
        means, fraction = ion_statistics(pos, np.array([3, 3, 15, 16]), np.array([1, 1, 1, 3]), 1)
        np.testing.assert_allclose(means, [25, 0])
        np.testing.assert_allclose(fraction, [1, 0])


class RigidControlTests(unittest.TestCase):
    def test_rigid_fit_removes_bond_stretch(self):
        from scripts.beta_registry import rigid_vectors

        initial = np.array([[[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]], float)
        rotated = initial @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])
        np.testing.assert_allclose(rigid_vectors(initial, 1.3 * rotated), rotated, atol=1e-10)
