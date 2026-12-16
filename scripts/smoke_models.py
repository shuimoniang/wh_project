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


def device_info(model, device):
    if device == "cpu":
        return {}
    if device != "cuda":
        raise ValueError(device)
    if model == "m3gnet":
        import tensorflow as tf
        tf.config.experimental.enable_tensor_float_32_execution(False)
        gpus = tf.config.get_visible_devices("GPU")
        if len(gpus) != 1:
            raise RuntimeError("Expected one visible TensorFlow GPU")
        tf.config.experimental.set_memory_growth(gpus[0], True)
        return dict(device=device, framework=tf.__version__,
                    gpu=tf.config.experimental.get_device_details(gpus[0]).get("device_name", gpus[0].name))
    import torch
    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        raise RuntimeError("Expected one visible CUDA GPU")
    return dict(device=device, framework=str(torch.__version__), cuda=torch.version.cuda,
                gpu=torch.cuda.get_device_name(0))


def calculator(model, checkpoint, backend="default", device="cpu"):
    if device == "cuda" and backend != "default":
        raise ValueError("The validated fastatomstruct backend is CPU only")
    if model == "m3gnet" and device == "cpu":
        os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
    calc = build_calculator(model, checkpoint, backend, device)
    if device == "cuda" and model != "m3gnet":
        net = calc.models[0] if model == "mace" else calc.model
        if not next(net.parameters()).is_cuda:
            raise RuntimeError("Model weights were not placed on CUDA")
    return calc


def build_calculator(model, checkpoint, backend, device):
    if model == "mace":
        if backend == "fastatomstruct":
            os.environ["FASTATOMSTRUCT_NO_TELEMETRY"] = "1"
            from fastatomstruct.calc import MACECalculatorASE

            return MACECalculatorASE(
                str(checkpoint), backend="rust", device="cpu", default_dtype="float32"
            )
        from mace.calculators import MACECalculator

        return MACECalculator(
            model_paths=str(checkpoint), device=device, default_dtype="float32"
        )
    if model == "chgnet":
        from chgnet.model import CHGNet, CHGNetCalculator

        potential = CHGNet.load(model_name="0.3.0", use_device=device, check_cuda_mem=False)
        return CHGNetCalculator(model=potential, use_device=device, check_cuda_mem=False)

    from m3gnet.models import M3GNet, M3GNetCalculator, Potential

    network = M3GNet.load("MP-2021.2.8-EFS")
    potential = Potential(network)
    calc = M3GNetCalculator(potential, compute_stress=False)
    if device == "cuda":
        # TensorFlow restores lazy layers at the first evaluation.
        calculate = calc.calculate
        def checked_calculate(*args, **kwargs):
            result = calculate(*args, **kwargs)
            if not any("GPU:" in v.device for v in network.trainable_variables):
                raise RuntimeError("M3GNet trainable variables were not placed on GPU")
            calc.calculate = calculate
            return result
        calc.calculate = checked_calculate
    return calc


def main():
    parser = argparse.ArgumentParser(description="Run a 50-step compatibility check.")
    parser.add_argument("model", choices=["mace", "chgnet", "m3gnet"])
    parser.add_argument("structure", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    args = parser.parse_args()
    if args.model == "mace" and not args.checkpoint:
        parser.error("mace requires the original MP-0 medium checkpoint")

    structure = read(args.structure)
    hardware = device_info(args.model, args.device)
    structure.calc = calculator(args.model, args.checkpoint, device=args.device)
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
        **hardware,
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
