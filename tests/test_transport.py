import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import numpy as np
from ase import Atoms
from ase.build import bulk
from ase.calculators.emt import EMT
from ase.io import read, write
from numpy.testing import assert_allclose

from scripts.analyze_transport import analyze, arrhenius, trajectory_frames, transport_curves, unwrap, window_fit
from scripts.analyze_green_kubo import tracer_vacf
from scripts.run_pilot import run
from scripts.framework_rdf import partial_rdf
from scripts.framework_order import intensity, main as framework_order_main
from scripts.extract_xdatcar_segment import split_frames
from scripts.match_aimd import check_structure, displacement_records, exact_skip, reference_windows, shared_interval
from scripts.summarize_diffusion import group_records, paired_arrhenius, qualified_value
from scripts.site_hops import confirmed_transitions, site_assignments


class TransportTests(unittest.TestCase):
    def test_tracer_vacf_removes_shared_motion_and_matches_direct_dot_products(self):
        rng = np.random.default_rng(23)
        velocities = rng.normal(size=(48, 3, 3))
        lithium = np.array([True, True, False])
        relative, lab = tracer_vacf(velocities, lithium, np.array([7., 7., 32.]))
        shifted, _ = tracer_vacf(velocities + rng.normal(size=(48, 1, 3)), lithium, np.array([7., 7., 32.]))
        direct = velocities[:, :2] - velocities[:, 2:]
        lag = 5
        assert_allclose(relative, shifted, atol=1e-12)
        assert_allclose(relative[lag], np.sum(direct[:-lag] * direct[lag:], axis=2).mean(), atol=1e-12)
        assert_allclose(lab[lag], np.sum(velocities[:-lag, :2] * velocities[lag:, :2], axis=2).mean(), atol=1e-12)

    def test_matched_displacements_recover_framework_corrected_msd(self):
        frame = Atoms("Li2PS", cell=[12, 12, 12], pbc=True)
        positions = np.cumsum(np.random.default_rng(34).normal(size=(48, 4, 3)), axis=0)
        positions += np.arange(len(positions))[:, None, None] * np.array([0.4, 0.2, 0.1])
        lag = 6
        records = list(displacement_records(positions, frame, lag, 0.18, "aimd"))
        self.assertEqual(len(records), (len(positions) - lag) * 2)
        predicted = transport_curves(positions, frame.numbers == 3, frame.get_masses(), frame.cell.array)
        assert_allclose(np.mean([row[-1] ** 2 for row in records]), predicted["li_msd_A2"][lag], atol=1e-10)

    def test_reference_windows_keep_one_cadence_and_discard_incomplete_tail(self):
        frame = Atoms("LiS", cell=[10, 10, 10], pbc=True)
        positions = np.zeros((37, 2, 3))
        positions[:, 0, :] = np.arange(37)[:, None] * np.array([0.1, 0.2, 0.3])
        blocks = list(reference_windows(positions, frame, 0, 2, np.arange(6) * 0.03, 0.03, 0.16))
        total = [row for row in blocks if row["component"] == "li_msd_A2"]
        self.assertEqual([(row["start_original_frame"], row["end_original_frame"]) for row in total],
                         [(0, 10), (12, 22), (24, 34)])
        assert_allclose([row["log_slope"] for row in total], 2)

    def test_site_images_and_residence_filter(self):
        positions = np.array([[9.9, 0, 0], [10.1, 0, 0], [20.1, 0, 0]])
        ids, images = site_assignments(positions, np.zeros((1, 3)), np.full(3, 10.), 0.5)
        self.assertEqual(ids.tolist(), [0, 0, 0])
        self.assertEqual(images[:, 0].tolist(), [1, 1, 2])
        ids = np.array([0, 0, 1, 0, 0, -1, 1, 1])
        stationary_images = np.zeros((len(ids), 3), dtype=int)
        self.assertEqual(
            list(confirmed_transitions(ids, stationary_images, 2, 2)),
            [((0, 0, 0, 0), (1, 0, 0, 0), 4, 6)],
        )
        self.assertEqual(list(confirmed_transitions(ids, stationary_images, 2, 1)), [])

    def test_diffusion_release_requires_qc_and_scientific_review(self):
        review = {"structure_review": "pass", "transport_review": "pass", "evidence": "review.md"}
        pending = {"status": "insufficient_valid_blocks", "candidate_D_cm2_s": 3e-6}
        passed = {**pending, "status": "numeric_checks_pass"}
        self.assertEqual(qualified_value(pending, review), (None, "insufficient_valid_blocks"))
        self.assertEqual(qualified_value(passed, {}), (None, "scientific_review_pending"))
        self.assertEqual(qualified_value(passed, review), (3e-6, "released_per_seed"))

    def test_arrhenius_comparisons_use_only_shared_repeated_temperatures(self):
        rows = []
        reference = {}
        for temperature in (500, 600, 700, 800):
            value = np.exp(-0.2 / (8.617333262e-5 * temperature))
            reference["zig2", temperature] = value
            for model in ("chgnet", "mace"):
                seeds = (1729, 2718) if (temperature, model) != (500, "mace") else (1729,)
                rows.extend({
                    "reference_id": "zig2", "model": model, "temperature_K": temperature,
                    "seed": seed, "D_cm2_s": value * 2,
                } for seed in seeds)
        groups = group_records(rows)
        fits = list(paired_arrhenius(groups, reference))
        self.assertEqual(len(fits), 2)
        self.assertTrue(all(fit["temperature_K"] == "600/700/800" for fit in fits))
        assert_allclose([fit["Ea_eV"] for fit in fits], [0.2, 0.2])

    def test_unwrap_skew_cell(self):
        cell = np.array([[4., 0, 0], [2., 3., 0], [1., 0, 5.]])
        fractions = np.array([[0.90, 0.10, 0.95], [1.05, 0.05, 1.10], [1.18, -0.10, 1.15]])
        assert_allclose(unwrap((fractions[:, None, :] % 1) @ cell, cell)[:, 0], fractions @ cell)

    def test_static_and_uniform_drift(self):
        times = np.linspace(0, 10, 101)
        mask = np.array([True, False])
        positions = np.tile([[[0., 0, 0], [1., 1, 1]]], (len(times), 1, 1))
        for drift in (np.zeros_like(times), 2 * times):
            curves = transport_curves(positions + drift[:, None, None], mask, [7., 32.], np.eye(3))
            assert_allclose(curves["li_msd_A2"], 0, atol=1e-12)
            assert_allclose(curves["li_lab_msd_A2"], 3 * drift**2, atol=1e-10)
            self.assertIsNone(window_fit(times, curves["li_msd_A2"], 1, 3, 3))

    def test_anisotropic_random_walk(self):
        frame_dt = 0.05
        times = np.arange(1500) * frame_dt
        expected = np.array([0.10, 0.20, 0.65])
        axis = np.array([0.6, 0., 0.8])
        basis = np.array([[0.8, 0., -0.6], [0., 1., 0.], axis])
        random = np.random.default_rng(17)
        positions = np.zeros((len(times), 257, 3))
        increments = random.normal(size=(len(times) - 1, 256, 3)) * np.sqrt(2 * expected * frame_dt)
        positions[1:, :-1] = np.cumsum(increments @ basis, axis=0)
        mask = np.arange(257) < 256
        curves = transport_curves(positions, mask, np.ones(257), basis)
        total = curves["li_msd_A2"]
        parallel = curves["li_parallel_c_msd_A2"]
        perpendicular = curves["li_perpendicular_c_msd_A2"]
        assert_allclose(total, parallel + perpendicular, atol=1e-10)
        recovered = [
            window_fit(times, curve, 4, 14, dimensions)["candidate_D_cm2_per_s"]
            for curve, dimensions in ((total, 3), (parallel, 1), (perpendicular, 2))
        ]
        assert_allclose(recovered, 1e-4 * np.array([expected.mean(), expected[2], expected[:2].mean()]), rtol=0.10)

    def test_arrhenius(self):
        temperatures = np.array([500, 650, 700, 850])
        diffusivity = 0.1 * np.exp(-0.27 / (8.617333262e-5 * temperatures))
        self.assertAlmostEqual(arrhenius(temperatures, diffusivity)["Ea_eV"], 0.27)
        with self.assertRaises(ValueError):
            arrhenius(temperatures, [1, 0, 2, 3])

    def test_partial_rdf_density_normalization(self):
        frame = Atoms(
            "LiS2", positions=[[0, 0, 0], [1.5, 0, 0], [7, 7, 7]], cell=[10, 10, 10], pbc=True
        )
        rdf, radii = partial_rdf(frame, 3, 16, 4, 4)
        shell_volume = 4 * np.pi / 3 * (2**3 - 1**3)
        assert_allclose(radii, [0.5, 1.5, 2.5, 3.5])
        assert_allclose(rdf, [0, frame.cell.volume / (2 * shell_volume), 0, 0])

    def test_xdatcar_counter_reset_separates_runs(self):
        header = b"structure\n1\n5 0 0\n0 5 0\n0 0 5\nLi S\n1 1\n"
        frames = b"".join(
            f"Direct configuration= {step}\n0 0 0\n0.3 0 0\n".encode()
            for step in (10, 20, 30, 10, 20)
        )
        parsed_header, segments = split_frames(header + frames)
        self.assertEqual(b"".join(parsed_header), header)
        self.assertEqual([[step for step, _ in segment] for segment in segments], [[10, 20, 30], [10, 20]])
        with self.assertRaises(ValueError):
            split_frames(header + frames + b"Direct configuration= 30\n")

    def test_matching_cadence_and_periodic_start(self):
        self.assertEqual(shared_interval(10, 15), 30)
        self.assertEqual(shared_interval(10, 1.45), 290)
        self.assertEqual(exact_skip(2000, 10), 200)
        with self.assertRaises(ValueError):
            exact_skip(2000, 15)
        aimd = Atoms("LiS", positions=[[0.1, 0, 0], [1, 0, 0]], cell=[10, 10, 10], pbc=True)
        model = aimd.copy()
        model.positions[0, 0] += 10
        check_structure(aimd, model)
        model.positions[0, 0] += 0.01
        with self.assertRaises(ValueError):
            check_structure(aimd, model)

    def test_framework_coherence_is_periodic_and_translation_invariant(self):
        positions = np.array([[0.1, 0.2, 0.4], [0.6, 0.2, 0.4]])
        miller = np.array([[1, 0, 0], [2, 0, 0], [0, 1, 0]])
        fixed = intensity(positions, miller)
        assert_allclose(fixed, [0, 1, 1], atol=1e-14)
        moved = (positions + [0.8, 0.37, 0.6]) % 1
        assert_allclose(intensity(moved, miller), fixed, atol=1e-14)

    def test_framework_order_cli_records_reference_frame_and_lags(self):
        reference = Path(__file__).resolve().parents[1] / "results/smoke/vasp/XDATCAR"
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "order"
            with patch("sys.argv", ["framework_order", str(reference), str(output), "--stop-frame", "12", "--stride", "4"]):
                framework_order_main()
            table = np.loadtxt(output / "framework_order.csv", delimiter=",", skiprows=1)
            assert_allclose(table[:, 0], [0, 4, 8])
            assert_allclose(table[0, 1:], 1)

    def test_real_aimd(self):
        import json

        root = Path(__file__).resolve().parents[1]
        path = root / "results/smoke/vasp/XDATCAR"
        frames = read(path, ":")
        self.assertEqual(len(frames), 12)
        self.assertEqual(frames[0].get_chemical_formula(), "Ge2Li20P4S24")
        assert_allclose(frames[0].cell.cellpar(), [8.655, 8.811, 13.077, 90.07, 89.63, 89.52])
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "analysis"
            analyze(path, output, 2, "wrapped", 0)
            summary = json.loads((output / "transport.json").read_text())
            table = np.loadtxt(output / "msd.csv", delimiter=",", skiprows=1)
            self.assertEqual(summary["fit_status"], "sampling_insufficient")
            self.assertEqual(table[-1, 1], 1)
            assert_allclose(table[-1, 0], 0.022)
            assert_allclose(table[:, 2], table[:, 3] + table[:, 4], atol=1e-10)

    def test_restart_preserves_thermostat_and_frame_sequence(self):
        with tempfile.TemporaryDirectory() as temporary, patch("scripts.run_pilot.calculator", side_effect=lambda *_: EMT()):
            root = Path(temporary)
            structure = root / "structure.traj"
            write(structure, bulk("Cu", cubic=True))
            args = Namespace(
                model="chgnet", structure=structure, output=root / "whole", checkpoint=None,
                temperature=700, seed=1729, step_fs=1.0, stride=2, chunk=6, steps=12,
            )
            args.output.mkdir()
            run(args)
            whole = list(trajectory_frames(args.output))
            args.output = root / "split"
            args.output.mkdir()
            args.steps = 6
            run(args)
            args.steps = 12
            run(args)
            split = list(trajectory_frames(args.output))
            self.assertEqual(len(split), 7)
            assert_allclose([frame.positions for frame in whole], [frame.positions for frame in split], atol=1e-13)
            assert_allclose([frame.get_momenta() for frame in whole], [frame.get_momenta() for frame in split], atol=1e-13)


if __name__ == "__main__":
    unittest.main()
