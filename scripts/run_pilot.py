import argparse
import fcntl
import hashlib
import json
import os
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from ase import units
from ase.io import read
from ase.io.trajectory import Trajectory
from ase.md.nose_hoover_chain import NoseHooverChainNVT
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary

from .smoke_models import calculator, device_info


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        return digest.hexdigest()


def parameters(args):
    package = {"mace": "mace-torch", "chgnet": "chgnet", "m3gnet": "m3gnet"}[args.model]
    parameters = {
        "model": args.model,
        "package_version": version(package),
        "ase_version": version("ase"),
        "structure": str(args.structure),
        "structure_sha256": sha256(args.structure),
        "checkpoint_sha256": sha256(args.checkpoint) if args.checkpoint else None,
        "temperature_K": args.temperature,
        "seed": args.seed,
        "step_fs": args.step_fs,
        "tdamp_fs": 100,
        "stride": args.stride,
        "chunk": args.chunk,
        "coordinate_mode": "continuous",
        "cpu_ids": sorted(os.sched_getaffinity(0)),
    }
    if getattr(args, "backend", "default") == "fastatomstruct":
        parameters.update(
            backend="fastatomstruct",
            package_version=version("fastatomstruct"),
            xla_cpu_version=version("fastatomstruct-xla-cpu"),
        )
    if getattr(args, "lineage", None):
        parameters["lineage"] = args.lineage
    parameters.update(device_info(args.model, getattr(args, "device", "cpu")))
    return parameters


def run_chunk(atoms, dynamics, folder, start_step, count, stride):
    with TemporaryDirectory(dir=folder, prefix=".writing-") as staging:
        staging = Path(staging)
        temperatures = []
        started = perf_counter()
        with Trajectory(staging / "trajectory.traj", "w", atoms) as trajectory:
            if start_step == 0:
                trajectory.write()
            for _ in range(count // stride):
                dynamics.run(stride)
                energy = atoms.get_potential_energy()
                temperature = atoms.get_temperature()
                if not np.isfinite([energy, temperature]).all():
                    raise ValueError(f"Nonfinite energy or temperature at step {dynamics.nsteps}")
                temperatures.append(float(temperature))
                trajectory.write()
        elapsed = perf_counter() - started
        np.savez(
            staging / "thermostat.npz",
            eta=dynamics._thermostat._eta,
            p_eta=dynamics._thermostat._p_eta,
        )
        stats = {
            "start_step": start_step,
            "end_step": start_step + count,
            "elapsed_seconds_with_sampling": elapsed,
            "temperature_K": temperatures,
        }
        (staging / "chunk.json").write_text(json.dumps(stats) + "\n")
        staging.rename(folder / f"chunk-{start_step + count:09d}")
    print(json.dumps({**stats, "temperature_K": [min(temperatures), max(temperatures)]}), flush=True)


def run(args):
    manifest = parameters(args)
    manifest_path = args.output / "run.json"
    if manifest["ase_version"] != "3.26.0":
        raise ValueError("Checkpoint state layout is pinned to ASE 3.26.0")
    if manifest_path.exists():
        if json.loads(manifest_path.read_text()) != manifest:
            raise ValueError("Run configuration or inputs differ from the stored manifest")
    else:
        scratch = manifest_path.with_suffix(".tmp")
        scratch.write_text(json.dumps(manifest, indent=2) + "\n")
        scratch.replace(manifest_path)

    chunks = sorted(args.output.glob("chunk-*"))
    start_step = 0
    for chunk in chunks:
        record = json.loads((chunk / "chunk.json").read_text())
        if record["start_step"] != start_step or chunk.name != f"chunk-{record['end_step']:09d}":
            raise ValueError("Checkpoint sequence is not contiguous")
        start_step = record["end_step"]
    if start_step >= args.steps:
        return

    if chunks:
        atoms = read(chunks[-1] / "trajectory.traj", index=-1)
    else:
        atoms = read(args.structure)
        MaxwellBoltzmannDistribution(atoms, temperature_K=args.temperature, rng=np.random.default_rng(args.seed))
        Stationary(atoms)
    atoms.calc = calculator(args.model, args.checkpoint, manifest.get("backend", "default"), manifest.get("device", "cpu"))
    dynamics = NoseHooverChainNVT(
        atoms, timestep=args.step_fs * units.fs, temperature_K=args.temperature, tdamp=100 * units.fs
    )
    dynamics.nsteps = start_step
    if chunks:
        with np.load(chunks[-1] / "thermostat.npz") as thermostat:
            dynamics._thermostat._eta[:] = thermostat["eta"]
            dynamics._thermostat._p_eta[:] = thermostat["p_eta"]
    for step in range(start_step, args.steps, args.chunk):
        run_chunk(atoms, dynamics, args.output, step, min(args.chunk, args.steps - step), args.stride)


def main():
    parser = argparse.ArgumentParser(description="Run a checkpointed fixed-cell NVT pilot")
    parser.add_argument("model", choices=["mace", "chgnet", "m3gnet"])
    parser.add_argument("structure", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--backend", choices=["default", "fastatomstruct"], default="default")
    parser.add_argument("--steps", type=int, required=True)
    parser.add_argument("--temperature", type=float, default=700)
    parser.add_argument("--seed", type=int, default=1729)
    parser.add_argument("--step-fs", type=float, default=1.0)
    parser.add_argument("--stride", type=int, default=10)
    parser.add_argument("--chunk", type=int, default=500)
    args = parser.parse_args()
    if (
        min(args.steps, args.chunk, args.stride) < 1
        or args.steps % args.stride or args.chunk % args.stride
        or not np.isfinite([args.step_fs, args.temperature]).all()
        or min(args.step_fs, args.temperature) <= 0
        or (args.model == "mace" and args.checkpoint is None)
        or (args.backend != "default" and (args.model != "mace" or args.device != "cpu"))
    ):
        parser.error("Invalid integration lengths, temperature, timestep or checkpoint")
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(args)


if __name__ == "__main__":
    main()
