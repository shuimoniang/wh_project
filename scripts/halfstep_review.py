"""Matched M3GNet short-time diagnostics. Never used as production transport."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import read

from .analyze_transport import read_positions, transport_curves
from .experiment_inventory import completed_steps
from .match_aimd import check_structure
from .qualify_production import structure_diagnostics, temperatures


def inputs(temp):
    stem = "beta_li3ps4" if temp == 648 else "qi_zig2"
    name = f"{stem}_{temp}K_m3gnet_1729"
    if temp == 900:
        return Path("results/pilot")/name, Path("results/pilot")/(name+"_dt0p5")
    return Path("results/production")/name, Path("results/gpu_halfstep")/name


def compare(temp):
    paths = inputs(temp)
    frames = []
    for path, step in zip(paths, (1, 0.5)):
        meta = json.loads((path/"run.json").read_text())
        if (meta["temperature_K"], meta["seed"], meta["tdamp_fs"], meta["step_fs"],
            meta["stride"]*step, meta["coordinate_mode"], meta["model"]) != (
                temp, 1729, 100, step, 10, "continuous", "m3gnet"):
            raise ValueError(path)
        frames.append(read(path/f"chunk-{meta['chunk']:09d}/trajectory.traj",index=0))
    a,b = frames
    check_structure(a,b)
    np.testing.assert_allclose(a.get_momenta(), b.get_momenta(), rtol=0, atol=1e-9)
    static = []
    for device in ("cpu", "cuda"):
        with np.load(f"results/recheck/initial-{temp}-{device}.npz") as data:
            np.testing.assert_array_equal(data["numbers"], a.numbers)
            np.testing.assert_allclose(data["positions"], a.positions, atol=1e-9, rtol=0)
            np.testing.assert_allclose(data["cell"], a.cell.array, atol=1e-9, rtol=0)
            static.append((data["energy"], data["forces"]))
    df = static[0][1]-static[1][1]
    errors = [abs(static[0][0]-static[1][0])/len(a),
              np.sqrt(np.mean(df**2)), np.max(np.abs(df))]
    if not np.all(np.array(errors) <= [1e-4,1e-3,1e-2]):
        raise ValueError((temp,errors))
    return errors


def diagnostic(path):
    meta = json.loads((path/"run.json").read_text())
    dt = meta["step_fs"]
    last = int(15000/dt)
    if completed_steps(path) < last:
        raise ValueError(path)
    frame, pos = read_positions(path, "continuous", 1501)
    t = temperatures(path, meta["stride"], int(10000/dt), last)
    structure = structure_diagnostics(frame,pos,1000,10)
    curves = transport_curves(pos[1000:], frame.numbers == 3, frame.get_masses(), frame.cell.array)
    return [str(path), meta.get("device","cpu"), dt, t.mean(), (t.mean()/meta["temperature_K"]-1)*100,
            structure["median_framework_coherent_ratio"],structure["max_persistent_shell_change_ps"],
            structure["structural_risk_flag"],curves["framework_msd_A2"][100],curves["li_msd_A2"][100]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("trajectory device dt_fs mean_K bias_pct order shell_change_ps risk framework_msd_1ps_A2 Li_msd_1ps_A2 pair_E_atom_abs_eV pair_F_RMSE_eV_A pair_F_max_eV_A".split())
    for temp in (list(map(int, sys.argv[1:])) or [900, 800, 648, 700]):
        original, half = inputs(temp)
        available = (half/"chunk-000030000/chunk.json").is_file()
        errors = compare(temp) if (half/"chunk-000001000/chunk.json").exists() else [""]*3
        writer.writerow([*diagnostic(original),*errors])
        if available:
            writer.writerow([*diagnostic(half),*errors])
