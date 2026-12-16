"""Replay a stored interval without writing or extending any production trajectory."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase import units
from ase.io import read
from ase.md.nose_hoover_chain import NoseHooverChainNVT

from .smoke_models import calculator, device_info
from .run_pilot import sha256


def compare(frame, calc):
    atoms = frame.copy()
    atoms.calc = calc
    delta = atoms.get_forces() - frame.get_forces()
    energy = abs(atoms.get_potential_energy() - frame.get_potential_energy()) / len(atoms)
    return atoms, [energy, np.sqrt(np.mean(delta**2)), np.max(np.abs(delta))]


def replay(row, calc):
    run = Path(row["run_manifest"]).parent
    end = int(row["checkpoint_steps"])
    previous = run / f"chunk-{end-500:09d}"
    last = run / f"chunk-{end:09d}"
    atoms, start_errors = compare(read(previous/"trajectory.traj", index=-1), calc)
    _, end_errors = compare(read(last/"trajectory.traj", index=-1), calc)
    dyn = NoseHooverChainNVT(atoms, timestep=units.fs, temperature_K=float(row["temperature_K"]),
                            tdamp=100 * units.fs)
    dyn.nsteps = end - 500
    with np.load(previous/"thermostat.npz") as state:
        dyn._thermostat._eta[:] = state["eta"]
        dyn._thermostat._p_eta[:] = state["p_eta"]
    dyn.run(10)
    target = read(last/"trajectory.traj", index=0)
    errors = [*start_errors, *end_errors, np.max(np.abs(atoms.positions - target.positions)),
              np.max(np.abs(atoms.get_momenta() - target.get_momenta())),
              abs(atoms.get_temperature() - target.get_temperature())]
    limits = [1e-4, 1e-3, 1e-2] * 2 + [1e-3, 1e-2, 1]
    return [row["run_id"], end, *errors, bool(np.all(np.asarray(errors) <= limits)),
            sha256(previous/"thermostat.npz"), sha256(last/"trajectory.traj")]


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        rows = [r for r in csv.DictReader(f) if r["stage"] == "production_candidate"
                and int(r["checkpoint_steps"]) >= 1000 and "gpu_runs/" not in r["run_manifest"]]
    with open(sys.argv[2], "x") as f:
        w = csv.writer(f)
        w.writerow("id end start_E_abs_atom start_F_rmse start_F_max end_E_abs_atom end_F_rmse end_F_max dx_max dp_max dT pass thermostat_sha256 trajectory_sha256".split())
        for model in ("mace", "chgnet"):
            print(device_info(model, "cuda"), flush=True)
            weight = Path("migration/weights/2023-12-03-mace-128-L1_epoch-199.model") if model == "mace" else None
            calc = calculator(model, weight, device="cuda")
            for row in rows:
                if row["model"] == model:
                    w.writerow(replay(row, calc))
                    f.flush()
