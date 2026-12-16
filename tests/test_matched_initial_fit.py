import unittest

from scripts.matched_initial_fit import panel


class MatchedInitialFitTests(unittest.TestCase):
    def test_intersection_only(self):
        temperatures = [500, 600, 700]
        values = {t: {"a": t * 1e-8, "b": t * t * 1e-11} for t in temperatures}
        values[500]["c"] = 1e-4
        rows = list(panel(values, temperatures))
        self.assertEqual([r["seeds"] for r in rows], ["a", "b", "a/b"])
        self.assertAlmostEqual(rows[2]["Ea_eV"], (rows[0]["Ea_eV"] + rows[1]["Ea_eV"]) / 2)

    def test_no_two_complete_series(self):
        with self.assertRaises(ValueError):
            list(panel({500: {"a": 1}, 600: {"a": 2}, 700: {"a": 3}}, [500, 600, 700]))
