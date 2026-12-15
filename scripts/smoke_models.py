import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np
from ase import units
from ase.io import read
from ase.io.trajectory import Trajectory
from ase.md.nose_hoover_chain import NoseHooverChainNVT
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary


def calculator(model, checkpoint, backend="default"):
    if model == "mace":
        if backend == "fastatomstruct":
            os.environ["FASTATOMSTRUCT_NO_TELEMETRY"] = "1"
            from fastatomstruct.calc import MACECalculatorASE

            return MACECalculatorASE(
                str(checkpoint), backend="rust", device="cpu", default_dtype="float32"
            )
        from mace.calculators import MACECalculator

        return MACECalculator(
            model_paths=str(checkpoint), device="cpu", default_dtype="float32"
        )
    if model == "chgnet":
        from chgnet.model import CHGNet, CHGNetCalculator

        potential = CHGNet.load(model_name="0.3.0", use_device="cpu")
        return CHGNetCalculator(model=potential, use_device="cpu")

    from m3gnet.models import M3GNet, M3GNetCalculator, Potential

    potential = Potential(M3GNet.load("MP-2021.2.8-EFS"))
    return M3GNetCalculator(potential, compute_stress=False)


def main():
    parser = argparse.ArgumentParser(description="Run a 50-step CPU compatibility check.")
    parser.add_argument("model", choices=["mace", "chgnet", "m3gnet"])
    parser.add_argument("structure", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    args = parser.parse_args()
    if args.model == "mace" and not args.checkpoint:
        parser.error("mace requires the original MP-0 medium checkpoint")

    structure = read(args.structure)
    structure.calc = calculator(args.model, args.checkpoint)
    forces = structure.get_forces()
    energy = float(structure.get_potential_energy())
    if forces.shape != (len(structure), 3) or not np.isfinite(forces).all() or not np.isfinite(energy):
        raise ValueError("Invalid initial energy or forces")

    MaxwellBoltzmannDistribution(structure, temperature_K=700, rng=np.random.default_rng(1729))
    Stationary(structure)
    dynamics = NoseHooverChainNVT(
        structure, timestep=units.fs, temperature_K=700, tdamp=100 * units.fs
    )
    args.output.mkdir(parents=True, exist_ok=False)
    temperatures = [structure.get_temperature()]
    dynamics.attach(lambda: temperatures.append(structure.get_temperature()))
    with Trajectory(args.output / "smoke.traj", "w", structure) as trajectory:
        dynamics.attach(trajectory.write)
        dynamics.run(10)
        start = perf_counter()
        dynamics.run(40)
        elapsed = perf_counter() - start
    if not np.isfinite(structure.get_forces()).all():
        raise ValueError("Nonfinite final forces")
    result = {
        "model": args.model,
        "structure": str(args.structure),
        "atom_count": len(structure),
        "seed": 1729,
        "timestep_fs": 1,
        "target_temperature_K": 700,
        "initial_energy_eV": energy,
        "initial_max_abs_force_eV_per_A": float(abs(forces).max()),
        "warmup_steps": 10,
        "timed_steps": 40,
        "trajectory_stride_steps": 1,
        "elapsed_seconds_including_trajectory_writes": elapsed,
        "timed_steps_temperature_range_K": [min(temperatures[11:]), max(temperatures[11:])],
        "final_temperature_K": temperatures[-1],
    }
    (args.output / "smoke.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
