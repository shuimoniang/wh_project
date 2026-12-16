"""Check equal physical windows on each side of CPU to CUDA transitions."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import read
from ase.io.trajectory import Trajectory

from .analyze_transport import transport_curves
from .experiment_inventory import completed_steps
from .qualify_production import structure_diagnostics
from .run_pilot import sha256


def audit(run, blocks):
    meta = json.loads((run/"run.json").read_text())
    lineage = meta["lineage"]
    boundary = lineage["cpu_end_step"]
    parent = Path(lineage["cpu_directory"])
    if (completed_steps(parent) != boundary or sha256(parent/"run.json") != lineage["cpu_manifest_sha256"]
            or lineage["cuda_first_step"] != boundary+1 or (meta["stride"],meta["chunk"],meta["step_fs"]) != (10,500,1)):
        raise ValueError(run)
    if completed_steps(run) < boundary + blocks*500:
        return
    first = read(run/"chunk-000000500/trajectory.traj",index=0)
    for device, start in (("cpu", boundary-blocks*500), ("cuda", boundary)):
        frames = [read(run/f"chunk-{start:09d}/trajectory.traj", index=-1)]
        for step in range(start+500, start+blocks*500+1, 500):
            chunk = run/f"chunk-{step:09d}"
            if device == "cpu" and sha256(chunk/"trajectory.traj") != sha256(parent/chunk.name/"trajectory.traj"):
                raise ValueError("Prefix changed")
            with Trajectory(chunk/"trajectory.traj") as stream:
                if len(stream) != 50:
                    raise ValueError(chunk)
                frames.extend(stream)
        pos = np.array([f.positions for f in frames])
        if any(not (np.array_equal(f.numbers, first.numbers) and f.pbc.all()
                    and np.allclose(f.cell, first.cell, rtol=0, atol=1e-7)) for f in frames):
            raise ValueError(run)
        t = np.array([a.get_temperature() for a in frames[1:]])
        ef = np.array([a.get_potential_energy() for a in frames[1:]])
        step_norm = np.linalg.norm(np.diff(pos,axis=0),axis=-1)
        if not all(np.isfinite(x).all() for x in (t, ef, step_norm)):
            raise ValueError(run)
        curves = transport_curves(pos, first.numbers==3, first.get_masses(), first.cell.array)
        diag = structure_diagnostics(first, np.concatenate(([first.positions],pos)), 1, 10)
        yield [run.name, device, start, blocks/2, t.mean(), ef.mean()/len(first), step_norm[0].max(),
               step_norm.max(), diag["median_framework_coherent_ratio"],
               diag["max_persistent_shell_change_ps"], curves["framework_msd_A2"][50],curves["li_msd_A2"][50]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("id device start_step ps mean_K mean_E_atom_eV first_step_max_A max_step_A order shell_change_ps framework_msd_0p5ps_A2 li_msd_0p5ps_A2".split())
    for root in ("gpu_runs", "extensions"):
        for path in sorted((Path("results")/root).glob("*/lineage.json")):
            if "cpu_directory" not in json.loads(path.read_text()):
                continue
            if (path.parent/"run.json").exists():
                writer.writerows(audit(path.parent, 4))
