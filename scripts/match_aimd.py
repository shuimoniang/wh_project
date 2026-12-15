import argparse
import csv
import json
from fractions import Fraction
from math import lcm
from pathlib import Path

import numpy as np
from ase.geometry import find_mic

from .analyze_transport import framework_center_displacement, read_positions, transport_curves, window_fit


DIFFUSION_COMPONENTS = (
    ("li_msd_A2", 3), ("li_parallel_c_msd_A2", 1), ("li_perpendicular_c_msd_A2", 2),
)


def shared_interval(left_fs, right_fs):
    left, right = (Fraction(str(value)) for value in (left_fs, right_fs))
    if min(left, right) <= 0:
        raise ValueError("Frame intervals must be positive")
    denominator = lcm(left.denominator, right.denominator)
    return Fraction(lcm(int(left * denominator), int(right * denominator)), denominator)


def exact_skip(skip_fs, frame_fs):
    skipped = Fraction(str(skip_fs)) / Fraction(str(frame_fs))
    if skipped < 0 or skipped.denominator != 1:
        raise ValueError("Each equilibration exclusion must be a nonnegative multiple of the frame interval")
    return int(skipped)


def check_structure(aimd, model):
    if not (
        np.array_equal(aimd.numbers, model.numbers)
        and np.array_equal(aimd.pbc, model.pbc)
        and np.allclose(aimd.cell, model.cell, atol=1e-7, rtol=0)
    ):
        raise ValueError("Reference and model differ in atomic ordering, PBC or cell")
    distances = find_mic(model.positions - aimd.positions, aimd.cell, pbc=aimd.pbc)[1]
    if np.max(distances) > 1e-6:
        raise ValueError("Model does not start from the reference coordinates")


def reference_windows(positions, frame, first_frame, stride, lags, low, high):
    width = len(lags) * stride
    last_offset = (len(lags) - 1) * stride
    for start in range(first_frame, len(positions) - last_offset, width):
        stop = start + last_offset + 1
        curves = transport_curves(positions[start:stop:stride], frame.numbers == 3, frame.get_masses(), frame.cell.array)
        for component, dimensions in DIFFUSION_COMPONENTS:
            fit = window_fit(lags, curves[component], low, high, dimensions)
            yield {
                "start_original_frame": start, "end_original_frame": stop - 1,
                "component": component, "fit_lag_low_ps": fit["lag_ps"][0] if fit else "",
                "fit_lag_high_ps": fit["lag_ps"][1] if fit else "", "log_slope": fit["log_slope"] if fit else "",
                "slope_A2_per_ps": fit["slope_A2_per_ps"] if fit else "",
                "candidate_D_cm2_per_s": fit["candidate_D_cm2_per_s"] if fit else "",
            }


def displacement_records(positions, frame, lag_steps, lag_ps, dataset):
    lithium = frame.numbers == 3
    drift = framework_center_displacement(positions, lithium, frame.get_masses())
    corrected = positions[:, lithium] - positions[0, lithium] - drift[:, None, :]
    shift = corrected[lag_steps:] - corrected[:-lag_steps]
    magnitudes = np.linalg.norm(shift, axis=2)
    indices = np.flatnonzero(lithium)
    for origin, values in enumerate(magnitudes):
        for atom_index, distance in zip(indices, values):
            yield dataset, lag_ps, origin, int(atom_index), float(distance)


def main():
    parser = argparse.ArgumentParser(description="Compare matching AIMD and MLIP trajectories over equal physical windows")
    parser.add_argument("aimd", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--aimd-frame-fs", type=float, required=True)
    parser.add_argument("--aimd-temperature-k", type=float, required=True)
    parser.add_argument("--aimd-skip-fs", type=float, default=0)
    parser.add_argument("--model-skip-fs", type=float, required=True)
    parser.add_argument("--duration-fs", type=float, required=True)
    parser.add_argument("--lag-low-ps", type=float, required=True)
    parser.add_argument("--lag-high-ps", type=float, required=True)
    parser.add_argument("--reference-windows", action="store_true", help="Also fit disjoint equal-duration AIMD windows")
    parser.add_argument("--displacement-lag-fs", type=int, action="append", default=[], help="Save per-Li displacements at this lag")
    args = parser.parse_args()
    if not 0 < args.lag_low_ps < args.lag_high_ps <= args.duration_fs / 3000:
        parser.error("Specify a positive fit window ending within one third of the matched duration")

    configuration = json.loads((args.run / "run.json").read_text())
    if configuration["temperature_K"] != args.aimd_temperature_k:
        parser.error("Reference and model temperatures differ")
    model_fs = Fraction(str(configuration["step_fs"])) * configuration["stride"]
    reference_fs = Fraction(str(args.aimd_frame_fs))
    spacing = shared_interval(reference_fs, model_fs)
    intervals = Fraction(str(args.duration_fs)) / spacing
    if intervals.denominator != 1:
        parser.error(f"Duration must be an exact multiple of the common {float(spacing)} fs frame interval")
    displacement_lags = sorted(set(args.displacement_lag_fs))
    if any(lag <= 0 or lag > args.duration_fs / 3 or Fraction(lag) % spacing for lag in displacement_lags):
        parser.error("Displacement lags must be positive multiples of the common cadence, within one third of the window")

    aimd_step, model_step = int(spacing / reference_fs), int(spacing / model_fs)
    aimd_begin = exact_skip(args.aimd_skip_fs, reference_fs)
    model_begin = exact_skip(args.model_skip_fs, model_fs)
    aimd_end = aimd_begin + int(intervals) * aimd_step + 1
    model_end = model_begin + int(intervals) * model_step + 1
    aimd, ref_positions = read_positions(args.aimd, "wrapped", None if args.reference_windows else aimd_end)
    if len(ref_positions) < aimd_end:
        parser.error("The AIMD trajectory does not contain the requested first window")
    model, model_positions = read_positions(args.run, configuration["coordinate_mode"], model_end)
    check_structure(aimd, model)

    ref_sample = ref_positions[aimd_begin:aimd_end:aimd_step]
    model_sample = model_positions[model_begin::model_step]
    ref = transport_curves(ref_sample, aimd.numbers == 3, aimd.get_masses(), aimd.cell.array)
    pred = transport_curves(model_sample, model.numbers == 3, model.get_masses(), model.cell.array)
    lag_ps = np.arange(int(intervals) + 1) * float(spacing) / 1000
    fits = {}
    for key, dimensions in DIFFUSION_COMPONENTS:
        fits[key] = {
            label: window_fit(lag_ps, curves[key], args.lag_low_ps, args.lag_high_ps, dimensions)
            for label, curves in (("aimd", ref), ("model", pred))
        }
    args.output.mkdir(parents=True, exist_ok=False)
    np.savetxt(
        args.output / "matched_msd.csv",
        np.column_stack([lag_ps, len(lag_ps) - np.arange(len(lag_ps)), *ref.values(), *pred.values()]),
        delimiter=",", comments="",
        header=",".join(
            ["lag_ps", "time_origins"]
            + [f"{label}_{key}" for label, curves in (("aimd", ref), ("model", pred)) for key in curves]
        ),
    )
    summary = {
        "aimd": str(args.aimd),
        "model_run": str(args.run),
        "temperature_K": configuration["temperature_K"],
        "aimd_skip_ps": args.aimd_skip_fs / 1000,
        "model_skip_ps": args.model_skip_fs / 1000,
        "sampled_duration_ps": args.duration_fs / 1000,
        "shared_frame_spacing_fs": float(spacing),
        "matched_frame_count": len(lag_ps),
        "status": "exploratory_requires_sampling_validation",
        "fits": fits,
    }
    (args.output / "matched_transport.json").write_text(json.dumps(summary, indent=2) + "\n")
    if displacement_lags:
        with (args.output / "matched_displacements.csv").open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["dataset", "lag_ps", "time_origin_index", "atom_index", "displacement_A"])
            for lag in displacement_lags:
                for positions, frame, label in ((ref_sample, aimd, "aimd"), (model_sample, model, "model")):
                    writer.writerows(displacement_records(positions, frame, int(Fraction(lag) / spacing), lag / 1000, label))
    if args.reference_windows:
        windows = list(reference_windows(
            ref_positions, aimd, aimd_begin, aimd_step, lag_ps, args.lag_low_ps, args.lag_high_ps,
        ))
        with (args.output / "reference_windows.csv").open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(windows[0]))
            writer.writeheader()
            writer.writerows(windows)


if __name__ == "__main__":
    main()
