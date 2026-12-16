"""Compare 100 ps halves, combined intervals and cross-boundary sampling without seed inflation."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from .analyze_transport import read_positions, transport_curves, window_fit, framework_center_displacement
from .check_diffusion_blocks import block_diagnostics
from .experiment_inventory import completed_steps
from .qualify_production import structure_diagnostics, temperatures
from .run_pilot import sha256


def fit(curve, lower=10, upper=25):
    result = window_fit(np.arange(len(curve))/100, curve, lower, upper, 3)
    return (result["candidate_D_cm2_per_s"], result["log_slope"]) if result else (None,None)


def within_halves(first, second):
    """Equal durations and cadence give equal counts at each lag."""
    if len(first) != len(second):
        raise ValueError("Two equal halves required")
    return (np.asarray(first) + np.asarray(second)) / 2


def validate_parent(run, meta, model, temperature, seed):
    lineage = meta["lineage"]
    parent = Path(lineage.get("parent", lineage.get("cpu_directory", "")))
    source = json.loads((parent/"run.json").read_text())
    device = source.get("device", "cpu")
    identity = (seed, 10, temperature, model, 1, 100, "continuous", 500)
    for entry in [source, meta]:
        fields = ("seed","stride","temperature_K","model","step_fs","tdamp_fs","coordinate_mode","chunk")
        if tuple(entry[k] for k in fields) != identity:
            raise ValueError("Mismatched protocol")
    if (lineage.get("parent_end_step", lineage.get("cpu_end_step")) != 110000
            or lineage["target_step"] != 210000 or meta["device"] != "cuda"
            or lineage.get("parent_device", "cpu") != device
            or (device == "cpu" and lineage["cuda_first_step"] != 110001)
            or sha256(parent/"run.json") != lineage.get("parent_manifest_sha256",lineage.get("cpu_manifest_sha256"))
            or source["structure_sha256"] != meta["structure_sha256"]
            or source["checkpoint_sha256"] != meta["checkpoint_sha256"]):
        raise ValueError("Mismatched lineage")
    return parent, device


def review(seed, model="chgnet", temperature=700):
    cohort = "beta_li3ps4" if temperature in (498, 548, 573) else "qi_zig2"
    name = f"{cohort}_{temperature}K_{model}_{seed}"
    run = Path("results/extensions") / name
    meta = json.loads((run/"run.json").read_text())
    parent, device = validate_parent(run, meta, model, temperature, seed)
    if completed_steps(run) != 210000 or completed_steps(parent) != 110000:
        raise ValueError(run)
    for p in parent.glob("chunk-*/*"):
        if sha256(p) != sha256(run/p.relative_to(parent)):
            raise ValueError(p)
    frame, pos = read_positions(run, "continuous", 21001)
    base = Path("results/recheck/batch41/qc" if model == "mace" and temperature == 700 else "results/recheck/qc")
    if temperature in (498, 548, 573):
        base = Path("results/recheck/batch58/qc" if temperature == 548 else "results/remaining_qc")
    if temperature == 650:
        base = Path("results/zig650_qc")
    original = json.loads((base/name/"production_qc.json").read_text())
    qc_root = Path("results/extension_qc" if model == "chgnet" else "results/mace_extension_qc")
    if model == "mace" and temperature == 700:
        qc_root = Path("results/mace700_extension_qc")
    if model == "mace" and temperature == 500:
        qc_root = Path("results/mace500_extension_qc")
    if model == "chgnet" and temperature in (650, 800):
        qc_root = Path(f"results/chg{temperature}_extension_qc")
    if temperature in (498, 548, 573):
        qc_root = Path(f"results/beta{temperature}_extension_qc")
    full = json.loads((qc_root/name/"production_qc.json").read_text())
    if Path(original["run"]) != parent or Path(full["run"]) != run:
        raise ValueError("QC path mismatch")
    li = frame.numbers == 3
    halves = []
    for label, start, end, qc in (("cpu" if device == "cpu" else ("mixed_first" if "lineage" in json.loads((parent/"run.json").read_text()) else "cuda_first"),1000,11000,original), ("cuda",11000,21000,None),
                                  ("combined",1000,21000,full)):
        segment = pos[start:end+1]
        curves = transport_curves(segment, li, frame.get_masses(), frame.cell.array)
        main = curves["li_msd_A2"]
        if label != "combined":
            halves.append(main)
        fixed, alpha = fit(main)
        scale = (end-start)/10000
        scaled, scaled_alpha = fit(main, 10*scale, 25*scale)
        if qc is not None:
            np.testing.assert_allclose(scaled,qc["candidate_D_cm2_s"],rtol=1e-9,atol=0)
        blocks, status = block_diagnostics(frame, segment, 0, .01, 5, 10)
        diag = structure_diagnostics(frame,np.concatenate(([frame.positions],segment)),1,10)
        t = temperatures(run,10,start*10,end*10)
        xyz = segment[:,li] - framework_center_displacement(segment,li,frame.get_masses())[:,None]
        span = np.ptp(xyz[::100] @ np.linalg.inv(frame.cell.array), axis=0)
        yield [seed,label,start/100,end/100,t.mean(),diag["median_framework_coherent_ratio"],
               diag["max_persistent_shell_change_ps"],int((span>=1).any(axis=1).sum()),status,
               *(b["log_slope"] for b in blocks),fixed,alpha,scaled,scaled_alpha,
               fit(within_halves(*halves))[0] if label=="combined" else None]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow("seed segment start_ps end_ps T_K order exchange_ps span_count blocks alpha1 alpha2 alpha3 fixed_D_cm2_s fixed_alpha scaled_D_cm2_s scaled_alpha no_crossing_fixed_D_cm2_s".split())
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["mace","chgnet"], default="chgnet")
    parser.add_argument("--temperature", type=int, default=700)
    parser.add_argument("seeds", type=int, nargs="+")
    args = parser.parse_args()
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("Repeated seed")
    for seed in args.seeds:
        writer.writerows(review(seed, args.model, args.temperature))
