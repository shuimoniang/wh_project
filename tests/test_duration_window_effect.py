import unittest

from scripts.duration_window_effect import decompose


class DecompositionTests(unittest.TestCase):
    def test_known_factors(self):
        self.assertEqual(decompose(2, 6, 4, 12), (2, 3, 1))

    def test_nonseparable_effects(self):
        duration, window, interaction = decompose(2, 6, 4, 9)
        self.assertAlmostEqual(duration*window, 4.5)
        self.assertAlmostEqual(interaction, .75)

    def test_invalid_candidate(self):
        for value in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                decompose(1, value, 2, 3)
