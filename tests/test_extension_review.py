import unittest
import numpy as np
from scripts.analyze_transport import mean_msd
from scripts.extension_review import within_halves


class ExtensionReview(unittest.TestCase):
    def test_no_crossing_matches_direct_pairs(self):
        xyz = np.random.default_rng(1729).normal(size=(41, 2, 3)).cumsum(axis=0)
        halves = [xyz[:21], xyz[20:]]
        observed = within_halves(*[mean_msd(h) for h in halves])
        for lag in range(1,21):
            direct = np.concatenate([h[lag:] - h[:-lag] for h in halves])
            self.assertAlmostEqual(observed[lag], np.mean(np.sum(direct**2, axis=-1)), places=9)

    def test_unequal_halves_rejected(self):
        with self.assertRaises(ValueError):
            within_halves(np.ones(21),np.ones(20))

    def test_incomplete_or_duplicated_extension_rejected(self):
        from scripts.extension_snapshot import replace_group
        for seeds in ([1729,2718], [1729,2718,2718]):
            with self.assertRaisesRegex(ValueError, "full independent triplet"):
                replace_group([], [], [{"seed": s} for s in seeds], None, [])

    def test_shell_event_spans_keep_last_sample_and_interruptions(self):
        from scripts.shell_events import events
        self.assertEqual(list(events(np.array([1,1,0,1,0,1,1]))), [(0,2),(3,4),(5,7)])
        self.assertEqual(list(events(np.zeros(3))), [])


class BoundaryPairs(unittest.TestCase):
    def test_boundary_endpoints_are_not_crossing_pairs(self):
        from scripts.crossing_review import split

        pos = np.zeros((9, 1, 3))
        pos[:, 0, 0] = np.arange(9)**2
        within, crossing = split(pos, 3)
        np.testing.assert_array_equal(crossing, [21**2, 27**2])
        np.testing.assert_array_equal(within, [9**2, 15**2, 33**2, 39**2])
