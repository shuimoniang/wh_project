import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
from ase.io import read
from mace.calculators import MACECalculator


def evaluate(calculator, snapshots):
    durations = []
    results = []
    for snapshot in snapshots:
        start = perf_counter()
        snapshot = snapshot.copy()
        snapshot.calc = calculator
        results.append((snapshot.get_potential_energy(), snapshot.get_forces(), snapshot.get_stress()))
        durations.append(perf_counter() - start)
    return np.asarray(durations), results


def comparison(structure, reference, accelerated):
    random = np.random.default_rng(2718)
    snapshots = [structure.copy()]
    for _ in range(8):
        snapshot = structure.copy()
        snapshot.positions += random.normal(scale=0.005, size=snapshot.positions.shape)
        snapshots.append(snapshot)
    ref_times, ref_data = evaluate(reference, snapshots)
    opt_times, opt_data = evaluate(accelerated, snapshots)
    energy = np.asarray([abs(ref[0] - opt[0]) / len(structure) for ref, opt in zip(ref_data, opt_data)])
    force = np.asarray([np.max(np.abs(ref[1] - opt[1])) for ref, opt in zip(ref_data, opt_data)])
    stress = np.asarray([np.max(np.abs(ref[2] - opt[2])) for ref, opt in zip(ref_data, opt_data)])
    agreement = np.concatenate([energy, force, stress])
    passed = bool(
        np.isfinite(agreement).all() and np.max(energy) <= 5e-5
        and np.max(force) <= 2e-4 and np.max(stress) <= 1e-4
    )
    return {
        "atoms": len(structure),
        "max_abs_energy_difference_eV_per_atom": float(np.max(energy)),
        "max_abs_force_difference_eV_per_A": float(np.max(force)),
        "max_abs_stress_difference_eV_per_A3": float(np.max(stress)),
        "parity_pass": passed,
        "torch_seconds_per_evaluation": ref_times.tolist(),
        "rust_seconds_per_evaluation": opt_times.tolist(),
        "median_speed_ratio_excluding_first_two": float(np.median(ref_times[2:]) / np.median(opt_times[2:])),
    }


def main():
    os.environ["FASTATOMSTRUCT_NO_TELEMETRY"] = "1"
    from fastatomstruct.calc import MACECalculatorASE

    parser = argparse.ArgumentParser(description="Check same-checkpoint MACE inference on two CPU backends")
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("structures", type=Path, nargs="+")
    args = parser.parse_args()
    reference = MACECalculator(model_paths=str(args.checkpoint), device="cpu", default_dtype="float32")
    accelerated = MACECalculatorASE(
        str(args.checkpoint), backend="rust", device="cpu", default_dtype="float32"
    )
    summary = {
        "checkpoint": str(args.checkpoint),
        "cpu_ids": sorted(os.sched_getaffinity(0)),
        "mace_torch": version("mace-torch"),
        "fastatomstruct": version("fastatomstruct"),
        "xla_cpu": version("fastatomstruct-xla-cpu"),
        "structures": {},
    }
    for filepath in args.structures:
        summary["structures"][str(filepath)] = comparison(read(filepath), reference, accelerated)
    with args.output.open("x") as handle:
        json.dump(summary, handle, indent=2)


if __name__ == "__main__":
    main()
