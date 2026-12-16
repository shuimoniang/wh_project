"""Read only committed CUDA blocks, including all saved E/F, thermostat states and PBC."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import read
from ase.io.trajectory import Trajectory
from ase.geometry import minkowski_reduce

from .experiment_inventory import completed_steps
from .qualify_production import structure_diagnostics


def audit(run):
    meta = json.loads((run/"run.json").read_text())
    boundary = meta.get("lineage", {}).get("cpu_end_step", 0)
    stop = completed_steps(run)
    start = max(10000, boundary)
    if stop <= start:
        return
    if (meta["device"], meta["step_fs"], meta["stride"], meta["chunk"],
        meta["coordinate_mode"]) != ("cuda", 1, 10, 500, "continuous"):
        raise ValueError(run)
    first = read(run/"chunk-000000500/trajectory.traj", index=0)
    half = np.linalg.norm(minkowski_reduce(first.cell)[0], axis=1).min()/2
    previous = first if not boundary else read(run/f"chunk-{boundary:09d}/trajectory.traj")
    positions = [first.positions]
    temperatures = []
    max_step = max_force = 0.0
    saved = 0
    for end in range(boundary + 500, stop + 1, 500):
        chunk = run/f"chunk-{end:09d}"
        with np.load(chunk/"thermostat.npz") as state:
            for key in ("eta", "p_eta"):
                if state[key].shape != (3,) or not np.isfinite(state[key]).all():
                    raise ValueError(chunk)
        record = json.loads((chunk/"chunk.json").read_text())
        expected = record["temperature_K"]
        with Trajectory(chunk/"trajectory.traj") as trajectory:
            if len(trajectory) != 50 + (end == 500) or len(expected) != 50:
                raise ValueError(chunk)
            for i in range(50):
                frame = trajectory[i + (end == 500)]
                t = frame.get_temperature()
                forces = frame.get_forces()
                if (not frame.pbc.all() or not np.array_equal(first.numbers, frame.numbers)
                        or not np.allclose(frame.cell, first.cell, atol=1e-7, rtol=0)
                        or not np.isfinite(frame.positions).all() or not np.isfinite(forces).all()
                        or not np.isfinite(frame.get_potential_energy()) or not frame.has("momenta")
                        or not np.isfinite(t) or not np.isclose(t, expected[i], rtol=1e-9, atol=0)):
                    raise ValueError((chunk, i))
                step = np.linalg.norm(frame.positions-previous.positions, axis=1).max()
                max_step = max(max_step, step)
                max_force = max(max_force, np.abs(forces).max())
                previous = frame
                saved += 1
                if end > start:
                    positions.append(frame.positions)
                    temperatures.append(t)
    diagnostic = structure_diagnostics(first, np.array(positions), 1, 10)
    return [run.name, boundary, stop, saved, (stop-start)/1000, np.mean(temperatures),
            (np.mean(temperatures)/meta["temperature_K"]-1)*100, max_force, max_step, half,
            max_step < half, diagnostic["median_framework_coherent_ratio"],
            diagnostic["max_persistent_shell_change_ps"], diagnostic["structural_risk_flag"]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("run boundary stop checked_frames sampled_ps mean_K percent_bias peak_force_component_eV_A max_step_A half_shortest_lattice_A within_half order shell_change_ps structure_risk".split())
    for root in ("gpu_runs", "extensions"):
        for path in sorted((Path("results")/root).glob("*/run.json")):
            row = audit(path.parent)
            if row:
                writer.writerow(row)
