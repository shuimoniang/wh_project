import argparse
import csv
import json
from fractions import Fraction
from itertools import groupby
from pathlib import Path

import numpy as np
from ase.io import read
from scipy.spatial import cKDTree

from .analyze_transport import read_positions
from .match_aimd import check_structure, exact_skip


def site_assignments(positions, centers, lengths, radius):
    wrapped_centers = centers % lengths
    tree = cKDTree(wrapped_centers, boxsize=lengths)
    distance, indices = tree.query(positions % lengths)
    image = np.rint((positions - wrapped_centers[indices]) / lengths).astype(int)
    indices[distance > radius] = -1
    return indices, image


def confirmed_transitions(indices, images, min_dwell_frames, max_gap_frames):
    keys = [
        (int(site), *(int(value) for value in image)) if site >= 0 else None
        for site, image in zip(indices, images)
    ]
    previous = None
    offset = 0
    for key, sequence in groupby(keys):
        length = sum(1 for _ in sequence)
        start = offset
        offset += length
        if key is None or length < min_dwell_frames:
            continue
        if previous is not None:
            old_key, old_end = previous
            if key != old_key and start - old_end + 1 <= max_gap_frames:
                yield old_key, key, old_end - 1, start
        previous = key, offset


def record_hops(positions, centers, lengths, site_ids, frame_fs, radius, dwell_fs, gap_fs):
    assignments, images = site_assignments(positions, centers, lengths, radius)
    dwell_frames = int(np.ceil(dwell_fs / frame_fs)) + 1
    gap_frames = int(np.floor(gap_fs / frame_fs))
    wrapped = centers % lengths
    rows = []
    for ion in range(positions.shape[1]):
        for origin, target, depart, arrive in confirmed_transitions(
            assignments[:, ion], images[:, ion], dwell_frames, gap_frames
        ):
            origin_site, target_site = origin[0], target[0]
            translation = np.asarray(target[1:]) - origin[1:]
            displacement = wrapped[target_site] - wrapped[origin_site] + translation * lengths
            rows.append({
                "li_index": ion,
                "site_from": int(site_ids[origin_site]),
                "site_to": int(site_ids[target_site]),
                "cell_dx": int(translation[0]), "cell_dy": int(translation[1]), "cell_dz": int(translation[2]),
                "depart_ps": depart * frame_fs / 1000,
                "arrive_ps": arrive * frame_fs / 1000,
                "abs_displacement_c_A": float(abs(displacement[2])),
                "displacement_ab_A": float(np.linalg.norm(displacement[:2])),
            })
    summary = {
        "capture_radius_A": radius,
        "minimum_residence_fs": dwell_fs,
        "maximum_transition_gap_fs": gap_fs,
        "assignment_coverage": float(np.mean(assignments >= 0)),
        "events": len(rows),
        "lithium_ions_with_events": len({row["li_index"] for row in rows}),
        "events_dominant_c": sum(row["abs_displacement_c_A"] > row["displacement_ab_A"] for row in rows),
        "events_per_li_ps": len(rows) / (positions.shape[1] * (len(positions) - 1) * frame_fs / 1000),
        "mean_ions_per_site": dict(zip(
            (str(int(site)) for site in site_ids),
            (np.bincount(assignments[assignments >= 0], minlength=len(site_ids)) / len(positions)).tolist(),
        )),
    }
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description="Count persistent Li site transitions against a published periodic map")
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("map", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--map-structure", type=Path, required=True)
    parser.add_argument("--frame-fs", type=float, required=True)
    parser.add_argument("--coordinates", choices=["wrapped", "continuous"], required=True)
    parser.add_argument("--sample-fs", type=float, default=30)
    parser.add_argument("--skip-fs", type=float, default=0)
    parser.add_argument("--duration-fs", type=float, required=True)
    args = parser.parse_args()
    settings = [args.frame_fs, args.sample_fs, args.duration_fs]
    if not np.isfinite(settings).all() or min(settings) <= 0:
        parser.error("Frame cadence and duration must be finite and positive")
    stride = exact_skip(args.sample_fs, args.frame_fs)
    skip = exact_skip(args.skip_fs, args.frame_fs)
    windows = Fraction(str(args.duration_fs)) / Fraction(str(args.sample_fs))
    if windows.denominator != 1:
        parser.error("Duration must be a multiple of the common sample cadence")
    if args.trajectory.is_dir():
        config = json.loads((args.trajectory / "run.json").read_text())
        if not (
            args.frame_fs == config["step_fs"] * config["stride"]
            and args.coordinates == config["coordinate_mode"]
        ):
            parser.error("Frame spacing and coordinate mode must match the run manifest")

    stop = skip + int(windows) * stride + 1
    frame, full = read_positions(args.trajectory, args.coordinates, stop)
    check_structure(read(args.map_structure), frame)
    if not np.allclose(frame.cell.array, np.diag(frame.cell.lengths()), atol=1e-8, rtol=0):
        parser.error("The published map requires an orthorhombic aligned cell")
    map_data = np.loadtxt(args.map, ndmin=2)
    centers, ids = map_data[:, 1:4], map_data[:, 0]
    if len(np.unique(ids)) != len(ids) or not np.isfinite(centers).all():
        parser.error("Expected finite centers and unique site labels")
    lithium = frame.numbers == 3
    if not lithium.any() or lithium.all():
        parser.error("The structure must have Li and framework atoms")
    sample = full[skip::stride]
    drift = np.average(
        sample[:, ~lithium] - full[0, ~lithium], axis=1, weights=frame.get_masses()[~lithium]
    )
    positions = sample[:, lithium] - drift[:, None, :]
    args.output.mkdir(parents=True, exist_ok=False)
    checks = []
    for radius, dwell in ((0.8, 150), (0.7, 180), (1.0, 120)):
        rows, summary = record_hops(positions, centers, frame.cell.lengths(), ids, args.sample_fs, radius, dwell, 300)
        checks.append(summary)
        if radius == 0.8:
            with (args.output / "site_transitions.csv").open("x", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "li_index", "site_from", "site_to", "cell_dx", "cell_dy", "cell_dz",
                    "depart_ps", "arrive_ps", "abs_displacement_c_A", "displacement_ab_A",
                ])
                writer.writeheader()
                writer.writerows(rows)
    (args.output / "site_hops.json").write_text(json.dumps({
        "input": str(args.trajectory), "sites": str(args.map), "map_structure": str(args.map_structure), "skip_fs": args.skip_fs,
        "duration_fs": args.duration_fs, "sample_fs": args.sample_fs,
        "diagnostic": "residence-based events relative to fixed AIMD sites; sensitivity, not D",
        "checks": checks,
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
