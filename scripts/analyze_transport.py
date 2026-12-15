import argparse
import json
from itertools import islice
from pathlib import Path

import numpy as np
from ase.geometry import find_mic
from ase.io import iread
from scipy.stats import linregress
from tidynamics import msd as fft_msd


ANGSTROM2_PER_PS_TO_CM2_PER_S = 1e-4
BOLTZMANN_EV_PER_K = 8.617333262e-5


def unwrap(positions, cell):
    steps = np.diff(positions, axis=0)
    vectors = steps.reshape(-1, 3)
    for start in range(0, len(vectors), 4096):
        batch = vectors[start : start + 4096]
        batch[:] = find_mic(batch, cell, pbc=True)[0]
    continuous = positions.copy()
    continuous[1:] = positions[0] + np.cumsum(steps, axis=0)
    return continuous


def trajectory_frames(path):
    if not path.is_dir():
        yield from iread(path, index=":")
        return
    expected_start = 0
    manifest = json.loads((path / "run.json").read_text())
    for chunk in sorted(path.glob("chunk-*")):
        record = json.loads((chunk / "chunk.json").read_text())
        start, end = record["start_step"], record["end_step"]
        if start != expected_start or end <= start or (end - start) % manifest["stride"]:
            raise ValueError("Trajectory chunks are not contiguous")
        count = (end - start) // manifest["stride"] + (start == 0)
        frames = list(iread(chunk / "trajectory.traj", index=":"))
        if len(frames) != count:
            raise ValueError(f"Trajectory frame count disagrees with {chunk.name}")
        yield from frames
        expected_start = end


def read_positions(path, coordinate_mode, stop_frame=None):
    frames = iter(islice(trajectory_frames(path), stop_frame))
    first = next(frames, None)
    if first is None or not first.pbc.all() or first.cell.rank != 3:
        raise ValueError("A nonempty trajectory with a fully periodic 3D cell is required")
    positions = [first.positions]
    for frame in frames:
        if not (
            np.array_equal(frame.numbers, first.numbers)
            and np.array_equal(frame.pbc, first.pbc)
            and np.allclose(frame.cell, first.cell, rtol=0, atol=1e-7)
        ):
            raise ValueError("The atom order, elements, PBC and cell must remain fixed")
        positions.append(frame.positions)
    positions = np.asarray(positions)
    if stop_frame is not None and len(positions) != stop_frame:
        raise ValueError("Trajectory ends before the requested exclusive frame limit")
    if len(positions) < 2 or not np.isfinite(positions).all():
        raise ValueError("At least two frames with finite coordinates are required")
    if coordinate_mode == "wrapped":
        positions = unwrap(positions, first.cell)
    return first, positions


def mean_msd(positions):
    displacements = positions - positions[0]
    curves = [fft_msd(displacements[:, index]) for index in range(positions.shape[1])]
    mean = np.mean(curves, axis=0)
    mean[0] = 0
    return mean


def framework_center_displacement(positions, lithium, masses):
    if not lithium.any() or lithium.all():
        raise ValueError("Structure must contain both Li and framework atoms")
    framework = ~lithium
    displacement = positions[:, framework] - positions[0, framework]
    return np.average(displacement, weights=np.asarray(masses)[framework], axis=1)


def transport_curves(positions, lithium, masses, cell):
    drift = framework_center_displacement(positions, lithium, masses)
    positions = positions - positions[0]
    corrected = positions - drift[:, None, :]
    axis = cell[2] / np.linalg.norm(cell[2])
    parallel = corrected[:, lithium] @ axis
    perpendicular = corrected[:, lithium] - parallel[..., None] * axis
    return {
        "li_msd_A2": mean_msd(corrected[:, lithium]),
        "li_parallel_c_msd_A2": mean_msd(parallel[..., None]),
        "li_perpendicular_c_msd_A2": mean_msd(perpendicular),
        "li_lab_msd_A2": mean_msd(positions[:, lithium]),
        "framework_msd_A2": mean_msd(corrected[:, ~lithium]),
        "framework_drift_squared_A2": np.sum(drift**2, axis=1),
    }


def window_fit(lag_ps, values, low_ps, high_ps, dimensions):
    selected = (lag_ps >= low_ps) & (lag_ps <= high_ps) & (lag_ps > 0)
    times, msd_values = lag_ps[selected], values[selected]
    if len(times) < 5 or np.any(msd_values <= 1e-12):
        return None
    linear = linregress(times, msd_values)
    return {
        "lag_ps": [float(times[0]), float(times[-1])],
        "points": len(times),
        "log_slope": linregress(np.log(times), np.log(msd_values)).slope,
        "slope_A2_per_ps": linear.slope,
        "candidate_D_cm2_per_s": (
            linear.slope * ANGSTROM2_PER_PS_TO_CM2_PER_S / (2 * dimensions)
            if linear.slope > 0
            else None
        ),
    }


def arrhenius(temperature_K, diffusivity):
    temperature_K, diffusivity = np.asarray(temperature_K), np.asarray(diffusivity)
    if (
        temperature_K.ndim != 1
        or temperature_K.shape != diffusivity.shape
        or len(np.unique(temperature_K)) < 3
        or not np.all(np.isfinite(temperature_K) & (temperature_K > 0))
        or not np.all(np.isfinite(diffusivity) & (diffusivity > 0))
    ):
        raise ValueError("Arrhenius requires at least three distinct positive temperatures and positive D")
    fit = linregress(1.0 / temperature_K, np.log(diffusivity))
    return {
        "Ea_eV": -BOLTZMANN_EV_PER_K * fit.slope,
        "slope_standard_error_eV": BOLTZMANN_EV_PER_K * fit.stderr,
    }


def analyze(path, output, frame_dt_fs, coordinate_mode, skip_frames, stop_frame=None):
    if not np.isfinite(frame_dt_fs) or frame_dt_fs <= 0 or skip_frames < 0:
        raise ValueError("Frame interval must be positive and skip count nonnegative")
    if path.is_dir():
        manifest = json.loads((path / "run.json").read_text())
        if not np.isclose(frame_dt_fs, manifest["step_fs"] * manifest["stride"]):
            raise ValueError("Requested frame interval differs from the run manifest")
        if coordinate_mode != manifest["coordinate_mode"]:
            raise ValueError("Requested coordinate convention differs from the run manifest")
    if stop_frame is not None and stop_frame < skip_frames + 2:
        raise ValueError("At least two frames must remain inside the requested frame range")
    structure, positions = read_positions(path, coordinate_mode, stop_frame)
    return save_msd(path, output, frame_dt_fs, coordinate_mode, skip_frames, structure, positions)


def save_msd(path, output, frame_dt_fs, coordinate_mode, skip_frames, structure, positions):
    positions = positions[skip_frames:]
    if len(positions) < 2:
        raise ValueError("At least two frames must remain after equilibration")
    curves = transport_curves(
        positions, structure.numbers == 3, structure.get_masses(), structure.cell.array
    )
    lags = np.arange(len(positions)) * frame_dt_fs / 1000
    windows = {}
    for name, dimensions in (
        ("li_msd_A2", 3),
        ("li_parallel_c_msd_A2", 1),
        ("li_perpendicular_c_msd_A2", 2),
    ):
        windows[name] = [
            window_fit(lags, curves[name], max(1.0, low * lags[-1]), high * lags[-1], dimensions)
            for low, high in ((0.05, 0.20), (0.10, 0.25), (0.15, 0.30))
        ]
    total = windows["li_msd_A2"]
    main_fit = total[1]
    suitable = (
        main_fit is not None
        and main_fit["candidate_D_cm2_per_s"] is not None
        and 0.8 <= main_fit["log_slope"] <= 1.2
        and all(
            fit is not None
            and fit["candidate_D_cm2_per_s"] is not None
            and abs(fit["candidate_D_cm2_per_s"] / main_fit["candidate_D_cm2_per_s"] - 1) <= 0.30
            for fit in total
        )
    )
    output.mkdir(parents=True, exist_ok=False)
    np.savetxt(
        output / "msd.csv",
        np.column_stack([lags, len(positions) - np.arange(len(positions)), *curves.values()]),
        delimiter=",",
        header=",".join(["lag_ps", "time_origins", *curves]),
        comments="",
    )
    summary = {
        "input": str(path),
        "frames": len(positions),
        "atoms": len(structure),
        "frame_dt_fs": frame_dt_fs,
        "skip_frames": skip_frames,
        "stop_frame": skip_frames + len(positions),
        "coordinate_mode": coordinate_mode,
        "cell_A": structure.cell.array.tolist(),
        "reference_frame": "mass-weighted framework center of mass",
        "fit_status": "candidate_requires_sampling_validation" if suitable else "sampling_insufficient",
        "windows": windows,
    }
    (output / "transport.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Analyze fixed-cell lithium tracer trajectories")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frame-dt-fs", type=float, required=True)
    parser.add_argument("--coordinates", choices=["wrapped", "continuous"], required=True)
    parser.add_argument("--skip-frames", type=int, default=0)
    parser.add_argument("--stop-frame", type=int, help="Exclusive upper frame index")
    args = parser.parse_args()
    analyze(args.trajectory, args.output, args.frame_dt_fs, args.coordinates, args.skip_frames, args.stop_frame)


if __name__ == "__main__":
    main()
