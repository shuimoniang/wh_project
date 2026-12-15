import argparse
import json
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions, save_msd
from .check_diffusion_blocks import block_diagnostics
from .check_framework import sulfur_shells
from .experiment_inventory import completed_steps
from .framework_order import intensity, strong_vectors
from .run_pilot import sha256


def temperatures(run, stride, equilibration, total):
    selected = []
    for chunk in sorted(run.glob("chunk-*")):
        metadata = json.loads((chunk / "chunk.json").read_text())
        start, end = metadata["start_step"], metadata["end_step"]
        steps = range(start + stride, end + 1, stride)
        observed = metadata["temperature_K"]
        if len(steps) != len(observed):
            raise ValueError(f"Incorrect temperature count in {chunk}")
        selected.extend(temp for step, temp in zip(steps, observed) if equilibration < step <= total)
        if end >= total:
            break
    if len(selected) != (total - equilibration) // stride or not np.isfinite(selected).all():
        raise ValueError("Missing or non-finite production temperatures")
    return np.asarray(selected)


def structure_diagnostics(frame, positions, skip, frame_fs):
    interval = max(1, round(50 / frame_fs))
    lithium = frame.numbers == 3
    framework = ~lithium
    cell_inverse = np.linalg.inv(frame.cell.array)
    peaks, reference = strong_vectors(positions[0, framework] @ cell_inverse)
    shell, _ = sulfur_shells(frame)
    state = frame.copy()
    coherent = []
    consecutive = np.zeros(len(shell), dtype=int)
    longest = np.zeros(len(shell), dtype=int)
    for position in positions[skip::interval]:
        state.set_positions(position)
        coherent.append(intensity(position[framework] @ cell_inverse, peaks).sum() / reference.sum())
        neighbors, _ = sulfur_shells(state)
        changed = np.any(np.sort(neighbors, axis=1) != np.sort(shell, axis=1), axis=1)
        consecutive = np.where(changed, consecutive + 1, 0)
        longest = np.maximum(longest, consecutive)
    median_order = float(np.median(coherent))
    persistence = float(max(0, int(max(longest)) - 1) * interval * frame_fs / 1000)
    return {
        "stride_fs": interval * frame_fs,
        "median_framework_coherent_ratio": median_order,
        "max_persistent_shell_change_ps": persistence,
        "structural_risk_flag": bool(median_order < 0.35 or persistence >= 0.5),
    }


def long_range_displacements(frame, positions, frame_fs):
    frames_per_window = round(10000 / frame_fs)
    if not np.isclose(frames_per_window * frame_fs, 10000):
        raise ValueError("Frame cadence must divide the fixed 10 ps displacement window")
    lithium = frame.numbers == 3
    window_anchors = positions[::frames_per_window]
    displacement = np.diff(window_anchors, axis=0)
    drift = np.average(displacement[:, ~lithium], axis=1, weights=frame.get_masses()[~lithium])
    corrected = displacement[:, lithium] - drift[:, None]
    return [float(value) for value in np.mean(np.linalg.norm(corrected, axis=2) >= 5, axis=1)]


def main():
    parser = argparse.ArgumentParser(description="Evaluate one fully committed run against the locked numeric protocol")
    parser.add_argument("run", type=Path)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    campaign = json.loads(args.campaign.read_text())
    equilibration, production = campaign["equilibration_steps"], campaign["production_steps"]
    endpoint = equilibration + production
    metadata = json.loads((args.run / "run.json").read_text())
    stride = metadata["stride"]
    timestep = metadata["step_fs"]
    if timestep != campaign["start_step_fs"] or any(count % stride for count in (equilibration, production)):
        raise ValueError("The trajectory does not match the production integration/sampling protocol")
    if completed_steps(args.run) < endpoint:
        raise ValueError("Production checkpoint is incomplete")
    if sha256(Path(metadata["structure"])) != metadata["structure_sha256"]:
        raise ValueError("The saved reference structure differs from the run manifest")
    frame_fs = timestep * stride
    skip, stop = equilibration // stride, endpoint // stride + 1
    mode = metadata["coordinate_mode"]
    frame, positions = read_positions(args.run, mode, stop)
    observed = temperatures(args.run, stride, equilibration, endpoint)
    target = metadata["temperature_K"]
    average = float(np.mean(observed))
    blocks, block_status = block_diagnostics(frame, positions, skip, frame_fs / 1000, 5, 10)
    structure = structure_diagnostics(frame, positions, skip, frame_fs)
    fractions = long_range_displacements(frame, positions[skip:], frame_fs)
    transport = save_msd(args.run, args.output, frame_fs, mode, skip, frame, positions)
    main_fit = transport["windows"]["li_msd_A2"][1]
    flags = []
    if abs(average / target - 1) > 0.05:
        flags.append("temperature_out_of_range")
    if transport["fit_status"] == "sampling_insufficient":
        flags.append("msd_window_insufficient")
    if block_status != "passes_within_trajectory_diagnostic":
        flags.append(block_status)
    if sum(fraction >= 0.25 for fraction in fractions) < 2:
        flags.append("insufficient_long_range_displacements")
    status = flags[0] if flags else "numeric_checks_pass"
    summary = {
        "run": str(args.run),
        "temperature_K": target,
        "equilibration_steps": equilibration,
        "total_steps": endpoint,
        "temperature_mean_K": average,
        "temperature_sample_sd_K": float(np.std(observed, ddof=1)),
        "status": status,
        "numeric_flags": flags,
        "candidate_D_cm2_s": main_fit["candidate_D_cm2_per_s"] if main_fit else None,
        "block_status": block_status, "blocks": blocks,
        "long_range_fraction_per_10ps": fractions,
        "structure_diagnostic": structure,
    }
    (args.output / "production_qc.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
