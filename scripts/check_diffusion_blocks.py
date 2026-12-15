import argparse
import csv
import json
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions, transport_curves, window_fit


def main():
    parser = argparse.ArgumentParser(description="Check Li slope agreement across disjoint time blocks")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--skip-frames", type=int, default=0)
    parser.add_argument("--stop-frame", type=int)
    parser.add_argument("--frame-dt-fs", type=float)
    parser.add_argument("--coordinates", choices=["wrapped", "continuous"])
    parser.add_argument("--lag-low-ps", type=float, required=True)
    parser.add_argument("--lag-high-ps", type=float, required=True)
    args = parser.parse_args()
    if not 0 < args.lag_low_ps < args.lag_high_ps or args.skip_frames < 0:
        parser.error("Lag bounds and equilibration exclusion must be valid")

    if args.trajectory.is_dir():
        metadata = json.loads((args.trajectory / "run.json").read_text())
        frame_dt_fs = metadata["step_fs"] * metadata["stride"]
        coordinate_mode = metadata["coordinate_mode"]
        if (args.frame_dt_fs is not None and args.frame_dt_fs != frame_dt_fs) or (
            args.coordinates is not None and args.coordinates != coordinate_mode
        ):
            parser.error("Frame metadata must agree with the run manifest")
    else:
        frame_dt_fs, coordinate_mode = args.frame_dt_fs, args.coordinates
        if frame_dt_fs is None or coordinate_mode is None:
            parser.error("A raw input file requires --frame-dt-fs and --coordinates")
    if not np.isfinite(frame_dt_fs) or frame_dt_fs <= 0:
        parser.error("Frame interval must be finite and positive")
    frame_dt_ps = frame_dt_fs / 1000
    frame, positions = read_positions(args.trajectory, coordinate_mode, args.stop_frame)
    indices = np.arange(args.skip_frames, len(positions))
    if len(indices) < 6:
        parser.error("At least six production frames are required")

    results, status = block_diagnostics(frame, positions, args.skip_frames, frame_dt_ps, args.lag_low_ps, args.lag_high_ps)
    with args.output.open("x") as stream:
        writer = csv.DictWriter(stream, fieldnames=[*results[0], "lag_low_ps", "lag_high_ps", "status"])
        writer.writeheader()
        for row in results:
            writer.writerow({**row, "lag_low_ps": args.lag_low_ps, "lag_high_ps": args.lag_high_ps, "status": status})


def block_diagnostics(frame, positions, skip_frames, frame_dt_ps, lag_low_ps, lag_high_ps):
    results = []
    indices = np.arange(skip_frames, len(positions))
    blocks = np.array_split(indices, 3)
    for block in blocks:
        lags = np.arange(len(block)) * frame_dt_ps
        fits = {}
        if lag_high_ps <= lags[-1] / 3:
            curves = transport_curves(positions[block], frame.numbers == 3, frame.get_masses(), frame.cell.array)
            for name, curve, dimension in (
                ("total", "li_msd_A2", 3), ("parallel", "li_parallel_c_msd_A2", 1),
                ("perpendicular", "li_perpendicular_c_msd_A2", 2),
            ):
                fits[name] = window_fit(lags, curves[curve], lag_low_ps, lag_high_ps, dimension)
        total, parallel, perpendicular = (fits.get(name) for name in ("total", "parallel", "perpendicular"))
        results.append({
            "start_frame": int(block[0]),
            "end_frame": int(block[-1]),
            "D_candidate_cm2_s": None if total is None else total["candidate_D_cm2_per_s"],
            "log_slope": None if total is None else total["log_slope"],
            "D_c_candidate_cm2_s": None if parallel is None else parallel["candidate_D_cm2_per_s"],
            "log_slope_c": None if parallel is None else parallel["log_slope"],
            "D_perpendicular_candidate_cm2_s": None if perpendicular is None else perpendicular["candidate_D_cm2_per_s"],
            "log_slope_perpendicular": None if perpendicular is None else perpendicular["log_slope"],
        })
    candidates = [row["D_candidate_cm2_s"] for row in results]
    status = "insufficient_valid_blocks"
    if all(candidate is not None for candidate in candidates):
        median = np.median(candidates)
        if all(abs(candidate / median - 1) <= 0.30 for candidate in candidates) and all(
            0.8 <= row["log_slope"] <= 1.2 for row in results
        ):
            status = "passes_within_trajectory_diagnostic"
        else:
            status = "inconsistent_blocks"
    return results, status


if __name__ == "__main__":
    main()
